"""Shared helpers for the history-doc-long scripts: paths, easing, fonts, doc.json loading."""
import json, math, os, hashlib

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(SKILL, "assets", "fonts")
MAPS = os.path.join(SKILL, "assets", "maps")
FONT_TITLE = os.path.join(FONTS, "Cinzel.ttf")          # Trajan-like caps (OFL)
FONT_BODY = os.path.join(FONTS, "EBGaramond.ttf")       # serif body (OFL)
FONT_ITALIC = os.path.join(FONTS, "EBGaramond-Italic.ttf")


def load(path):
    d = json.load(open(path))
    d.setdefault("fps", 24); d.setdefault("w", 1920); d.setdefault("h", 1080)
    d["_root"] = os.path.dirname(os.path.abspath(path))
    return d


def rpath(doc, p):
    if p is None: return None
    p = os.path.expanduser(p)
    return p if os.path.isabs(p) else os.path.join(doc["_root"], p)


def ease(u, kind="io"):
    """Documentary moves: near-linear middle, soft start and stop."""
    u = min(1.0, max(0.0, u))
    if kind == "lin": return u
    if kind == "in": return u * u
    if kind == "out": return 1 - (1 - u) ** 2
    # 'io': cosine ramps over the first/last 18 %, linear between (keeps constant speed while VO talks)
    r = 0.18
    v = 1.0 / (1.0 - r)          # speed of the linear part
    if u < r: return v * (u * u) / (2 * r)
    if u > 1 - r: return 1 - v * ((1 - u) ** 2) / (2 * r)
    return v * (u - r / 2)


def lerp(a, b, u): return a + (b - a) * u


def h(obj):
    return hashlib.sha1(json.dumps(obj, sort_keys=True, default=str).encode()).hexdigest()[:12]


def words(text):
    import re
    return [w for w in re.findall(r"[A-Za-z0-9'’\-]+", text or "") if w.strip("-")]


def sentences(text):
    import re
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", (text or "").strip()) if s.strip()]
