#!/usr/bin/env python3
"""Drawn (anime) characters from Flow: cut them out of a shot using Flow EDITS of the same picture.

usage: anime_cast.py --orig shot.jpg --plate shot_plate.jpg [--blink shot_blink.jpg] [--talk shot_talk.jpg]
                     --out F/cast/<shot> [--names meera,arjun] [--min-area 0.004]
  orig   the Flow picture with the character(s)
  plate  Flow edit "remove the girl/boy ... keep everything else exactly the same"  -> clean background (no inpainting)
  blink  Flow edit "same picture, her eyes closed"                                  -> blink patch
  --var angry=shot_angry.jpg  any other face variant (angry, scared, crying, smile) -> <name>_angry.png, shown by key "face"
  talk   Flow edit "same picture, her mouth open as if speaking"                    -> lip-flap patch
Run with ~/.cache/depth-venv/bin/python -I. Then run depth_layers.py on the PLATE (the background) and put the sprite
on the depth band under its feet (stick_plan.py resolve does it from cast.json).

How: every edit is aligned to the original (ECC affine; Flow edits re-render the whole picture and can shift a few px).
Character mask = |orig - plate| in Lab, thresholded, closed, small blobs dropped, refined with GrabCut; one sprite per
connected figure, named left to right. Blink / talk patches = |orig - variant| inside the top 40 % of that figure's box
(the head), feathered. Outputs per figure: <name>.png (full-frame RGBA), <name>_blink.png, <name>_talk.png, and
cast.json + preview.jpg in --out.
"""
import argparse, json, os, sys
import numpy as np, cv2

def read(p, size=None):
    im = cv2.imread(p, cv2.IMREAD_COLOR)
    if im is None: sys.exit(f"cannot read {p}")
    return cv2.resize(im, size, interpolation=cv2.INTER_AREA) if size and (im.shape[1], im.shape[0]) != size else im

def align(ref, mov, mask=None):
    """ECC affine of `mov` onto `ref` on a 1024 px copy; returns the warped full-size image and the shift in px."""
    H, W = ref.shape[:2]; s = 1024 / W
    a = cv2.cvtColor(cv2.resize(ref, None, fx=s, fy=s), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    b = cv2.cvtColor(cv2.resize(mov, None, fx=s, fy=s), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    m = None if mask is None else cv2.resize(mask.astype(np.uint8) * 255, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_NEAREST)
    M = np.eye(2, 3, dtype=np.float32)
    try:
        _, M = cv2.findTransformECC(a, b, M, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), m, 5)
    except cv2.error:
        return mov, 0.0
    M[:, 2] /= s
    out = cv2.warpAffine(mov, M, (W, H), flags=cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    return out, float(np.hypot(M[0, 2], M[1, 2]))

def ldiff(a, b, blur=2.0):
    la = cv2.cvtColor(cv2.GaussianBlur(a, (0, 0), blur), cv2.COLOR_BGR2LAB).astype(np.float32)
    lb = cv2.cvtColor(cv2.GaussianBlur(b, (0, 0), blur), cv2.COLOR_BGR2LAB).astype(np.float32)
    return np.sqrt(((la - lb) ** 2).sum(-1))

def fill_holes(m):
    h, w = m.shape; ff = m.copy().astype(np.uint8) * 255; pad = np.zeros((h + 2, w + 2), np.uint8)
    cv2.floodFill(ff, pad, (0, 0), 255); return m | (ff == 0)

def figures(orig, plate, min_area):
    H, W = orig.shape[:2]
    d = ldiff(orig, plate)
    thr = max(14.0, float(cv2.threshold(np.clip(d, 0, 255).astype(np.uint8), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[0]))
    m = d > thr
    k = max(3, W // 250)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k * 3, k * 3))) > 0
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))) > 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
    comps = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] >= min_area * 0.15 * W * H]
    comps.sort(key=lambda i: -st[i, cv2.CC_STAT_AREA])
    # group blobs into figures: a smaller blob sitting under / over a bigger one in the same columns (legs split from the
    # body by a dark floor, shoes, the floor reflection) belongs to that figure and fades / moves with it
    groups = []
    for i in comps:
        x, y, w, h = st[i, :4]; placed = False
        for g in groups:
            gx0, gy0, gx1, gy1 = g["box"]; ov = min(x + w, gx1) - max(x, gx0)
            gap = max(y - gy1, gy0 - (y + h), 0)
            if ov >= 0.4 * w and gap < 0.12 * H:
                g["ids"].append(i); g["box"] = [min(gx0, x), min(gy0, y), max(gx1, x + w), max(gy1, y + h)]; placed = True; break
        if not placed:
            if st[i, cv2.CC_STAT_AREA] < min_area * W * H: continue
            groups.append({"ids": [i], "box": [x, y, x + w, y + h], "main": i})
    figs = []
    lo = d > max(9.0, thr * 0.45)
    for g in groups:
        comp = np.isin(lab, g["ids"]); x0, y0, x1, y1 = g["box"]
        pad = int(0.06 * max(x1 - x0, y1 - y0)) + 10
        X0, Y0, X1, Y1 = max(0, x0 - pad), max(0, y0 - pad), min(W, x1 + pad), min(H, y1 + pad)
        crop, cm, cl = orig[Y0:Y1, X0:X1], comp[Y0:Y1, X0:X1], lo[Y0:Y1, X0:X1]
        cl = cv2.morphologyEx(cl.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (3, max(9, H // 60)))) > 0
        gc = np.full(cm.shape, cv2.GC_PR_BGD, np.uint8); gc[:2, :] = gc[-2:, :] = gc[:, :2] = gc[:, -2:] = cv2.GC_BGD
        gc[cl] = cv2.GC_PR_FGD; gc[cv2.erode(cm.astype(np.uint8), np.ones((k * 2 + 1, k * 2 + 1), np.uint8)) > 0] = cv2.GC_FGD
        try:
            bg, fg = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
            cv2.grabCut(crop, gc, None, bg, fg, 5, cv2.GC_INIT_WITH_MASK)
            ref = (gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD)
        except cv2.error:
            ref = cm | cl
        ref = cv2.morphologyEx(ref.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
        full = np.zeros((H, W), bool); full[Y0:Y1, X0:X1] = ref
        n2, lab2, st2, _ = cv2.connectedComponentsWithStats(full.astype(np.uint8), 8)   # drop crumbs, keep the figure's parts
        if n2 > 1:
            big = st2[1:, cv2.CC_STAT_AREA].max(); full = np.isin(lab2, [j for j in range(1, n2) if st2[j, cv2.CC_STAT_AREA] >= 0.03 * big])
        full = fill_holes(full)
        ys, xs = np.nonzero(full)
        my = waterline(orig, full)
        mrow = np.nonzero(full[max(0, my - 6):my + 1].any(0))[0]
        fx = float(mrow.mean() / W) if len(mrow) else float(xs.mean() / W)
        figs.append({"mask": full, "bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())], "feet": [fx, float(my / H)]})
    figs.sort(key=lambda f: f["bbox"][0])
    return figs, thr

def waterline(orig, mask):
    """feet row. A wet-floor reflection hangs under the feet as a mirror image: the contact row is where the figure best
    matches its own vertical flip. No convincing mirror -> the bottom of the mask (dry floor)."""
    ys, xs = np.nonzero(mask); y0, y1 = ys.min(), ys.max(); h = y1 - y0
    g = cv2.cvtColor(orig, cv2.COLOR_BGR2GRAY).astype(np.float32); x0, x1 = xs.min(), xs.max() + 1
    if y1 >= mask.shape[0] - 2 and h > 0.6 * mask.shape[0]: return int(y1)   # cropped by the frame bottom: a close-up
    L = max(8, int(0.05 * h)); best, br = -1.0, y1
    for r in range(int(y0 + 0.68 * h), int(y1 - 0.02 * h)):
        if r - L < y0 or r + L > g.shape[0]: continue
        a = g[r - L:r, x0:x1][::-1]; b = g[r:r + L, x0:x1]; ma = mask[r - L:r, x0:x1][::-1] & mask[r:r + L, x0:x1]
        if ma.sum() < 0.15 * ma.size: continue
        av, bv = a[ma], b[ma]; av = av - av.mean(); bv = bv - bv.mean()
        c = float((av * bv).sum() / (np.sqrt((av ** 2).sum() * (bv ** 2).sum()) + 1e-6))
        if c > best: best, br = c, r
    return int(br) if best > 0.5 else int(y1)

def patch(orig, var, fig, k):
    """region that changed between orig and the variant inside the figure's head box"""
    H, W = orig.shape[:2]; x0, y0, x1, y1 = fig["bbox"]; hb = y0 + int(0.42 * (y1 - y0))
    d = ldiff(orig, var, 1.2); box = np.zeros((H, W), bool); box[max(0, y0 - 10):hb, max(0, x0 - 10):min(W, x1 + 10)] = True
    m = (d > 16) & box & cv2.dilate(fig["mask"].astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k * 2 + 1, k * 2 + 1))) > 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
    keep = np.zeros_like(m)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] >= 40: keep |= lab == i
    keep = cv2.dilate(keep.astype(np.uint8), np.ones((k + 2, k + 2), np.uint8)) > 0
    a = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), max(1.5, k / 2))
    return a, float(keep.sum()) / float(fig["mask"].sum())

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--orig", required=True); ap.add_argument("--plate", required=True)
    ap.add_argument("--blink"); ap.add_argument("--talk"); ap.add_argument("--var", action="append", default=[], help="NAME=edit.jpg, e.g. angry=shot_angry.jpg")
    ap.add_argument("--out", required=True); ap.add_argument("--names", default="")
    ap.add_argument("--feet", action="append", default=[], help="NAME=x,y feet override (fractions), when the preview's red dot is wrong")
    ap.add_argument("--trim", action="append", default=[], help="NAME=y: drop mask above this row (fraction). The plate can re-draw a pillar or lamp the figure hid; the diff then glues it to the head")
    ap.add_argument("--min-area", type=float, default=0.004); a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    O = read(a.orig); H, W = O.shape[:2]; size = (W, H)
    P, sh = align(O, read(a.plate, size)); print(f"plate aligned (shift {sh:.1f}px)")
    figs, thr = figures(O, P, a.min_area)
    if not figs: sys.exit("no character found: is the plate really the same picture without the character?")
    names = [n for n in a.names.split(",") if n] + [f"char{i + 1}" for i in range(len(figs))]
    for fo in a.feet:
        nm_, xy = fo.split("="); x_, y_ = [float(v) for v in xy.split(",")]
        if nm_ in names[:len(figs)]: figs[names.index(nm_)]["feet"] = [x_, y_]
    for tr_ in a.trim:
        nm_, yv = tr_.split("=")
        if nm_ in names[:len(figs)]:
            f_ = figs[names.index(nm_)]; f_["mask"][:int(float(yv) * H)] = False
            ys_, xs_ = np.nonzero(f_["mask"]); f_["bbox"] = [int(xs_.min()), int(ys_.min()), int(xs_.max()), int(ys_.max())]
    k = max(3, W // 300)
    variants = {}
    pairs = [(k, getattr(a, k)) for k in ("blink", "talk") if getattr(a, k)] + [tuple(v.split("=", 1)) for v in a.var]
    for kind, p in pairs:
        if p:
            notfig = ~np.any([cv2.dilate(f["mask"].astype(np.uint8), np.ones((31, 31), np.uint8)).astype(bool) for f in figs], axis=0)
            V, sv = align(O, read(p, size), notfig); variants[kind] = V; print(f"{kind} aligned (shift {sv:.1f}px)")
    cv2.imwrite(os.path.join(a.out, "plate.png"), P)
    meta = {"source": os.path.abspath(a.orig), "plate": os.path.abspath(os.path.join(a.out, "plate.png")), "width": W, "height": H, "figures": []}
    sheet = [cv2.resize(O, (480, int(H * 480 / W))), cv2.resize(P, (480, int(H * 480 / W)))]
    ov = O.copy()
    for i, f in enumerate(figs):
        nm = names[i]; alpha = cv2.GaussianBlur(f["mask"].astype(np.float32), (0, 0), 1.2)
        cv2.imwrite(os.path.join(a.out, f"{nm}.png"), np.dstack([O, (alpha * 255).astype(np.uint8)]), [cv2.IMWRITE_PNG_COMPRESSION, 3])
        ent = {"name": nm, "sprite": f"{nm}.png", "feet": [round(f["feet"][0], 4), round(f["feet"][1], 4)], "bbox": f["bbox"]}
        for kind, V in variants.items():
            pa, frac = patch(O, V, f, k)
            if frac < 0.001: print(f"WARN {nm} {kind}: no change found in the head (edit did not take?)"); continue
            if frac > 0.25: print(f"WARN {nm} {kind}: patch is {frac:.0%} of the figure (edit changed more than the face)")
            cv2.imwrite(os.path.join(a.out, f"{nm}_{kind}.png"), np.dstack([V, (pa * 255).astype(np.uint8)]), [cv2.IMWRITE_PNG_COMPRESSION, 3])
            ent[kind] = f"{nm}_{kind}.png"; ent[f"{kind}_frac"] = round(frac, 4)
            ov[pa > 0.5] = (0.5 * ov[pa > 0.5] + 0.5 * np.array([255, 0, 255])).astype(np.uint8)
        meta["figures"].append(ent)
        ov[f["mask"] & ~cv2.erode(f["mask"].astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)] = (0, 255, 0)
        cv2.circle(ov, (int(f["feet"][0] * W), int(f["feet"][1] * H)), max(8, W // 200), (0, 0, 255), -1)
        print(f"{nm}: bbox {f['bbox']}, feet {ent['feet']}, area {f['mask'].mean():.1%}" + "".join(f", {kk} patch {ent.get(kk + '_frac', 0):.2%}" for kk in variants))
    sheet.append(cv2.resize(ov, (480, int(H * 480 / W))))
    chk = ((np.indices((H, W)).sum(0) // 24) % 2 * 60 + 120).astype(np.uint8); chk = np.dstack([chk] * 3)
    allm = np.any([f["mask"] for f in figs], axis=0)[..., None]
    sheet.append(cv2.resize(np.where(allm, O, chk), (480, int(H * 480 / W))))
    th = sheet[0].shape[0]; grid = np.vstack([np.hstack(sheet[:2]), np.hstack(sheet[2:4])])
    cv2.imwrite(os.path.join(a.out, "preview.jpg"), grid, [cv2.IMWRITE_JPEG_QUALITY, 88])
    json.dump(meta, open(os.path.join(a.out, "cast.json"), "w"), indent=1)
    print(f"{len(figs)} figure(s), diff threshold {thr:.0f} -> {a.out}")

if __name__ == "__main__":
    main()
