# tile BlenderKit thumbnails for chosen short ids. usage: thumbs.py out.jpg id8 id8 ...  (reads find*.json in the same folder)
import json, subprocess, sys, pathlib, glob
from PIL import Image, ImageDraw
here = pathlib.Path(__file__).parent
idx = {}
for f in glob.glob(str(here / 'find*.json')):
    for q, rows in json.load(open(f)).items():
        for r in rows: idx[r['id'][:8]] = r
out, ids = sys.argv[1], sys.argv[2:]
d = here / 'thumbs'; d.mkdir(exist_ok=True)
W = 300; cols = 6; rows = (len(ids) + cols - 1) // cols
sheet = Image.new('RGB', (W * cols, (W + 40) * rows), '#111'); dr = ImageDraw.Draw(sheet)
for i, s in enumerate(ids):
    r = idx[s]; p = d / f'{s}.jpg'
    if not p.exists(): subprocess.run(['curl', '-s', '-m', '60', '-o', str(p), r['thumb']])
    try: im = Image.open(p).convert('RGB'); im.thumbnail((W, W))
    except Exception: im = Image.new('RGB', (W, W), '#400')
    x, y = (i % cols) * W, (i // cols) * (W + 40); sheet.paste(im, (x + (W - im.width) // 2, y))
    dr.text((x + 4, y + W + 2), f"{s} {r['name'][:26]}", fill='#ffd166'); dr.text((x + 4, y + W + 18), f"f={r['faces']} {r['mb']}MB {r['dims']}", fill='#9ad')
sheet.save(out, quality=88); print(out)
