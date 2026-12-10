# seam_check.py FINAL_DIR MAC_OUT_DIR - where the assembled film switches between Mac and Colab frames, compare the jump
# across the switch with the frame-to-frame change just before and after it. A seam that is several times its neighbours is
# either a real cut that happens to fall on a range boundary (look at it) or a render mismatch (samples, missing texture,
# different build). Aakhri anime 2026-11-21: 9 switches, 8 equal to their neighbours, 1 = a cut.
#   ~/.cache/depth-venv/bin/python -I seam_check.py final_frames frames_mac
import cv2, numpy as np, os, sys
F, MAC = sys.argv[1], os.path.realpath(sys.argv[2])
names = sorted(n for n in os.listdir(F) if n.endswith(".jpg"))
src = lambda n: "mac" if os.path.realpath(os.path.join(F, n)).startswith(MAC) else "vm"
img = lambda n: cv2.imread(os.path.realpath(os.path.join(F, n)), cv2.IMREAD_REDUCED_COLOR_4).astype(np.float32)
d = lambda a, b: float(np.abs(img(a) - img(b)).mean())
kinds = [src(n) for n in names]; flagged = 0
for i in range(2, len(names) - 1):
    if kinds[i] != kinds[i - 1]:
        seam, before, after = d(names[i - 1], names[i]), d(names[i - 2], names[i - 1]), d(names[i], names[i + 1])
        bad = seam > 3 * max(before, after, 0.5); flagged += bad
        print("%s %s->%s seam %.2f before %.2f after %.2f %s" % (names[i], kinds[i - 1], kinds[i], seam, before, after, "LOOK" if bad else "ok"))
print("switches", sum(kinds[i] != kinds[i - 1] for i in range(1, len(kinds))), "to look at", flagged)
