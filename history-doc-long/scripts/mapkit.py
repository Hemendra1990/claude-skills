#!/usr/bin/env python3
"""History-documentary map shots: Mercator, Natural Earth 1:50m land (public domain), parchment land on a dark sea,
graticule, labels in Cinzel, a route that grows with the narration and a ship marker at its head, eased camera.

Shot spec (inside doc.json):
  {"kind": "map", "view": [[lon, lat, span_deg], [lon, lat, span_deg]],     # camera from -> to (span = degrees of longitude across the frame)
   "route": [[lon, lat], ...], "route_u": [0.1, 0.85],                       # sea waypoints; drawn between these fractions of the shot
   "lanes": [{"route": [[lon, lat], ...], "u": 0.0, "alpha": 0.55}],        # optional faint dashed lanes, no ship (rest of a voyage)
                                                                            # longitudes may run past 180 (land is drawn with +-360 copies)
   "labels": [{"text": "BOMBAY", "ll": [72.83, 18.95], "dot": true, "u": 0.0}],  # u = when it appears
   "counter": [1818, 1819], "counter_label": "",                              # optional year counter bottom-right
   "style": "parchment" | "night",
   "fit": true | {"safe": [x0, y0, x1, y1], "push": 1.12, "min_span": 3}}   # auto view (preferred, see below)
"fit" (2026-11-25, user: "the map is being cut, show the whole lane from above"): the view is computed so the whole route,
every dot and every label's text stay inside the safe box (fractions of the frame; default keeps clear of the lower-third
super and the year counter) for the WHOLE shot; the camera pushes in slowly from push x the fitted span. Labels on the
east half put their text to the left of the dot so text points inward. The full lane is drawn faint and dashed from frame 0,
then the red track grows over it. Use explicit "view" only for a deliberate move that never hides the route.
Preview: mapkit.py shot.json out.png [u]
"""
import json, math, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import doclib as L

STYLES = {
    "parchment": dict(sea=(30, 44, 52), sea2=(18, 28, 35), land=(196, 176, 132), land2=(160, 136, 92), coast=(70, 52, 32),
                      grid=(120, 140, 150), label=(250, 240, 215), route=(200, 40, 30), glow=(255, 120, 60)),
    "night": dict(sea=(12, 18, 26), sea2=(6, 10, 16), land=(70, 62, 48), land2=(50, 44, 34), coast=(200, 170, 110),
                  grid=(60, 80, 95), label=(240, 220, 170), route=(235, 180, 70), glow=(255, 210, 120)),
}
_LAND = None


def merc_y(lat):
    lat = max(-84.0, min(84.0, lat))
    return math.degrees(math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))


def land_polys():
    global _LAND
    if _LAND is None:
        polys = []
        for f in json.load(open(os.path.join(L.MAPS, "ne_50m_land.geojson")))["features"]:
            g = f["geometry"]; cs = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            for poly in cs:
                ring = np.array(poly[0], dtype=np.float64)
                polys.append(np.stack([ring[:, 0], np.array([merc_y(v) for v in ring[:, 1]])], 1))
        _LAND = polys
    return _LAND


def view_polys(x0, x1, y0, y1, pad=5):
    """Land rings overlapping the view, with +-360 deg copies so a route can run past the date line (Cook's Pacific)."""
    for poly in land_polys():
        for sh in (-360.0, 0.0, 360.0):
            if poly[:, 0].max() + sh < x0 - pad or poly[:, 0].min() + sh > x1 + pad or poly[:, 1].max() < y0 - pad or poly[:, 1].min() > y1 + pad:
                continue
            yield poly if sh == 0 else poly + np.array([sh, 0.0])


def ship_glyph(d, x, y, heading_east, sc, col, al=255, hull=(40, 26, 18)):
    """A small full-rigged ship in profile (hull, three masts, square sails) at (x, y); faces east or west."""
    k = 1.0 if heading_east else -1.0
    s = 1.35 * sc
    P = lambda pts: [(x + k * px * s, y + py * s) for px, py in pts]
    d.polygon(P([(-26, 2), (24, 2), (18, 11), (-20, 11)]), fill=hull + (al,), outline=(10, 8, 6, al))
    d.polygon(P([(24, 2), (34, -4), (26, 3)]), fill=hull + (al,))
    for mx_, h in ((-14, 30), (0, 36), (13, 28)):
        d.line(P([(mx_, 2), (mx_, -h)]), fill=(30, 22, 16, al), width=max(1, int(2 * sc)))
        for t0, t1, w in ((-h + 2, -h * 0.62, 0.42), (-h * 0.58, -h * 0.22, 0.52), (-h * 0.18, -1, 0.58)):
            d.polygon(P([(mx_ - w * 16, t0), (mx_ + w * 16, t0), (mx_ + w * 18, t1), (mx_ - w * 18, t1)]), fill=col + (al,), outline=(90, 80, 60, al))


class MapShot:
    """Rasterises the bbox of the camera path once at the resolution of the closest view, then crops per frame."""

    def __init__(self, spec, W, H, cache_dir=None):
        self.s = spec; self.W, self.H = W, H
        self.st = STYLES[spec.get("style", "parchment")]
        self.fonts = {}
        if spec.get("fit") or "view" not in spec:
            self.views = self._fit(spec, W, H)
        else:
            v = spec["view"]; v = v if isinstance(v[0], (list, tuple)) else [v, v]
            self.views = [(lo, merc_y(la), sp) for lo, la, sp in v]
        min_span = min(x[2] for x in self.views)
        self.ppd = W / min_span * 1.25                       # pixels per degree, 25 % headroom
        xs = [x[0] for x in self.views]; ys = [x[1] for x in self.views]; sp = max(x[2] for x in self.views)
        pad_x = sp * 0.75; pad_y = sp * H / W * 0.75
        self.x0, self.x1 = min(xs) - pad_x, max(xs) + pad_x
        self.y0, self.y1 = min(ys) - pad_y, max(ys) + pad_y
        bw = int((self.x1 - self.x0) * self.ppd); bh = int((self.y1 - self.y0) * self.ppd)
        if bw * bh > 120e6:                                   # keep memory sane: lower resolution
            k = math.sqrt(120e6 / (bw * bh)); self.ppd *= k; bw = int(bw * k); bh = int(bh * k)
        key = L.h([spec.get("style"), self.x0, self.x1, self.y0, self.y1, round(self.ppd, 3)])
        cp = os.path.join(cache_dir, f"map_{key}.png") if cache_dir else None
        if cp and os.path.exists(cp):
            self.base = cv2.imread(cp)
        else:
            self.base = self._raster(bw, bh)
            if cp: os.makedirs(cache_dir, exist_ok=True); cv2.imwrite(cp, self.base)
        self.route = None
        if spec.get("route"):
            pts = np.array([(lo, merc_y(la)) for lo, la in spec["route"]], dtype=np.float64)
            self.route = self._smooth(pts)
            seg = np.linalg.norm(np.diff(self.route, axis=0), axis=1); self.rlen = np.concatenate([[0], np.cumsum(seg)])
            r1 = spec.get("route_u", [0.1, 0.85])[1]
            end = self.route[-1]
            for lab in spec.get("labels", []):             # the destination's name appears as the ship arrives
                lx, ly = lab["ll"][0], merc_y(lab["ll"][1])
                if math.hypot(lx - end[0], ly - end[1]) < max(0.8, 0.04 * float(self.rlen[-1])) and lab.get("u", 0) > 0:
                    lab["u"] = max(0.0, r1 - 0.04)

    def _fit(self, spec, W, H):
        """Views [(lon, merc_y, span) start, end] that keep route + dots + label text inside the safe box all shot long."""
        fit = spec.get("fit") if isinstance(spec.get("fit"), dict) else {}
        sx0, sy0, sx1, sy1 = fit.get("safe", [0.07, 0.10, 0.93, 0.74])
        push = fit.get("push", 1.12); min_span = fit.get("min_span", 3.0)
        sc = H / 1080.0
        labels = spec.get("labels", [])
        pts = [(lo, merc_y(la)) for lo, la in spec.get("route", [])] + [(l["ll"][0], merc_y(l["ll"][1])) for l in labels]
        pts += [(lo, merc_y(la)) for ln in spec.get("lanes", []) for lo, la in ln["route"]]
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        mid_lon = (min(xs) + max(xs)) / 2
        dd = ImageDraw.Draw(Image.new("RGB", (4, 4)))
        boxes = []
        for lab in labels:
            size = lab.get("size", 34) * sc
            tw = dd.textlength(lab["text"], font=self.font(int(size)))
            if "off" not in lab:                                    # text points inward
                lab["off"] = [-18 - tw / sc, 16] if lab["ll"][0] > mid_lon else [18, 16]   # below the dot: the ship sits on it
            dx, dy = lab["off"][0] * sc, lab["off"][1] * sc
            boxes.append((lab["ll"][0], merc_y(lab["ll"][1]), dx, dx + tw, max(-dy, 52 * sc), -dy - size * 1.15))   # room above for the ship
        span = max((max(xs) - min(xs)) / (sx1 - sx0), (max(ys) - min(ys)) / (sy1 - sy0) * W / H, min_span)
        for _ in range(8):
            k = W / span; r = 12 * sc / k                            # dot + glow radius in degrees
            bx0, bx1, by0, by1 = min(xs) - r, max(xs) + r, min(ys) - r, max(ys) + r
            for x, y, a, b, up, dn in boxes:
                bx0 = min(bx0, x + a / k); bx1 = max(bx1, x + b / k)
                by1 = max(by1, y + up / k); by0 = min(by0, y + dn / k)
            span = max((bx1 - bx0) / (sx1 - sx0), (by1 - by0) / (sy1 - sy0) * W / H, min_span)
        k = W / span
        cx = (bx0 + bx1) / 2 - ((sx0 + sx1) / 2 - 0.5) * W / k
        cy = (by0 + by1) / 2 + ((sy0 + sy1) / 2 * H - H / 2) / k
        self.fit_info = dict(span=round(span, 2), lon=round(cx, 2), bbox=[round(v, 2) for v in (bx0, bx1, by0, by1)])
        return [(cx, cy, span * push), (cx, cy, span)]

    def _smooth(self, P, n=24):
        if len(P) < 3: return np.array([P[0] + (P[-1] - P[0]) * u for u in np.linspace(0, 1, 64)])
        P = np.vstack([P[0], P, P[-1]]); out = []
        for i in range(1, len(P) - 2):
            p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
            for u in np.linspace(0, 1, n, endpoint=False):
                out.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
        out.append(P[-2]); return np.array(out)

    def _px(self, x, y):  # projected degrees -> base raster pixels (y down)
        return (x - self.x0) * self.ppd, (self.y1 - y) * self.ppd

    def _raster(self, bw, bh):
        st = self.st
        ys = np.linspace(0, 1, bh)[:, None]
        sea = (np.array(st["sea"])[None, None, :] * (1 - ys[..., None] * 0.0) )
        img = Image.new("RGB", (bw, bh), st["sea"])
        # sea gradient (lighter near coasts comes from the blurred land mask below)
        mask = Image.new("L", (bw, bh), 0); md = ImageDraw.Draw(mask)
        for poly in view_polys(self.x0, self.x1, self.y0, self.y1):
            pts = [self._px(x, y) for x, y in poly]
            md.polygon(pts, fill=255)
        m = np.asarray(mask, dtype=np.float32) / 255.0
        rad = max(3, int(bw / 300))
        halo = np.asarray(mask.filter(ImageFilter.GaussianBlur(rad * 4)), dtype=np.float32) / 255.0
        inner = np.asarray(mask.filter(ImageFilter.GaussianBlur(rad * 2)), dtype=np.float32) / 255.0
        rng = np.random.default_rng(7)
        noise = cv2.GaussianBlur(rng.standard_normal((bh // 4 + 1, bw // 4 + 1)).astype(np.float32), (0, 0), 3)
        noise = cv2.resize(noise, (bw, bh)) * 0.6 + cv2.resize(rng.standard_normal((bh // 2 + 1, bw // 2 + 1)).astype(np.float32), (bw, bh)) * 0.25
        sea_c = np.array(st["sea"], np.float32); sea2 = np.array(st["sea2"], np.float32)
        land_c = np.array(st["land"], np.float32); land2 = np.array(st["land2"], np.float32)
        vgrad = np.linspace(0, 1, bh, dtype=np.float32)[:, None, None]
        seaimg = sea2 + (sea_c - sea2) * (0.55 + 0.45 * halo[..., None]) + noise[..., None] * 3
        # land: darker toward the coast edge (inner < 1), paper noise
        landimg = land2 + (land_c - land2) * np.clip(inner * 1.25 - 0.1, 0, 1)[..., None] + noise[..., None] * 7
        out = seaimg * (1 - m[..., None]) + landimg * m[..., None]
        out = np.clip(out, 0, 255).astype(np.uint8)
        img = Image.fromarray(out)
        d = ImageDraw.Draw(img, "RGBA")
        # graticule every 10 degrees
        g = st["grid"] + (40,)
        lw = max(1, int(bw / 3000))
        for lon in range(-540, 541, 10):
            x, _ = self._px(lon, 0)
            if 0 <= x <= bw: d.line([(x, 0), (x, bh)], fill=g, width=lw)
        for lat in range(-80, 81, 10):
            _, y = self._px(0, merc_y(lat))
            if 0 <= y <= bh: d.line([(0, y), (bw, y)], fill=g, width=lw)
        # coastline stroke
        cl = max(1, int(round(2.6 * self.H / 1080)))               # ~2 px on screen at any zoom (ppd/14 gave 40 px borders when close)
        for poly in view_polys(self.x0, self.x1, self.y0, self.y1):
            pts = [self._px(x, y) for x, y in poly]
            d.line(pts + [pts[0]], fill=st["coast"] + (200,), width=cl)
        return cv2.cvtColor(np.asarray(img), cv2.COLOR_RGB2BGR)

    def font(self, size, bold=True):
        k = (size, bold)
        if k not in self.fonts:
            f = ImageFont.truetype(L.FONT_TITLE, size)
            try: f.set_variation_by_name("Bold" if bold else "Regular")
            except Exception: pass
            self.fonts[k] = f
        return self.fonts[k]

    def _dash(self, d, sp, col, al, sc, dash=22, gap=14, w=4):
        dash, gap, acc, on = dash * sc, gap * sc, 0.0, True
        for (x0, y0), (x1, y1) in zip(sp[:-1], sp[1:]):
            seg = math.hypot(x1 - x0, y1 - y0); t = 0.0
            while t < seg:
                step = min(seg - t, (dash if on else gap) - acc)
                if on:
                    a0, a1 = t / seg, (t + step) / seg
                    d.line([(x0 + (x1 - x0) * a0, y0 + (y1 - y0) * a0), (x0 + (x1 - x0) * a1, y0 + (y1 - y0) * a1)],
                           fill=col + (int(255 * al),), width=max(2, int(w * sc)))
                t += step; acc += step
                if acc >= (dash if on else gap) - 1e-6: acc = 0.0; on = not on

    def cam(self, u):
        e = L.ease(u)
        (ax, ay, asp), (bx, by, bsp) = self.views[0], self.views[-1]
        # zoom interpolated in log space so the speed feels constant
        sp = math.exp(L.lerp(math.log(asp), math.log(bsp), e))
        return L.lerp(ax, bx, e), L.lerp(ay, by, e), sp

    def to_screen(self, x, y, c):
        cx, cy, sp = c; k = self.W / sp
        return self.W / 2 + (x - cx) * k, self.H / 2 - (y - cy) * k

    def frame(self, u):
        """u in [0,1] over the shot -> BGR uint8 frame"""
        c = self.cam(u); cx, cy, sp = c
        s = self.W / sp / self.ppd                                    # base px -> screen px
        bx, by = self._px(cx, cy)
        M = np.float32([[s, 0, self.W / 2 - bx * s], [0, s, self.H / 2 - by * s]])
        fr = cv2.warpAffine(self.base, M, (self.W, self.H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        img = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).convert("RGBA")
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        st = self.st; sc = self.H / 1080.0
        head = None
        for ln in self.s.get("lanes", []):                           # extra faint lanes: the rest of a voyage, a route not taken
            if "_pts" not in ln:
                ln["_pts"] = self._smooth(np.array([(lo, merc_y(la)) for lo, la in ln["route"]], dtype=np.float64))
            la_ = min(1.0, max(0.0, (u - ln.get("u", 0.0)) / 0.08)) * ln.get("alpha", 0.55)
            if la_ > 0:
                self._dash(d, [self.to_screen(x, y, c) for x, y in ln["_pts"]], st["label"], la_, sc, 16, 14, 3)
        if self.route is not None and self.s.get("lane", True):     # the whole lane, faint and dashed, from frame 0
            la = min(1.0, u / 0.06 + 0.35)
            sp = [self.to_screen(x, y, c) for x, y in self.route]
            dash, gap, acc, on = 22 * sc, 14 * sc, 0.0, True
            for (x0, y0), (x1, y1) in zip(sp[:-1], sp[1:]):
                seg = math.hypot(x1 - x0, y1 - y0); t = 0.0
                while t < seg:
                    step = min(seg - t, (dash if on else gap) - acc)
                    if on:
                        a0, a1 = t / seg, (t + step) / seg
                        d.line([(x0 + (x1 - x0) * a0, y0 + (y1 - y0) * a0), (x0 + (x1 - x0) * a1, y0 + (y1 - y0) * a1)],
                               fill=st["label"] + (int(205 * la),), width=max(2, int(4 * sc)))
                    t += step; acc += step
                    if acc >= (dash if on else gap) - 1e-6: acc = 0.0; on = not on
        if self.route is not None:
            r0, r1 = self.s.get("route_u", [0.1, 0.85])
            q = min(1.0, max(0.0, (u - r0) / max(1e-6, r1 - r0)))
            q = L.ease(q, "io")
            if q > 0:
                Lr = self.rlen[-1] * q; n = int(np.searchsorted(self.rlen, Lr))
                pts = [self.to_screen(x, y, c) for x, y in self.route[:max(1, n)]]
                if n < len(self.route):
                    a = self.route[n - 1] if n > 0 else self.route[0]; b = self.route[n]
                    f = (Lr - self.rlen[n - 1]) / max(1e-9, self.rlen[n] - self.rlen[n - 1]) if n > 0 else 0
                    pts.append(self.to_screen(*(a + (b - a) * f), c))
                head = pts[-1]
                if len(pts) > 1:
                    glow = Image.new("RGBA", img.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
                    gd.line(pts, fill=st["glow"] + (170,), width=int(18 * sc), joint="curve")
                    ov = Image.alpha_composite(ov, glow.filter(ImageFilter.GaussianBlur(8 * sc))); d = ImageDraw.Draw(ov)
                    d.line(pts, fill=st["route"] + (255,), width=int(7 * sc), joint="curve")
        for lab in self.s.get("labels", []):
            la = lab.get("u", 0.0)
            al = min(1.0, max(0.0, (u - la) / 0.06)) if u >= la else 0.0
            if al <= 0: continue
            x, y = self.to_screen(lab["ll"][0], merc_y(lab["ll"][1]), c)
            if lab.get("dot", True):
                rr = 7 * sc
                d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=st["label"] + (int(255 * al),), outline=(20, 15, 10, int(220 * al)), width=max(1, int(2 * sc)))
            f = self.font(int(lab.get("size", 34) * sc))
            dx, dy = lab.get("off", [18, 16])
            tx, ty = x + dx * sc, y + dy * sc
            tw = d.textlength(lab["text"], font=f)
            if tx + tw > self.W - 24 * sc: tx = x - 16 * sc - tw       # flip left rather than run off the edge
            if tx < 24 * sc: tx = x + 16 * sc
            if ty < 12 * sc: ty = y + 14 * sc
            for ox, oy in ((-2, 0), (2, 0), (0, -2), (0, 2), (2, 2)):
                d.text((tx + ox * sc, ty + oy * sc), lab["text"], font=f, fill=(10, 8, 6, int(200 * al)))
            d.text((tx, ty), lab["text"], font=f, fill=st["label"] + (int(255 * al),))
        if self.route is not None and self.s.get("ship", True):
            r0, r1 = self.s.get("route_u", [0.1, 0.85])
            q = L.ease(min(1.0, max(0.0, (u - r0) / max(1e-6, r1 - r0))), "io")
            Lr = self.rlen[-1] * q; n_ = int(np.searchsorted(self.rlen, Lr)); n_ = max(1, min(n_, len(self.route) - 1))
            a = self.route[n_ - 1]; b = self.route[n_]
            f = (Lr - self.rlen[n_ - 1]) / max(1e-9, self.rlen[n_] - self.rlen[n_ - 1])
            pos = a + (b - a) * min(1.0, max(0.0, f))
            hx, hy = self.to_screen(*pos, c)
            east = (b - a)[0] >= 0
            # wake: a fading line behind the ship
            back = [self.to_screen(*p_, c) for p_ in self.route[max(0, n_ - 6):n_]] + [(hx, hy)]
            if len(back) > 1:
                d.line(back, fill=(245, 240, 225, 150), width=max(1, int(3 * sc)))
            ship_glyph(d, hx, hy - 4 * sc, east, sc, (236, 228, 205))
        elif head is not None:
            x, y = head; rr = 11 * sc
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 245, 225, 255), outline=st["route"] + (255,), width=max(1, int(3 * sc)))
        if self.s.get("counter"):
            y0, y1 = self.s["counter"]; r0, r1 = self.s.get("route_u", [0.1, 0.85])
            q = min(1.0, max(0.0, (u - r0) / max(1e-6, r1 - r0)))
            yr = int(round(L.lerp(y0, y1, q)))
            f = self.font(int(64 * sc)); txt = f"{self.s.get('counter_label', '')}{yr}"
            tw = d.textlength(txt, font=f)
            d.text((self.W - tw - 90 * sc + 3, self.H - 150 * sc + 3), txt, font=f, fill=(0, 0, 0, 160))
            d.text((self.W - tw - 90 * sc, self.H - 150 * sc), txt, font=f, fill=st["label"] + (255,))
        img = Image.alpha_composite(img, ov)
        return cv2.cvtColor(np.asarray(img.convert("RGB")), cv2.COLOR_RGB2BGR)


if __name__ == "__main__":
    spec = json.load(open(sys.argv[1])); u = float(sys.argv[3]) if len(sys.argv) > 3 else 0.6
    m = MapShot(spec, 1920, 1080); cv2.imwrite(sys.argv[2], m.frame(u)); print("wrote", sys.argv[2])
