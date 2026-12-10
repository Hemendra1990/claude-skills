# make_tex.py - draws the prop textures (newspaper, watch face, phone screen) with PIL, outside Blender.
#   ~/.cache/depth-venv/bin/python -I make_tex.py
import os, sys, math, types, ast
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, "shots.py"), encoding="utf8").read()
tree = ast.parse(src)
ext = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "extra")
fns = {n.name: n for n in ast.walk(ext) if isinstance(n, ast.FunctionDef) and n.name in ("news", "watchface", "calls")}
from PIL import Image, ImageDraw, ImageFilter
ns = {"math": math}
for name, node in fns.items():
    node.col_offset = 0
    code = ast.unparse(node)
    exec(code, ns)
out = os.path.join(HERE, "out", "tex"); os.makedirs(out, exist_ok=True)
for name, fn in (("newspaper", "news"), ("watch", "watchface"), ("phone", "calls")):
    im = Image.new("RGB", (512, 1024), (12, 14, 18)); d = ImageDraw.Draw(im); ns[fn](im, d); im.save(os.path.join(out, name + ".png")); print("wrote", name)
