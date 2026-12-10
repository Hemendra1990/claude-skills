# lip_sheet.py DIR OUT.jpg - one row per line: 16 frames (crop to the face area = top-middle), audio level bar + mouth-open bar under each
import sys, os, json, cv2, numpy as np
d, outp = sys.argv[1], sys.argv[2]; meta = json.load(open(os.path.join(d, "meta.json"))); rows = []
for lid, m in meta.items():
    tiles = []; emax = max(m["env"]) or 1
    for f, e, o in zip(m["frames"], m["env"], m["open"]):
        im = cv2.imread(os.path.join(d, "%s_f%05d.jpg" % (lid, f))); h, w = im.shape[:2]
        im = cv2.resize(im, (192, 108)); bar = np.zeros((30, 192, 3), np.uint8)
        cv2.rectangle(bar, (0, 2), (int(190 * e / emax), 12), (60, 200, 255), -1); cv2.rectangle(bar, (0, 16), (int(190 * min(1, o)), 26), (80, 255, 80), -1)
        tiles.append(np.vstack([im, bar]))
    row = np.hstack(tiles); lab = np.zeros((22, row.shape[1], 3), np.uint8)
    cv2.putText(lab, "%s %s  (orange = voice level, green = mouth open key)" % (lid, m["role"]), (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    rows.append(np.vstack([lab, row]))
cv2.imwrite(outp, np.vstack(rows)); print("LIP SHEET", outp)
