"""Local flicker map: pixels whose brightness flips up/down/up between consecutive frames (z-fighting roofs, shadow
pops, leaf sparkle). blink_scan.py averages the frame and misses these; the Puri user saw "light blinking on the
buildings" (coplanar cornice-slab top and roof face z-fighting on 4,700 houses) that passed blink_scan with 0 windows.

    python3 flicker_map.py FRAMES_DIR FIRST LAST [OUT.jpg]

Use a stretch where the camera is slow (a drift or hold). Prints % flickering pixels and the number of large blobs
(> 2500 px after a 5x5 dilate: roof- or wall-sized). Puri before fix: 3.31 % / 40 blobs; after: 0.93 % / 11 (leaves only).
"""
import sys
import cv2
import numpy as np

d, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
out = sys.argv[4] if len(sys.argv) > 4 else None
fr = [cv2.imread("%s/%04d.jpg" % (d, f), cv2.IMREAD_GRAYSCALE).astype(np.float32) for f in range(a, b + 1)]
df = [fr[i + 1] - fr[i] for i in range(len(fr) - 1)]
alt = np.zeros_like(fr[0])
for i in range(len(df) - 1):
    alt += ((np.sign(df[i]) * np.sign(df[i + 1]) < 0) & (np.abs(df[i]) > 6) & (np.abs(df[i + 1]) > 6)).astype(np.float32)
big = alt >= 4
n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(big.astype(np.uint8), np.ones((5, 5), np.uint8)))
blobs = int((st[1:, cv2.CC_STAT_AREA] > 2500).sum())
print("flicker pixels %.2f %%, large blobs %d (frames %d-%d)" % (big.mean() * 100, blobs, a, b))
if out:
    base = cv2.imread("%s/%04d.jpg" % (d, (a + b) // 2))
    vis = cv2.applyColorMap(np.clip(alt * 25, 0, 255).astype(np.uint8), cv2.COLORMAP_JET)
    cv2.imwrite(out, np.hstack([base, cv2.addWeighted(base, 0.4, vis, 0.6, 0)]))
