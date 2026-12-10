# compose_sheet.py OUTDIR [OUT.jpg] - tile cast_sheet.py's renders into one approval sheet: the lineup on top, then one row
# per character (neutral, aa, oo, sad, scared) with its name. System python3 + Pillow.
import os, sys
from PIL import Image, ImageDraw, ImageFont
d = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(d, "cast_sheet.jpg")
EX = ["neutral", "aa", "oo", "sad", "scared"]; W = 1920; T = W // len(EX)
names = sorted({f.split("_")[1] for f in os.listdir(d) if f.startswith("face_")})
lineup = Image.open(os.path.join(d, "cast_lineup.png")).convert("RGB").resize((W, W * 9 // 16))
sheet = Image.new("RGB", (W, lineup.height + T * len(names)), (20, 20, 24)); sheet.paste(lineup, (0, 0))
try: font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 40)
except OSError: font = ImageFont.load_default()
dr = ImageDraw.Draw(sheet)
for r, n in enumerate(names):
    y = lineup.height + r * T
    for c, e in enumerate(EX):
        p = os.path.join(d, "face_%s_%s.png" % (n, e))
        if os.path.exists(p): sheet.paste(Image.open(p).convert("RGB").resize((T, T)), (c * T, y))
    dr.text((16, y + 12), n, fill=(255, 230, 120), font=font, stroke_width=3, stroke_fill=(0, 0, 0))
sheet.save(out, quality=90); print("SHEET", out)
