# checks.py - head-and-neck crops for the construction check: (a) cut from the full-size sheet rows and enlarged 3x,
# (b) the dedicated close-up renders, (c) the Officer's face in each of the eight poses. Written to cast/checks/.
import os, json
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); CH = os.path.join(os.path.dirname(HERE), "cast", "checks"); os.makedirs(CH, exist_ok=True)
s1 = os.path.join(HERE, "out", "sheet1"); meta = json.load(open(os.path.join(s1, "meta.json")))
crops, closes, names = [], [], []
for r in meta["rows"]:
    im = Image.open(os.path.join(s1, r["file"])).convert("RGB")
    for c in r["chars"]:
        x, ty = int(c["x"]), int(c["top_y"])
        box = (x - 110, max(0, ty - 12), x + 110, max(0, ty - 12) + 220)
        cr = im.crop(box).resize((660, 660), Image.LANCZOS)
        cr.save(os.path.join(CH, "sheetcrop_%s.png" % c["name"])); crops.append(cr); names.append(c["name"])
        for t in ("front", "q"):
            Image.open(os.path.join(s1, "head_%s_%s.png" % (c["name"], t))).convert("RGB").save(os.path.join(CH, "close_%s_%s.jpg" % (c["name"], t)), quality=92)
        closes.append(Image.open(os.path.join(s1, "head_%s_front.png" % c["name"])).convert("RGB").resize((660, 660), Image.LANCZOS))


def grid(ims, cols, path):
    w, h = ims[0].size; rows = (len(ims) + cols - 1) // cols
    g = Image.new("RGB", (w * cols, h * rows), (230, 228, 222))
    for i, im in enumerate(ims):
        g.paste(im, ((i % cols) * w, (i // cols) * h))
    g.save(path, quality=92)


grid(crops, 3, os.path.join(CH, "all_sheetcrops.jpg"))
grid(closes, 3, os.path.join(CH, "all_closeups.jpg"))
s2 = os.path.join(HERE, "out", "sheet2")
if os.path.exists(os.path.join(s2, "face8.png")):
    grid([Image.open(os.path.join(s2, "face%d.png" % i)).convert("RGB") for i in range(1, 9)], 4, os.path.join(CH, "officer_faces.jpg"))
# (d) every character's body from the sheet at 2x, (e) the Officer's whole figure in each of the eight poses
pos = {c["name"]: (r["file"], c) for r in meta["rows"] for c in r["chars"]}
bodies = []
for nm in names:
    f, c = pos[nm]; im = Image.open(os.path.join(s1, f)).convert("RGB")
    x = int(c["x"]); y0 = int(c["top_y"]) - 10; y1 = int(c["feet_y"]) + 14
    bodies.append(im.crop((x - 175, y0, x + 175, y0 + 820)).resize((525, 1230), Image.LANCZOS) if y1 - y0 <= 820 else
                  im.crop((x - 175, y0, x + 175, y1)).resize((525, int((y1 - y0) * 1.5)), Image.LANCZOS).crop((0, 0, 525, 1230)))
grid(bodies[:5], 5, os.path.join(CH, "bodies_leads_x1.5.jpg"))
grid(bodies[5:], 4, os.path.join(CH, "bodies_extras_x1.5.jpg"))
if os.path.exists(os.path.join(s2, "pose8.png")):
    ps = [Image.open(os.path.join(s2, "pose%d.png" % i)).convert("RGB").crop((30, 140, 570, 1000)) for i in range(1, 9)]
    grid(ps[:4], 4, os.path.join(CH, "officer_poses_1-4.jpg")); grid(ps[4:], 4, os.path.join(CH, "officer_poses_5-8.jpg"))
print("CHECKS", CH, names)
