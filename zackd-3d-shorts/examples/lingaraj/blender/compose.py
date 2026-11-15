# compose.py - stack the rendered rows / tiles into the two cast sheets and write the name labels (system python3 + Pillow).
#   python3 compose.py sheet1 | sheet2
import sys, os, json
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
CAST = os.path.join(os.path.dirname(HERE), "cast")


def font(sz, bold=False):
    for p, idx in (("/System/Library/Fonts/HelveticaNeue.ttc", 1 if bold else 0), ("/System/Library/Fonts/Helvetica.ttc", 1 if bold else 0)):
        try:
            return ImageFont.truetype(p, sz, index=idx)
        except Exception:
            pass
    return ImageFont.load_default()


def text_c(d, x, y, s, f, fill=(40, 38, 36)):
    w = d.textlength(s, font=f)
    d.text((x - w / 2, y), s, font=f, fill=fill)


def sheet1():
    src = os.path.join(HERE, "out", "sheet1")
    meta = json.load(open(os.path.join(src, "meta.json")))
    rows = [Image.open(os.path.join(src, r["file"])).convert("RGB") for r in meta["rows"]]
    W = rows[0].width
    head = 96
    sheet = Image.new("RGB", (W, head + sum(r.height for r in rows)), rows[0].getpixel((5, 5)))
    d = ImageDraw.Draw(sheet)
    y = head
    for im, r in zip(rows, meta["rows"]):
        sheet.paste(im, (0, y))
        for c in r["chars"]:
            text_c(d, c["x"], y + c["feet_y"] + 34, c["label"], font(34, True))
        y += im.height
    d.rectangle([0, 0, W, head], fill=(236, 233, 227))
    d.text((40, 26), "LINGARAJ SHORT  -  CAST SHEET 1", font=font(40, True), fill=(40, 38, 36))
    d.text((W - 40 - d.textlength("top row: leads   |   bottom row: period devotees (extras)", font=font(26)), 36),
           "top row: leads   |   bottom row: period devotees (extras)", font=font(26), fill=(90, 86, 80))
    out = os.path.join(CAST, "sheet1_cast.jpg")
    sheet.save(out, quality=93)
    print("WROTE", out, sheet.size)


def sheet2():
    src = os.path.join(HERE, "out", "sheet2")
    meta = json.load(open(os.path.join(src, "meta.json")))
    tiles = [Image.open(os.path.join(src, t["file"])).convert("RGB") for t in meta["tiles"]]
    tw, th = tiles[0].size
    cols = 4; rws = (len(tiles) + cols - 1) // cols
    head = 96; lab = 92
    sheet = Image.new("RGB", (tw * cols, head + rws * (th + lab)), (236, 233, 227))
    d = ImageDraw.Draw(sheet)
    for i, (im, t) in enumerate(zip(tiles, meta["tiles"])):
        x = (i % cols) * tw; y = head + (i // cols) * (th + lab)
        sheet.paste(im, (x, y))
        fp = os.path.join(src, t.get("face", ""))
        if os.path.exists(fp):
            fc = Image.open(fp).convert("RGB").resize((216, 216), Image.LANCZOS)
            sheet.paste(fc, (x + tw - 216 - 10, y + 10))
            d.rectangle([x + tw - 216 - 10, y + 10, x + tw - 10, y + 226], outline=(150, 146, 140), width=2)
        if i % cols:
            d.line([x, y + 8, x, y + th + lab - 8], fill=(205, 201, 195), width=2)
        text_c(d, x + tw / 2, y + th + 12, "%d. %s" % (i + 1, t["label"]), font(32, True))
        text_c(d, x + tw / 2, y + th + 52, t["note"], font(22), fill=(100, 96, 90))
    d.text((40, 26), "LINGARAJ SHORT  -  CAST SHEET 2: THE OFFICER, EIGHT POSES", font=font(40, True), fill=(40, 38, 36))
    out = os.path.join(CAST, "sheet2_lead.jpg")
    sheet.save(out, quality=93)
    print("WROTE", out, sheet.size)


{"sheet1": sheet1, "sheet2": sheet2}[sys.argv[1]]()
