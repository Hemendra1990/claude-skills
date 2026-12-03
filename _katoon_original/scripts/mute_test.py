#!/usr/bin/env python3
"""Mute test for the Katoon Original pipeline: does a muted, unbranded short still look like someone else's channel?

    PY=~/.cache/retention-short-venv/bin/python
    $PY mute_test.py final.mp4                      numbers + blind sheets in <video dir>/mute_test/
    $PY mute_test.py final.mp4 --ref DIR            another reference frame folder (default: the Ricks Clips study frames)
    $PY mute_test.py a.mp4 b.mp4 --report-only      numbers only, several videos (calibration)

Two parts:
1. Numbers (this script). Caption band (60-78 % of height) and the last 3 s (end card) are excluded.
   - look_ratio: colour-histogram distance ours -> reference, divided by the median distance between two random
     reference subsets of the same size. 1.0 = as close as the reference channel is to itself.
   - ink: hue and chroma of the dark pixels on strong edges (the outline colour). Katoon Original ink is maroon
     (identity.json "ink"); the reference ink is dark navy / near-black.
   - identity_share: share of saturated pixels whose hue sits near a Katoon identity hue.
   Thresholds are PROVISIONAL (calibrated 2026-11-24 on our own old-pipeline shorts, see ORIGINAL.md "Mute test").
2. Blind sheets for a reviewer agent: sheet_1.jpg and sheet_2.jpg (one is ours, one is the reference, order random,
   key in key.json). Give the reviewer ONLY the two sheets and ../mute_test_prompt.txt, never the key or which is ours.
"""
import argparse, json, os, random, subprocess, sys, tempfile
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
IDENT = json.load(open(os.path.join(HERE, '..', 'identity.json')))
DEF_REF = os.path.expanduser('~/.claude/skills/cartoon-3d-short/references/frames')
W, H = 360, 640
CAP = (int(.60 * H), int(.78 * H))
HB, SB = 24, 4          # hue x saturation bins
PASS_RATIO, WARN_RATIO = IDENT['mute_test']['pass_ratio'], IDENT['mute_test']['warn_ratio']


def dur(v):
    o = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v], capture_output=True, text=True)
    return float(o.stdout.strip())


def video_frames(v, n):
    d = dur(v)
    end = max(1.0, d - 3.0)                       # skip the real-reference end card
    ts = np.linspace(0.04 * end, 0.98 * end, n)
    out = []
    tmp = tempfile.mkdtemp()
    for i, t in enumerate(ts):
        p = os.path.join(tmp, f'{i:03d}.jpg')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', v, '-frames:v', '1', '-vf', 'scale=720:1280', p], check=True)
        im = cv2.imread(p)
        if im is not None:
            out.append(im)
    return out


def small(ims):
    return [cv2.resize(i, (W, H), interpolation=cv2.INTER_AREA) for i in ims]


def ref_frames(d):
    fs = sorted(f for f in os.listdir(d) if f.lower().endswith(('.jpg', '.png')))
    out = []
    for f in fs:
        im = cv2.imread(os.path.join(d, f))
        if im is None:
            continue
        h, w = im.shape[:2]
        if w > h:                                  # a sheet or a landscape frame: centre-crop a 9:16 strip
            cw = int(h * 9 / 16); x = (w - cw) // 2; im = im[:, x:x + cw]
        out.append(cv2.resize(im, (720, 1280), interpolation=cv2.INTER_AREA))
    return out


def mask():
    m = np.ones((H, W), bool); m[CAP[0]:CAP[1]] = False
    return m


M = mask()


def hist(im):
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(np.float32)
    h, s, v = hsv[..., 0] * 2, hsv[..., 1] / 255, hsv[..., 2] / 255
    keep = M & (s > 0.12) & (v > 0.12)
    hb = np.clip((h[keep] / 360 * HB).astype(int), 0, HB - 1)
    sb = np.clip(((s[keep] - 0.12) / 0.88 * SB).astype(int), 0, SB - 1)
    H2 = np.zeros((HB, SB)); np.add.at(H2, (hb, sb), 1)
    # brightness histogram (8 bins) carries the grade
    vb = np.histogram(v[M], bins=8, range=(0, 1))[0].astype(float)
    return np.concatenate([H2.ravel() / max(1, keep.sum()) * (keep.sum() / M.sum()), 0.5 * vb / M.sum()])


def dist(a, b):
    """Hellinger distance between mean histograms."""
    pa, pb = np.mean(a, 0), np.mean(b, 0)
    pa, pb = pa / pa.sum(), pb / pb.sum()
    return float(np.sqrt(0.5 * np.sum((np.sqrt(pa) - np.sqrt(pb)) ** 2)))


def ink(ims):
    """Colour of thin dark lines (outlines): morphological black-hat finds pixels much darker than their 7 px
    neighbourhood; their median Lab a/b gives the ink hue. Works at 720 wide (thin ink vanishes at 360)."""
    px, n = [], 0
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    for im in ims:
        im = cv2.resize(im, (720, 1280), interpolation=cv2.INTER_CUBIC) if im.shape[1] < 720 else im
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        bh = cv2.morphologyEx(g, cv2.MORPH_BLACKHAT, k)
        m = cv2.resize(M.astype(np.uint8), (im.shape[1], im.shape[0]), interpolation=cv2.INTER_NEAREST) > 0
        lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32)
        sel = m & (bh > 45) & (lab[..., 0] * 100 / 255 < 40)
        px.append(lab[sel]); n += m.sum()
    px = np.concatenate(px) if px else np.zeros((0, 3))
    share = len(px) / max(1, n)
    if len(px) < 500 or share < 0.004:
        return dict(found=False, share=round(share, 4))
    a, b = px[:, 1] - 128, px[:, 2] - 128
    am, bm = float(np.median(a)), float(np.median(b))
    hue = (np.degrees(np.arctan2(bm, am)) + 360) % 360
    return dict(found=True, lab_a=round(am, 1), lab_b=round(bm, 1), chroma=round(float(np.hypot(am, bm)), 1), hue_deg=round(float(hue), 0),
                share=round(share, 4))


def identity_share(ims):
    hues = [h for h in IDENT['palette_hues_deg']]
    tot = near = 0
    for im in ims:
        hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(np.float32)
        h, s, v = hsv[..., 0] * 2, hsv[..., 1] / 255, hsv[..., 2] / 255
        k = M & (s > 0.35) & (v > 0.25)
        hh = h[k]
        dmin = np.min([np.minimum(np.abs(hh - x), 360 - np.abs(hh - x)) for x in hues], axis=0) if len(hh) else np.array([])
        near += int((dmin < 12).sum()); tot += int(k.sum())
    return round(near / max(1, tot), 3), round(tot / (len(ims) * M.sum()), 3)


def look_ratio(ours, ref, trials=200, seed=7):
    rng = random.Random(seed)
    n = min(len(ours), len(ref) // 2)
    HO, HR = [hist(i) for i in small(ours)], [hist(i) for i in small(ref)]
    d_or, d_rr = [], []
    for _ in range(trials):
        o = rng.sample(HO, n); r = rng.sample(HR, n)
        d_or.append(dist(o, r))
        idx = list(range(len(HR))); rng.shuffle(idx)
        a = [HR[i] for i in idx[:n]]; b = [HR[i] for i in idx[n:2 * n]]
        d_rr.append(dist(a, b))
    return round(float(np.median(d_or)) / float(np.median(d_rr)), 2), round(float(np.median(d_or)), 3), round(float(np.median(d_rr)), 3)


def sheet(ims, path, cols=3):
    ims = ims[:9]
    tw, th = 300, 533
    rows = (len(ims) + cols - 1) // cols
    S = np.full((rows * th + (rows + 1) * 12, cols * tw + (cols + 1) * 12, 3), 245, np.uint8)
    for i, im in enumerate(ims):
        r, c = divmod(i, cols)
        y, x = 12 + r * (th + 12), 12 + c * (tw + 12)
        S[y:y + th, x:x + tw] = cv2.resize(im, (tw, th), interpolation=cv2.INTER_AREA)
    cv2.imwrite(path, S, [cv2.IMWRITE_JPEG_QUALITY, 88])


def ink_dist(ik, ab):
    return None if not ik.get('found') else round(float(np.hypot(ik['lab_a'] - ab[0], ik['lab_b'] - ab[1])), 1)


def verdict(r, d_ref_ink):
    """FAIL: palette as close to the reference as the reference is to itself (ratio < warn), or close palette AND
    the reference's ink colour. WARN: one of the two."""
    same_ink = d_ref_ink is not None and d_ref_ink < IDENT['mute_test']['ink_ab_near']
    if r < WARN_RATIO or (r < PASS_RATIO and same_ink):
        return 'FAIL'
    if r < PASS_RATIO or same_ink:
        return 'WARN'
    return 'PASS'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('videos', nargs='+')
    ap.add_argument('--ref', default=DEF_REF)
    ap.add_argument('--n', type=int, default=16)
    ap.add_argument('--report-only', action='store_true')
    a = ap.parse_args()
    ref = ref_frames(a.ref)
    if len(ref) < 10:
        sys.exit(f'need >= 10 reference frames in {a.ref}')
    RINK = ink(ref)
    print(json.dumps(dict(reference=a.ref, frames=len(ref), ink=RINK)))
    rows = []
    for v in a.videos:
        ours = video_frames(v, a.n)
        r, dor, drr = look_ratio(ours, ref)
        ik = ink(ours)
        idn, sat = identity_share(small(ours))
        dri, dki = ink_dist(ik, (RINK['lab_a'], RINK['lab_b'])) if RINK.get('found') else None, ink_dist(ik, IDENT['ink']['lab_ab'])
        row = dict(video=os.path.basename(v), look_ratio=r, d_ours_ref=dor, d_ref_ref=drr, ink=ik, ink_to_ref=dri, ink_to_katoon=dki,
                   identity_share=idn, saturated_share=sat, verdict=verdict(r, dri))
        rows.append(row)
        print(json.dumps(row))
        if not a.report_only:
            out = os.path.join(os.path.dirname(os.path.abspath(v)), 'mute_test')
            os.makedirs(out, exist_ok=True)
            rr = random.Random(os.path.basename(v)).sample(ref, 9)
            oo = [ours[i] for i in np.linspace(0, len(ours) - 1, 9).astype(int)]
            first_is_ours = random.Random(os.path.basename(v) + 'k').random() < 0.5
            sheet(oo if first_is_ours else rr, os.path.join(out, 'sheet_1.jpg'))
            sheet(rr if first_is_ours else oo, os.path.join(out, 'sheet_2.jpg'))
            json.dump(dict(ours='sheet_1.jpg' if first_is_ours else 'sheet_2.jpg', **row), open(os.path.join(out, 'key.json'), 'w'), indent=1)
            print(f'  blind sheets: {out}/sheet_1.jpg, sheet_2.jpg (key.json: do not show the reviewer)')
    if len(rows) > 1:
        print('\nvideo                                                        ratio  ink hue/chroma  to-ref to-katoon  verdict')
        for x in rows:
            ik = x['ink']
            ikt = f"{ik['hue_deg']:>5}/{ik['chroma']:<5}" if ik.get('found') else '   none    '
            print(f"{x['video'][:60]:60} {x['look_ratio']:>5}  {ikt}  {str(x['ink_to_ref']):>6} {str(x['ink_to_katoon']):>8}  {x['verdict']}")


if __name__ == '__main__':
    main()
