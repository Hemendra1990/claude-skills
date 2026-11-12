# Build a blind A/B panel: six frames of our short and six of the reference, same crop, neutral names, no hint of who made which.
# usage: mkpanel.py <out_dir> <ours_is: A|B> <video.mp4> <ours frames comma list> <reference jpgs comma list>
import sys, os, subprocess
from PIL import Image, ImageDraw
out, ours_is, video, frames, refs = sys.argv[1:6]
os.makedirs(out, exist_ok=True)
CROP = (0.0, 0.0, 0.925, 0.86)   # cuts the player buttons and channel name off the reference; the same crop is applied to ours
def crop(im):
    w, h = im.size; im = im.crop((int(CROP[0] * w), int(CROP[1] * h), int(CROP[2] * w), int(CROP[3] * h)))
    return im.resize((720, int(720 * im.size[1] / im.size[0])), Image.LANCZOS)
ours = []
for f in frames.split(','):
    p = os.path.join(out, f'_o{f}.png')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-vf', f'select=eq(n\\,{f})', '-frames:v', '1', p], check=True)
    ours.append(crop(Image.open(p).convert('RGB'))); os.remove(p)
ref = [crop(Image.open(r).convert('RGB')) for r in refs.split(',')]
sets = {'A': ours, 'B': ref} if ours_is == 'A' else {'A': ref, 'B': ours}
for k, ims in sets.items():
    for i, im in enumerate(ims): im.save(os.path.join(out, f'{k}{i + 1}.jpg'), quality=93)
w, h = sets['A'][0].size; tw, th = 380, int(380 * h / w)
sheet = Image.new('RGB', (tw * 6, th * 2 + 60), '#14121f'); d = ImageDraw.Draw(sheet)
for r, k in enumerate('AB'):
    d.text((8, r * (th + 30) + 8), f'SET {k}', fill='#ffe070')
    for i, im in enumerate(sets[k]): sheet.paste(im.resize((tw, th), Image.LANCZOS), (i * tw, r * (th + 30) + 30))
sheet.save(os.path.join(out, 'sheet.jpg'), quality=90)
print(out, 'ours =', ours_is, w, h)
