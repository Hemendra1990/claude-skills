"""Join world frames into one film with the arch-family transitions, then mux the audio.
usage: assemble.py FRAMES_DIR OUT.mp4 [--step 1] [--audio voice/voice.wav] [--size 540x960] [--crf 17]
FRAMES_DIR holds <world>/f%05d.png named by global frame. Missing frames fall back to the nearest earlier one; a missing
world shows a labelled grey card, so the film can be watched while worlds are still being built."""
import os, sys, glob, bisect, argparse, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import timeline as tl

ap = argparse.ArgumentParser()
ap.add_argument('frames'); ap.add_argument('out')
ap.add_argument('--step', type=int, default=1); ap.add_argument('--audio', default=HERE + '/voice/voice.wav')
ap.add_argument('--size', default='540x960'); ap.add_argument('--crf', default='17')
A = ap.parse_args()
W, H = map(int, A.size.split('x'))

have = {}
for world in {s[1] for s in tl.SHOTS}:
    have[world] = sorted(int(os.path.basename(p)[1:6]) for p in glob.glob(f'{A.frames}/{world}/f*.png'))
cache = {}


def load(world, g, shot):
    L = have[world]
    lo, hi = tl.span(shot)[0] * tl.FPS - 1, tl.span(shot)[1] * tl.FPS + 1
    L = [x for x in L if lo <= x <= hi]
    if not L:
        im = Image.new('RGB', (W, H), (40, 40, 52))
        d = ImageDraw.Draw(im); f = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', W // 14)
        d.text((W // 2, H // 2), f'{world}\nt={g / tl.FPS:.1f}', font=f, fill=(220, 220, 230), anchor='mm', align='center')
        return np.asarray(im, np.float32)
    i = max(bisect.bisect_right(L, g) - 1, 0)
    k = (world, L[i])
    if k not in cache:
        if len(cache) > 40:
            cache.clear()
        im = Image.open(f'{A.frames}/{world}/f{L[i]:05d}.png').convert('RGB')
        if im.size != (W, H):
            im = im.resize((W, H), Image.LANCZOS)
        cache[k] = np.asarray(im, np.float32)
    return cache[k]


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def sm(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def arch_sdf(cx, cy, hw, hh):
    """Signed distance (negative inside) of an arched window: rectangle with a half-round top."""
    dx = np.abs(xx - cx) - hw
    top = cy - hh + hw
    rect = np.maximum(dx, np.maximum(top - yy, yy - (cy + hh)))
    circ = np.hypot(xx - cx, yy - top) - hw  # full disc: clipping it at the springline drew a bar across the arch
    return np.minimum(rect, circ)


rng = np.random.default_rng(5)


def noise_field(cell):
    n = rng.random((H // cell + 2, W // cell + 2)).astype(np.float32)
    return np.asarray(Image.fromarray(n, 'F').resize((W + 2 * cell, H + 2 * cell), Image.BICUBIC))[:H, :W]


frost_n = noise_field(max(W // 12, 2)) * 0.6 + noise_field(max(W // 50, 2)) * 0.3 + noise_field(2) * 0.1


def blend(kind, a, b, u, col):
    c = hexc(col)
    if kind == 'dip' or kind == 'flash':
        k = 1 - abs(u - 0.5) * 2
        base = a if u < 0.5 else b
        return base + (c - base) * sm(k)
    if kind in ('arch', 'iris', 'ripple', 'barn'):
        e = u * u * (3 - 2 * u)
        if kind == 'arch':
            hw = W * (0.02 + 1.25 * e ** 1.6); d = arch_sdf(W / 2, H * 0.52, hw, hw * 1.55 + H * 0.02)
        elif kind == 'iris':
            d = np.hypot(xx - W / 2, yy - H * 0.5) - (W * 0.02 + e ** 1.5 * H * 0.62)
        elif kind == 'ripple':
            r = np.hypot((xx - W / 2), (yy - H * 0.62) * 1.9)
            d = r - e ** 1.4 * H * 1.35 + np.sin(r / (W * 0.035) - u * 18) * W * 0.03 * (1 - e)
        else:
            d = np.abs(xx - W / 2) - e ** 1.5 * W * 0.56 + (yy - H / 2) ** 2 / H * 0.05 * (1 - e)
        m = sm(0.5 - d / (W * 0.012))[..., None]
        zoom = a
        out = zoom * (1 - m) + b * m
        rim = np.exp(-(d / (W * 0.018)) ** 2)[..., None] * math.sin(math.pi * u) ** 0.5
        glowr = np.exp(-np.abs(d) / (W * 0.07))[..., None] * 0.35 * math.sin(math.pi * u)
        return out + (c - out) * np.clip(rim + glowr, 0, 1)
    if kind == 'frost':
        # frost grows in from the corners, swaps the picture underneath, then melts back
        r = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)) / 1.414
        cover = 1 - abs(u - 0.55) / 0.55 if u < 0.55 else 1 - (u - 0.55) / 0.45
        m = sm((r + frost_n * 0.75 - (1.45 - cover * 1.75)) * 4)[..., None]
        base = a if u < 0.55 else b
        ice = c * (0.82 + 0.3 * frost_n[..., None]) + (frost_n[..., None] - 0.5) * 60
        return base + (np.clip(ice, 0, 255) - base) * m
    return a * (1 - u) + b * u


def frame(g):
    t = g / tl.FPS
    for i, (sid, world, a, b, sh) in enumerate(tl.SHOTS):
        if sid in tl.TRANS:
            kind, d, col = tl.TRANS[sid]
            if a - d / 2 <= t < a + d / 2 and a + d / 2 <= tl.DUR + 0.31:
                u = (t - (a - d / 2)) / d
                return blend(kind, load(tl.SHOTS[i - 1][1], g, i - 1), load(world, g, i), u, col)
    for i, (sid, world, a, b, sh) in enumerate(tl.SHOTS):
        if a <= t < b:
            return load(world, g, i)
    return load(tl.SHOTS[-1][1], g, len(tl.SHOTS) - 1)


cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(tl.FPS / A.step), '-i', '-']
if A.audio and os.path.exists(A.audio):
    cmd += ['-i', A.audio, '-c:a', 'aac', '-b:a', '320k', '-af', 'apad', '-shortest']  # 192k pushed true peak over 0 dBTP
cmd += ['-c:v', 'libx264', '-preset', 'medium', '-crf', A.crf, '-pix_fmt', 'yuv420p', '-t', str(tl.DUR), '-movflags', '+faststart', A.out]
os.makedirs(os.path.dirname(os.path.abspath(A.out)), exist_ok=True)  # a missing folder shows up as BrokenPipeError
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for g in range(0, tl.NFRAMES, A.step):
    p.stdin.write(np.clip(frame(g), 0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
print('wrote', A.out, 'exit', p.returncode, '| worlds with frames:', {k: len(v) for k, v in have.items()})
sys.exit(p.returncode)
