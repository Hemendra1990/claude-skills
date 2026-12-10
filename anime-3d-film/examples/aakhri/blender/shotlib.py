# shotlib.py - helpers for shots.py: line timings from the voice timeline, camera presets around a subject, places.
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.dirname(HERE)
VOICE_DIR = os.environ.get("AAKHRI_VOICE", "voice_el")
TL = json.load(open(os.path.join(FILM, VOICE_DIR, "timeline.json")))
FPS = TL["fps"]
ITEMS = {it["id"]: it for it in TL["items"]}
ORDER = [it["id"] for it in TL["items"]]
END = TL["frames"] + int(1.2 * FPS)

# ---------------------------------------------------------------- places on the set (metres; platform top z = 0)
MEERA_SPOT = (1.3, 2.0)        # her place every night: west edge of the big puddle, near the platform edge
ARJUN_SPOT = (3.7, 1.25)       # where he stands when he finally talks to her (on the puddle's far side)
PUDDLE = (2.5, 1.6)
BENCH_ARJUN = (11.0, -2.90)    # the bench he watches from (seat centre; he sits facing 180 = the tracks)
STALL = (-12.0, -3.36)         # Mohan behind his counter (back face y -3.15), clear of the stove (x -13.06..-12.74)
SM_DOOR = (-4.0, -2.95)        # in front of the station master's door (the door leaf is at y -3.6)
NOTICE = (6.0, -2.95)          # reading spot in front of the notice board
FOB_FOOT = (16.2, -2.4); FOB_TOP = (25.8, -2.4); FOB_Z = 5.7     # deck top
DIYA = (25.95, 9.4, 6.82)
END_LINE = (42.6, 0.0)
CLOCK = (3.0, -0.45, 2.6)
TRAIN_STOP = -57.675           # train origin x when coach 1 front door (local 34.65+23.65+0.975) stands opposite Meera (x 1.6)
COACH_FLOOR = 0.49             # Mark 3 vestibule/saloon floor above the platform, measured by ray (rail top -0.76)


def fob_z(p):
    """standing height on the footbridge stairs under a point: the TOP of the step under it (26 risers of 0.2154 m,
    0.36 m treads from x 16.26), the deck (5.7) past the last step, 0 before the first (contact_check 2026-11-20)"""
    import math as _m
    x = p.x if hasattr(p, "x") else p[0]
    if x < 16.26: return 0.0
    if x >= 25.62: return FOB_Z
    k = int(_m.floor((x - 16.26) / 0.36)) + 1
    return min(FOB_Z, 0.2154 * k + 0.05)            # 5 cm clear of the tread (contact_check)


def span(a, b=None, pre=0.0, post=0.0):
    """frames of line/beat a (through b): start, end. pre/post in seconds to widen."""
    b = b or a
    return int(ITEMS[a]["f0"] - pre * FPS), int(ITEMS[b]["f1"] + post * FPS)


def cuts(ids, f_end=None):
    """consecutive shots that tile the timeline: shot k runs from line k's start to the frame before line k+1's start"""
    out = []
    for k, i in enumerate(ids):
        f0 = ITEMS[i]["f0"]
        if k + 1 < len(ids): f1 = ITEMS[ids[k + 1]]["f0"] - 1
        elif f_end is not None: f1 = f_end
        else:                                            # a scene's last shot runs to the next scene's first frame (no uncovered gap)
            nxt = ORDER.index(i) + 1
            f1 = ITEMS[ORDER[nxt]]["f0"] - 1 if nxt < len(ORDER) else ITEMS[i]["f1"]
        out.append((f0, f1))
    return out


def orbit(subject, az, el, dist, lens=35.0, move="push", amt=1.0, z_look=None):
    """camera dict looking at subject (x, y, z). az: degrees round Z, 0 = camera on the -Y side looking +Y (toward the
    tracks), 90 = camera on +X looking -X. el: degrees up. move: push / pull / arcL / arcR / rise / drift / hold."""
    sx, sy, sz = subject
    def at(a, e, d):
        ar, er = math.radians(a), math.radians(e)
        return (sx + d * math.cos(er) * math.sin(ar), sy - d * math.cos(er) * math.cos(ar), sz + d * math.sin(er))
    look = (sx, sy, z_look if z_look is not None else sz)
    frm = at(az, el, dist)
    # every push/pull also arcs 7 deg: the background slides behind still subjects (parallax = subject motion)
    k = {"push": (7, 0, -0.30), "pull": (-7, 0, 0.30), "arcL": (-18, 0, 0), "arcR": (18, 0, 0), "rise": (0, 9, 0), "drift": (7, 2, -0.12),
         "hold": (4, 0, -0.08)}[move]                # x2.2 after the static-feel gate failed (87 % low seconds)
    to = at(az + k[0] * amt, el + k[1] * amt, dist * (1 + k[2] * amt))
    return {"from": frm, "to": to, "look": look, "look_to": look, "lens": lens}


# ---------------------------------------------------------------- coverage: long line-shots become 2-4 angles
# long_metrics on the 30 s test (2026-11-20): 12 picture changes a minute (ref >= 20, median 30.6), 6 in the first 30 s
# (ref >= 12). Every shot that is not an action beat, a prop insert or a moving-train shot is split into pieces of at
# most ~2.6 s; piece 0 keeps the planned camera, the others re-frame the same subject (closer / wider / other side).
VARIANTS = [(28, 0.62, 1.25, "push"), (-24, 1.4, 0.85, "arcL"), (12, 0.8, 1.1, "arcR"), (-40, 1.0, 1.0, "drift")]


def subcams(s, piece=2.6, maxk=4):
    c = s["cam"]; f0, f1 = s["f0"], s["f1"]; n = f1 - f0 + 1
    beat = any(it["type"] != "line" and it["f0"] == f0 for it in TL["items"])
    tr = s.get("train") or {}
    moving = tr and tr.get("x0") != tr.get("x1", tr.get("x0"))
    if c.get("track") or c.get("pov") or beat or moving or s.get("day") or s.get("nocover") or s.get("clock") or s.get("clock_jump") \
            or n <= piece * 1.25 * FPS:
        return [(f0, f1, c)]
    k = min(maxk, int(math.ceil(n / (piece * FPS))))
    lx, ly, lz = c["look"]; fx, fy, fz = c["from"]
    dx, dy, dz = fx - lx, fy - ly, fz - lz; dist = math.sqrt(dx * dx + dy * dy + dz * dz)
    az = math.degrees(math.atan2(dx, -dy)); el = math.degrees(math.asin(max(-1, min(1, dz / max(dist, 1e-6)))))
    lens = c.get("lens", 35.0); out = []
    for j in range(k):
        a = f0 + j * n // k; b = f0 + (j + 1) * n // k - 1 if j < k - 1 else f1
        if j == 0:
            frac = (b - a + 1) / n; to = c.get("to") or c["from"]
            cj = dict(c); cj["to"] = tuple(fv + (tv - fv) * frac for fv, tv in zip(c["from"], to))
        else:
            alts = []
            for q in range(len(VARIANTS) + 2):
                if q < len(VARIANTS):
                    off, ds, ls, mv = VARIANTS[(j - 1 + q + (f0 // 7)) % len(VARIANTS)]
                else:                                   # extra fallbacks: tighter on the same axis, then wider
                    off, ds, ls, mv = ((0, 0.6, 1.3, "push"), (0, 1.5, 0.8, "pull"))[q - len(VARIANTS)]
                alts.append(orbit((lx, ly, lz), az + off, el, max(0.9, dist * ds), min(85, lens * ls), mv, 0.6))
            cj = dict(alts[0]); cj["alts"] = alts
        out.append((a, b, cj))
    return out
