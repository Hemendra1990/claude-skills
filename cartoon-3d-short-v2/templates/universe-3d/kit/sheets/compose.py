import sys
from PIL import Image, ImageDraw, ImageFont
O, D = sys.argv[1], sys.argv[2]
F = '/Users/hemendra/.claude/skills/_katoon_original/fonts/Baloo2-ExtraBold.ttf'
f = lambda s: ImageFont.truetype(F, s)
BG = (14, 8, 40)
def im(n, w=None, h=None):
    i = Image.open(f'{O}/{n}.png').convert('RGB')
    if w: i = i.resize((w, round(i.height * w / i.width)), Image.LANCZOS)
    if h: i = i.resize((round(i.width * h / i.height), h), Image.LANCZOS)
    return i
def label(d, xy, t, s=30, c=(255, 255, 255), anchor='mm'):
    d.text(xy, t, font=f(s), fill=c, anchor=anchor, stroke_width=4, stroke_fill=(10, 4, 30))

# sheet 1: Kyu
S = Image.new('RGB', (2400, 2230), BG); d = ImageDraw.Draw(S)
label(d, (40, 55), 'WHYALAYA CHARACTER BIBLE  ·  KYU, the living question', 56, (92, 244, 255), 'lm')
h = im('kyu_hero', w=960); S.paste(h, (30, 120))
for i, (n, t) in enumerate([('kyu_front', 'FRONT'), ('kyu_three', 'THREE-QUARTER'), ('kyu_side', 'SIDE'), ('kyu_back', 'BACK')]):
    x = 1020 + (i % 2) * 675; y = 120 + (i // 2) * 605
    t_im = im(n, h=595); S.paste(t_im, (x + (650 - t_im.width) // 2, y)); label(d, (x + 325, y + 565), t, 30)
for i, (n, t) in enumerate([('expr_curious', 'CURIOUS'), ('expr_amazed', 'AMAZED: uncurls'), ('expr_afraid', 'AFRAID: coils, shrinks back'), ('expr_smug', 'SMUG')]):
    x = 30 + i * 590; t_im = im(n, w=575); S.paste(t_im, (x, 1370)); label(d, (x + 287, 2060), t, 30)
label(d, (1200, 2150), 'Glass shell · spiral ember · one floating part (Dot) · bead eyes with shell lids', 34, (255, 194, 51))
S.save(f'{D}/sheet1_kyu.jpg', quality=93)

# sheet 2: cast
lu = im('cast_lineup', w=2400)
S = Image.new('RGB', (2400, 120 + lu.height + 620 + 940 + 520), BG); d = ImageDraw.Draw(S)
label(d, (40, 60), 'WHYALAYA CAST  ·  one universe, one design law', 56, (92, 244, 255), 'lm')
S.paste(lu, (0, 120)); y = 120 + lu.height
b = im('cast_barfi', h=600); S.paste(b, (20, y + 10))
g = im('cast_ghanti', h=600); gw = 2400 - b.width - 60; g = g.crop(((g.width - gw) // 2, 0, (g.width - gw) // 2 + gw, 600)) if g.width > gw else g; gx = b.width + 40 + max(0, gw - g.width) // 2; S.paste(g, (gx, y + 10))
label(d, (20 + b.width // 2, y + 570), 'BARFIS (the cargo): Shiver · Gawk · Drama', 34)
label(d, (gx + g.width // 2, y + 570), 'GHANTIS: Boston · Calcutta · British residents', 34)
y += 620
t = im('cast_tudor', h=920); S.paste(t, (120, y + 10)); gm = im('cast_garmi', h=920); S.paste(gm, (1330, y + 10))
label(d, (120 + t.width // 2, y + 890), 'THE ICE KING (stylised Frederic Tudor)', 36)
label(d, (1330 + gm.width // 2, y + 890), 'GARMI (Heat), the antagonist', 36)
y += 940
s = im('silhouette', w=1200); S.paste(s, (600, y + 20)); label(d, (300, y + 220), 'SILHOUETTE', 40); label(d, (300, y + 275), 'TEST', 40)
S = S.crop((0, 0, 2400, y + 20 + s.height + 30))
S.save(f'{D}/sheet2_cast.jpg', quality=93)

# sheet 3: frame 0, full size plus phone safe-zone guide
a = im('frame0'); S = Image.new('RGB', (2200, 1920), BG); S.paste(a, (0, 0)); g = a.copy(); dd = ImageDraw.Draw(g, 'RGBA')
for r in [(0, 0, 1080, 240), (0, 1540, 1080, 1920), (940, 700, 1080, 1540)]:
    dd.rectangle(r, fill=(255, 40, 90, 90))
S.paste(g.resize((720, 1280), Image.LANCZOS), (1280, 200)); d = ImageDraw.Draw(S)
label(d, (1640, 120), 'FRAME 0, with Shorts UI areas', 42, (92, 244, 255))
label(d, (1640, 1580), 'Hidden in the block: a tiny arched', 34); label(d, (1640, 1630), 'window. The story ends at that window.', 34)
S.save(f'{D}/sheet3_frame0.jpg', quality=93)
print('ok')
