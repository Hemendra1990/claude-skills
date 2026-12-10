# review_sheets.py STILLS_DIR OUT_PREFIX [per_sheet] - label and tile the review stills (4 x N grid, 480 px tiles)
import sys, os, glob, cv2, numpy as np
d, pre = sys.argv[1], sys.argv[2]; per = int(sys.argv[3]) if len(sys.argv) > 3 else 20
fs = sorted(glob.glob(os.path.join(d, "s*.jpg")))
for i in range(0, len(fs), per):
    t = []
    for f in fs[i:i + per]:
        im = cv2.resize(cv2.imread(f), (480, 270)); lab = os.path.basename(f)[:-4]
        cv2.rectangle(im, (0, 0), (480, 22), (0, 0, 0), -1); cv2.putText(im, lab, (5, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
        t.append(im)
    while len(t) % 4: t.append(np.zeros_like(t[0]))
    cv2.imwrite("%s_%02d.jpg" % (pre, i // per), np.vstack([np.hstack(t[r:r + 4]) for r in range(0, len(t), 4)]), [cv2.IMWRITE_JPEG_QUALITY, 85])
print("SHEETS", (len(fs) + per - 1) // per)
