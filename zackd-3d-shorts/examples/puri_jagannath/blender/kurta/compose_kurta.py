# compose_kurta.py - cast sheet (line-up + labels + title) and the check grids (system python3 + Pillow).
#   python3 compose_kurta.py
import os, json
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "out", "sheet"); CH = os.path.join(HERE, "checks"); os.makedirs(CH, exist_ok=True)
TITLE = "PURI SHORT - ODIA DHOTI-KURTA EXTRAS"
WEAR = {"KurtaElder": "off-white kurta | white dhoti, maroon border | red gamchha",
        "KurtaMid": "turmeric kurta | cream dhoti | sandals",
        "KurtaYoung": "sky-blue kurta, sleeves rolled | white dhoti | sandals",
        "KurtaPilgrim": "white kurta | Sambalpuri ikat stole | tulsi mala, tilak"}


def font(sz, bold=False):
    for p in ("/System/Library/Fonts/HelveticaNeue.ttc", "/System/Library/Fonts/Helvetica.ttc"):
        try:
            return ImageFont.truetype(p, sz, index=1 if bold else 0)
        except Exception:
            pass
    return ImageFont.load_default()


def text_c(d, x, y, s, f, fill=(40, 38, 36)):
    w = d.textlength(s, font=f)
    d.text((x - w / 2, y), s, font=f, fill=fill)


def grid(ims, cols, path, bg=(230, 228, 222)):
    w, h = ims[0].size; rows = (len(ims) + cols - 1) // cols
    g = Image.new("RGB", (w * cols, h * rows), bg)
    for i, im in enumerate(ims):
        g.paste(im, ((i % cols) * w, (i // cols) * h))
    g.save(path, quality=92)


meta = json.load(open(os.path.join(SRC, "meta.json")))
r = meta["rows"][0]
row = Image.open(os.path.join(SRC, r["file"])).convert("RGB")
W = row.width; head = 96; foot = 40
sheet = Image.new("RGB", (W, head + row.height + foot), row.getpixel((5, 5)))
sheet.paste(row, (0, head))
d = ImageDraw.Draw(sheet)
for c in r["chars"]:
    y = head + c["feet_y"] + 26
    text_c(d, c["x"], y, c["label"], font(34, True))
    f2 = font(20); w2 = d.textlength(WEAR[c["name"]], font=f2)
    x2 = min(max(c["x"], 20 + w2 / 2), W - 20 - w2 / 2)          # keep the line inside the sheet
    text_c(d, x2, y + 46, WEAR[c["name"]], f2, fill=(85, 81, 76))
d.rectangle([0, 0, W, head], fill=(236, 233, 227))
d.text((40, 26), TITLE, font=font(40, True), fill=(40, 38, 36))
sub = "crowd extras, Puri Jagannath temple (1970s and today)  |  realistic MPFB, fitted cotton"
d.text((W - 40 - d.textlength(sub, font=font(26)), 36), sub, font=font(26), fill=(90, 86, 80))
out = os.path.join(os.path.dirname(HERE), "kurta", "sheet_kurta.jpg")
sheet.save(out, quality=93)
print("WROTE", out, sheet.size)
# ---- checks
names = [c["name"] for c in r["chars"]]
crops, closes, mids, bodies = [], [], [], []
for c in r["chars"]:
    x, y = int(c["head_x"]), int(c["head_y"])
    cr = row.crop((x - 90, y - 100, x + 90, y + 80)).resize((540, 540), Image.LANCZOS)
    cr.save(os.path.join(CH, "sheetcrop_%s.png" % c["name"])); crops.append(cr)
    x = int(c["x"]); y1 = int(c["feet_y"]) + 14; y0 = max(0, y1 - 1000)
    bodies.append(row.crop((x - 200, y0, x + 200, y1)).resize((600, 1500), Image.LANCZOS))
grid(crops, 4, os.path.join(CH, "all_sheetcrops_x3.jpg"))
grid(bodies, 4, os.path.join(CH, "bodies_x1.5.jpg"))
for nm in names:
    p = os.path.join(SRC, "head_%s_front.png" % nm)
    if not os.path.exists(p):
        continue
    for t in ("front", "q"):
        Image.open(os.path.join(SRC, "head_%s_%s.png" % (nm, t))).convert("RGB").save(os.path.join(CH, "close_%s_%s.jpg" % (nm, t)), quality=92)
    closes.append(Image.open(os.path.join(SRC, "head_%s_q.png" % nm)).convert("RGB").resize((600, 600), Image.LANCZOS))
    closes.insert(len(closes) - 1, Image.open(p).convert("RGB").resize((600, 600), Image.LANCZOS))
    m = Image.open(os.path.join(SRC, "mid_%s.png" % nm)).convert("RGB")
    m.save(os.path.join(CH, "mid_%s.jpg" % nm), quality=92); mids.append(m.resize((600, 600), Image.LANCZOS))
    turn = [Image.open(os.path.join(SRC, "body_%s_%s.png" % (nm, t))).convert("RGB") for t in ("front", "side", "qback", "back")]
    grid(turn, 4, os.path.join(CH, "turn_%s.jpg" % nm))
if closes:
    grid(closes, 4, os.path.join(CH, "all_closeups.jpg"))
    grid(mids, 4, os.path.join(CH, "all_midbody.jpg"))
print("CHECKS", CH, names)
