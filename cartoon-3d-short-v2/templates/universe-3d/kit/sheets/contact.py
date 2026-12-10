"""Contact sheet of rendered frames: contact.py OUT.jpg DIR_or_files... [--cols 5] [--w 270]. Labels show the time of each global frame."""
import sys, os, glob, argparse
from PIL import Image, ImageDraw, ImageFont
ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('src', nargs='+'); ap.add_argument('--cols', type=int, default=5); ap.add_argument('--w', type=int, default=270)
A = ap.parse_args()
files = []
for s in A.src:
    files += sorted(glob.glob(s + '/f*.png')) if os.path.isdir(s) else [s]
W, H = A.w, int(A.w * 16 / 9)
rows = (len(files) + A.cols - 1) // A.cols
S = Image.new('RGB', (A.cols * (W + 4), rows * (H + 4)), (255, 255, 255))
f = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', max(W // 18, 11))
for i, p in enumerate(files):
    im = Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(im)
    n = os.path.basename(p)
    lab = f'{int(n[1:6]) / 30:.2f}s' if n.startswith('f') and n[1:6].isdigit() else n
    d.rectangle((0, 0, W // 4, W // 12), fill=(0, 0, 0)); d.text((4, 2), lab, font=f, fill=(255, 255, 0))
    S.paste(im, ((i % A.cols) * (W + 4), (i // A.cols) * (H + 4)))
S.save(A.out, quality=90); print(A.out, S.size)
