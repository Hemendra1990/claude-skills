# compose_sheet3.py - assemble cast/sheet3_inworld.jpg from the three frames sheet3.py rendered.
#   python3 compose_sheet3.py        (system Python: Blender's own Python has no Pillow)
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "sheet3")


def font(sz, bold=False):
    for p in ("/System/Library/Fonts/Helvetica.ttc", "/System/Library/Fonts/Supplemental/Arial.ttf"):
        try:
            return ImageFont.truetype(p, sz, index=1 if bold and p.endswith(".ttc") else 0)
        except Exception:
            pass
    return ImageFont.load_default()


LABELS = [("A_peek", "A. The Officer peers over the wall", "the hook, seen from the temple side; his clerk beside him"),
          ("B_gate", "B. The gate stays shut", "the Gatekeeper, the offer of money, devotees in the lane"),
          ("C_today", "C. Visitors today", "the same platform, the tower beyond")]
tw, th, head, foot = 760, 1351, 96, 104
sheet = Image.new("RGB", (tw * 3 + 80, head + th + foot + 20), "#ECE9E2")
d = ImageDraw.Draw(sheet)
d.text((34, 28), "LINGARAJ SHORT  -  CAST SHEET 3: THE CAST IN THE WORLD", fill="#222", font=font(40, True))
d.text((sheet.width - 640, 40), "set is a first pass: no trees yet, plain ground", fill="#555", font=font(24))
for i, (tag, title, note) in enumerate(LABELS):
    im = Image.open(os.path.join(OUT, tag + ".png")).convert("RGB").resize((tw, th), Image.LANCZOS)
    x = 20 + i * (tw + 20)
    sheet.paste(im, (x, head))
    d.text((x + 8, head + th + 14), title, fill="#222", font=font(32, True))
    d.text((x + 8, head + th + 58), note, fill="#555", font=font(23))
out = os.path.join(os.path.dirname(HERE), "cast", "sheet3_inworld.jpg")
sheet.save(out, quality=90)
print("sheet3", out, sheet.size)
