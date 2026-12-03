# gs_compose.py - lay the rendered rows out as one labelled cast sheet (out/CAST_SHEET_v1.jpg)
import json, os
from PIL import Image, ImageDraw, ImageFont
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "sheet")
M = json.load(open(os.path.join(D, "labels.json")))
F = "/System/Library/Fonts/Supplemental/Arial.ttf"; FB = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
f_t, f_h, f_l, f_s = ImageFont.truetype(FB, 54), ImageFont.truetype(FB, 36), ImageFont.truetype(FB, 30), ImageFont.truetype(F, 26)
W = 2600
def crop_row(img, top_frac=0.12, bot_frac=0.86):
    return img.crop((0, int(img.height * top_frac), img.width, int(img.height * bot_frac)))
blocks = []
def section(title, img, chars, sub=None, top_frac=0.12, bot_frac=0.86):
    c = crop_row(img, top_frac, bot_frac)
    lab_h = 90
    out = Image.new("RGB", (W, 70 + c.height + lab_h), "#f4efe6"); d = ImageDraw.Draw(out)
    d.text((40, 14), title, font=f_h, fill="#3a2f25")
    out.paste(c, (0, 70))
    for ch in chars:
        x = ch["x"]
        t = M["label"][ch["name"]]
        d.text((x, 70 + c.height + 8), t, font=f_l, fill="#2a221b", anchor="ma")
        if sub:
            d.text((x, 70 + c.height + 46), sub.get(ch["name"], ""), font=f_s, fill="#6b5c4c", anchor="ma")
    blocks.append(out)
head = Image.new("RGB", (W, 150), "#f4efe6"); d = ImageDraw.Draw(head)
d.text((40, 24), "GANGASAGAR - stylised cast v1 (for approval)", font=f_t, fill="#2a221b")
d.text((40, 96), "Built in Blender: MPFB people + fitted Indian costume, bigger heads and eyes, soft skin, natural daylight.", font=f_s, fill="#6b5c4c")
blocks.append(head)
L = M["leads"]; section("LEADS", Image.open(os.path.join(D, L["file"])), L["chars"])
A = M["actions"]; section("LEADS IN THEIR STORY ACTIONS", Image.open(os.path.join(D, A["file"])), A["chars"], sub=M["actlabel"], top_frac=0.08)
fr = [Image.open(os.path.join(D, f["file"])) for f in M["faces"]]
fw = W // len(fr); faces = Image.new("RGB", (W, 70 + int(fr[0].height * fw / fr[0].width) + 50), "#f4efe6"); d = ImageDraw.Draw(faces)
d.text((40, 14), "FACES", font=f_h, fill="#3a2f25")
for i, (im, f) in enumerate(zip(fr, M["faces"])):
    im = im.resize((fw, int(im.height * fw / im.width))); faces.paste(im, (i * fw, 70))
    d.text((i * fw + fw // 2, 70 + im.height + 6), M["label"][f["name"]], font=f_l, fill="#2a221b", anchor="ma")
blocks.append(faces)
C = M["crowd"]; section("CROWD VARIANTS (re-coloured for big crowds)", Image.open(os.path.join(D, C["file"])), C["chars"], top_frac=0.10, bot_frac=0.88)
H = sum(b.height for b in blocks); sheet = Image.new("RGB", (W, H), "#f4efe6"); y = 0
order = [blocks[0], blocks[1], blocks[2], blocks[3], blocks[4]]
for b in order:
    sheet.paste(b, (0, y)); y += b.height
sheet.save(os.path.join(os.path.dirname(D), "CAST_SHEET_v1.jpg"), quality=92)
print("SHEET", sheet.size)
