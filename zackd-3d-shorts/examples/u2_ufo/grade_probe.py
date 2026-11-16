"""grade_probe.py : mean HSV brightness/saturation per shot on the local frames, raw and with candidate grades
(the scorer's way: small frames, caption band 60-78 % of height masked)."""
import glob, os, sys, json
import numpy as np, cv2
sys.path.insert(0, os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts/tools"))
sys.path.insert(0, os.path.expanduser("~/ufo-short/blender"))
import grade as GR
import timing as T

F = os.path.expanduser("~/ufo-short/frames/%04d.jpg")
CANDS = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {"raw": None, "ling": {}}


def vs(img):
    h = img.shape[0]
    m = np.ones(img.shape[:2], bool); m[int(.60 * h):int(.78 * h)] = False
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    return hsv[..., 2][m].mean() / 255, hsv[..., 1][m].mean() / 255


rows = {}
for k, (s, a, b) in T.SHOTS.items():
    if k == "END":
        continue
    fr = [f for f in range(a, b + 1, 15) if os.path.exists(F % f) and os.path.getsize(F % f) > 20000]
    if not fr:
        continue
    out = {}
    for name, p in CANDS.items():
        vals = []
        for f in fr:
            im = cv2.resize(cv2.imread(F % f), (180, 320), interpolation=cv2.INTER_AREA)
            if p is not None:
                im = GR.grade(im, dict(GR.LINGARAJ, **p))
            vals.append(vs(im))
        v = np.mean(vals, 0)
        out[name] = (round(float(v[0]), 3), round(float(v[1]), 3))
    rows[k] = (s, b - a + 1, out)
    print(k, s, b - a + 1, out, flush=True)
for name in CANDS:
    tot = sum(n for s, n, o in rows.values());
    print("WEIGHTED", name, round(sum(n * o[name][0] for s, n, o in rows.values()) / tot, 3), round(sum(n * o[name][1] for s, n, o in rows.values()) / tot, 3))
