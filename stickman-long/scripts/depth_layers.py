#!/usr/bin/env python3
"""Flow still -> depth map -> 2.5D layer stack (RGBA PNGs + layers.json) for the parallax renderer.

usage: depth_layers.py [NAME=]IMG [...] --out FILM/layers [--layers 4] [--model small] [--maxw 2752] [--probe x,y ...]
       run with ~/.cache/depth-venv/bin/python -I (torch + transformers + opencv-contrib-python-headless)

Model: Depth-Anything-V2-Small (24.8M params, Apache-2.0). Base/Large/Giant are CC-BY-NC-4.0: NOT allowed on a
monetised channel, so --model large exists only for side-by-side tests (it refuses unless --noncommercial-test).

How a stack works (the Shinya Ramen trick, automated):
  disparity d in [0,1] (1 = nearest) is cut at K-1 thresholds (quantiles of d, snapped to histogram valleys).
  Layer k = the picture with every NEARER layer removed and inpainted, alpha = smoothstep(t_k - w, t_k + w, d).
  The smoothstep is the key: where depth jumps (a pole in front of a wall) alpha is a hard edge; where depth changes
  slowly (a floor or road running away from camera) alpha fades over a wide band, so no seam shows when layers slide.
  Layer 0 (farthest) is opaque everywhere. Each layer gets z = camera distance from its median disparity.
Outputs per image NAME: DIR/NAME/{L0.png..L{K-1}.png, depth.png, layers.json, preview_layers.jpg}
"""
import argparse, json, os, sys, time
import numpy as np, cv2

def load_model(kind):
    import torch
    from transformers import AutoImageProcessor, AutoModelForDepthEstimation
    mid = {"small": "depth-anything/Depth-Anything-V2-Small-hf", "large": "depth-anything/Depth-Anything-V2-Large-hf"}[kind]
    dev = "mps" if torch.backends.mps.is_available() else ("cuda" if torch.cuda.is_available() else "cpu")
    proc = AutoImageProcessor.from_pretrained(mid); model = AutoModelForDepthEstimation.from_pretrained(mid).to(dev).eval()
    def run(rgb):
        from PIL import Image
        im = Image.fromarray(rgb)
        with torch.no_grad():
            out = model(**proc(images=im, return_tensors="pt").to(dev)).predicted_depth
            d = torch.nn.functional.interpolate(out[:, None], size=rgb.shape[:2], mode="bicubic", align_corners=False)[0, 0]
        return d.float().cpu().numpy()
    return run

def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / max(e1 - e0, 1e-6), 0, 1); return t * t * (3 - 2 * t)

def thresholds(d, k):
    """K-1 cut points: start at quantiles, then slide each to the emptiest histogram bin nearby (a depth gap)."""
    h, edges = np.histogram(d, bins=128, range=(0, 1)); h = cv2.GaussianBlur(h.astype(np.float32).reshape(1, -1), (1, 5), 0).ravel()
    ts = []
    for q in np.linspace(0, 1, k + 1)[1:-1]:
        c = float(np.quantile(d, q)); i = int(c * 127); lo, hi = max(1, i - 10), min(126, i + 10)
        j = lo + int(np.argmin(h[lo:hi + 1])); ts.append(float(edges[j]))
    ts = sorted(set(round(t, 4) for t in ts))
    return ts

def inpaint(rgb, hole, maxdim=700):
    """Fill `hole` (bool) from its surroundings. Telea on a downscaled copy (fast), pasted back only inside the hole."""
    if not hole.any(): return rgb.copy()
    H, W = hole.shape; s = min(1.0, maxdim / max(H, W))
    small = cv2.resize(rgb, (int(W * s), int(H * s)), interpolation=cv2.INTER_AREA)
    hs = cv2.resize(hole.astype(np.uint8) * 255, (int(W * s), int(H * s)), interpolation=cv2.INTER_NEAREST)
    hs = cv2.dilate(hs, np.ones((3, 3), np.uint8))
    filled = cv2.inpaint(small, hs, 9, cv2.INPAINT_TELEA)
    filled = cv2.GaussianBlur(filled, (0, 0), 1.2)
    up = cv2.resize(filled, (W, H), interpolation=cv2.INTER_CUBIC)
    out = rgb.copy(); out[hole] = up[hole]; return out

def build(path, run, out, K, maxw, probes, near_z, far_z, name=None):
    name = name or os.path.splitext(os.path.basename(path))[0]; od = os.path.join(out, name); os.makedirs(od, exist_ok=True)
    bgr = cv2.imread(path, cv2.IMREAD_COLOR)
    if bgr is None: sys.exit(f"cannot read {path}")
    H0, W0 = bgr.shape[:2]
    if W0 > maxw: bgr = cv2.resize(bgr, (maxw, int(H0 * maxw / W0)), interpolation=cv2.INTER_AREA)
    H, W = bgr.shape[:2]; rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    t = time.time()
    # depth on a <=1400 px copy (the model works at 518 px anyway), upsampled, then edge-snapped to the picture
    s = min(1.0, 1400 / W); small = cv2.resize(rgb, (int(W * s), int(H * s)), interpolation=cv2.INTER_AREA)
    d = run(small); d = cv2.resize(d, (W, H), interpolation=cv2.INTER_CUBIC)
    lo, hi = np.percentile(d, 0.5), np.percentile(d, 99.5); d = np.clip((d - lo) / (hi - lo + 1e-9), 0, 1).astype(np.float32)
    # snap depth edges to the drawing's edges (the DA map is soft over ~10-20 px; a soft edge shows as a halo + ghost
    # copy of the near object when layers slide). Needs opencv-contrib-python-headless (cv2.ximgproc).
    guide = rgb.astype(np.float32) / 255.0
    if hasattr(cv2, "ximgproc"):
        for r_, e_ in ((12, 1e-3), (4, 2e-4)): d = cv2.ximgproc.guidedFilter(guide, d, r_, e_)
    else:
        print("WARN opencv-contrib missing: depth edges stay soft (halos at layer edges)"); d = cv2.bilateralFilter(d, 9, 0.08, 7)
    d = np.clip(d, 0, 1).astype(np.float32)
    tdep = time.time() - t
    ts = thresholds(d, K); K = len(ts) + 1
    w = 0.035  # half-width of the alpha ramp in disparity units
    bounds = [0.0] + ts + [1.01]
    layers = []
    for k in range(K):
        a = np.ones((H, W), np.float32) if k == 0 else smoothstep(bounds[k] - w, bounds[k] + w, d)
        nearer = d > (bounds[k + 1] - w * 0.5) if k < K - 1 else np.zeros((H, W), bool)
        nearer = cv2.dilate(nearer.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
        col = inpaint(rgb, nearer) if k < K - 1 else rgb
        if k < K - 1: a = a * (1 - nearer * 0) # alpha stays: covered by nearer layers anyway, keeps coverage when they slide
        band = (d >= bounds[k]) & (d < bounds[k + 1]); med = float(np.median(d[band])) if band.any() else (bounds[k] + bounds[k + 1]) / 2
        z = 1.0 / (1.0 / far_z + med * (1.0 / near_z - 1.0 / far_z))  # disparity is linear in 1/z
        rgba = np.dstack([col, (a * 255).astype(np.uint8)])
        cv2.imwrite(os.path.join(od, f"L{k}.png"), cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA), [cv2.IMWRITE_PNG_COMPRESSION, 3])
        layers.append({"file": f"L{k}.png", "z": round(z, 3), "disparity": round(med, 4), "from": round(bounds[k], 4), "to": round(min(bounds[k + 1], 1), 4)})
    cv2.imwrite(os.path.join(od, "depth.png"), (d * 255).astype(np.uint8))
    pr = {}
    for p in probes:
        x, y = [float(v) for v in p.split(",")]; xi, yi = int(np.clip(x * W, 0, W - 1)), int(np.clip(y * H, 0, H - 1))
        dd = float(d[yi, xi]); pr[p] = {"disparity": round(dd, 4), "z": round(1.0 / (1.0 / far_z + dd * (1.0 / near_z - 1.0 / far_z)), 3)}
    meta = {"source": os.path.abspath(path), "width": W, "height": H, "model": "Depth-Anything-V2-" + ("Small (Apache-2.0)" if run.kind == "small" else "Large (CC-BY-NC-4.0, test only)"),
            "near_z": near_z, "far_z": far_z, "layers": layers, "probes": pr, "depth_seconds": round(tdep, 2)}
    json.dump(meta, open(os.path.join(od, "layers.json"), "w"), indent=1)
    # contact sheet: picture | depth | each layer over a checkerboard
    tw = 360; th = int(H * tw / W); tiles = [cv2.resize(bgr, (tw, th)), cv2.cvtColor(cv2.resize((d * 255).astype(np.uint8), (tw, th)), cv2.COLOR_GRAY2BGR)]
    chk = ((np.indices((th, tw)).sum(0) // 12) % 2 * 60 + 120).astype(np.uint8); chk = np.dstack([chk] * 3)
    for k in range(K):
        L = cv2.imread(os.path.join(od, f"L{k}.png"), cv2.IMREAD_UNCHANGED); L = cv2.resize(L, (tw, th)); al = L[..., 3:4] / 255.0
        tiles.append((L[..., :3] * al + chk * (1 - al)).astype(np.uint8))
    cols = 3; rows = (len(tiles) + cols - 1) // cols; sheet = np.zeros((rows * th, cols * tw, 3), np.uint8)
    for i, tl in enumerate(tiles): sheet[(i // cols) * th:(i // cols + 1) * th, (i % cols) * tw:(i % cols + 1) * tw] = tl
    cv2.imwrite(os.path.join(od, "preview_layers.jpg"), sheet, [cv2.IMWRITE_JPEG_QUALITY, 88])
    # placement grid: x / y fractions every 0.1, used to place stickman feet in plan.json
    g = cv2.resize(bgr, (1280, int(H * 1280 / W))); gh = g.shape[0]
    for i in range(1, 10):
        x, y = int(1280 * i / 10), int(gh * i / 10)
        cv2.line(g, (x, 0), (x, gh), (255, 255, 255), 1); cv2.line(g, (0, y), (1280, y), (255, 255, 255), 1)
        for (tx, ty, t) in ((x + 3, 16, f".{i}"), (3, y - 4, f".{i}")):
            cv2.putText(g, t, (tx, ty), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 3); cv2.putText(g, t, (tx, ty), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    cv2.imwrite(os.path.join(od, "grid.jpg"), g, [cv2.IMWRITE_JPEG_QUALITY, 85])
    print(f"{name}: {W}x{H} depth {tdep:.2f}s, {K} layers z={[l['z'] for l in layers]} -> {od}")
    return meta

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("images", nargs="+"); ap.add_argument("--out", required=True)
    ap.add_argument("--layers", type=int, default=4); ap.add_argument("--model", default="small", choices=["small", "large"])
    ap.add_argument("--noncommercial-test", action="store_true"); ap.add_argument("--maxw", type=int, default=2752)
    ap.add_argument("--probe", nargs="*", default=[]); ap.add_argument("--near-z", type=float, default=3.0); ap.add_argument("--far-z", type=float, default=12.0)
    a = ap.parse_args()
    if a.model == "large" and not a.noncommercial_test:
        sys.exit("Depth-Anything-V2-Large is CC-BY-NC-4.0: not for a monetised channel. Use --model small (Apache-2.0).")
    run = load_model(a.model); run.kind = a.model
    for p in a.images:  # NAME=path.jpg names the output folder (layers/NAME/); a bare path uses the file name
        name, path = (p.split("=", 1) if "=" in p and not os.path.exists(p) else (None, p))
        build(path, run, a.out, a.layers, a.maxw, a.probe, a.near_z, a.far_z, name)

if __name__ == "__main__":
    main()
