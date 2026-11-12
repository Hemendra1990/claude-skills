#!/usr/bin/env python3
"""contact sheet: sheet.py DIR OUT.jpg [cols] [cell_w]  (frames f*.jpg in DIR, labelled with frame numbers)"""
import sys, glob, os
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]; cols = int(sys.argv[3]) if len(sys.argv) > 3 else 4; cw = int(sys.argv[4]) if len(sys.argv) > 4 else 480
fs = sorted(glob.glob(os.path.join(d, "f*.jpg"))); ims = [Image.open(f) for f in fs]; ch = int(cw * ims[0].height / ims[0].width); rows = (len(ims) + cols - 1) // cols
S = Image.new("RGB", (cols * cw, rows * ch), "#000"); dr = ImageDraw.Draw(S)
for i, (f, im) in enumerate(zip(fs, ims)):
    x, y = (i % cols) * cw, (i // cols) * ch; S.paste(im.resize((cw, ch)), (x, y)); dr.rectangle((x, y, x + 70, y + 16), fill="#000"); dr.text((x + 3, y + 2), os.path.basename(f)[1:-4], fill="#fff")
S.save(out, quality=86); print(out, S.size)
