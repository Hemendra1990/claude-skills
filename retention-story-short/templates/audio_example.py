# Soundtrack of "The King Who Packed His Own Water": original score + synthesized SFX + mix, numpy/scipy only.
# Picture constants mirror src/videos/lemon/story.ts (TOTAL 2056 f @ 30 fps; beats = word starts in voice_vs/words.json).
# Standard mix (skill): music bed +3 dB, SFX events -6 dB, voice gain only; ducks under speech + punch words;
# per-word adaptive duck keeps every word clear of the beds. Writes mix.wav (48 kHz stereo 24-bit, exact length),
# stem_voice/music/sfx.wav, cues.md.
import os, json
import numpy as np
from scipy import ndimage, signal
from dsp import (SR, TAU, ns, tt, rng, dbg, lp, hp, bp, reson, colored, smooth_noise, fades, phase, modal, pan, st, place,
                 make_ir, convolve_st, integrated, momentary_max, true_peak, lra, read_wav, write_wav)
import instruments as I
import sfx_gen as G

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
VOICE_DIR = os.path.join(ROOT, "voice_vs")
FPS = 30
B = json.load(open(os.path.join(HERE, "beats.json")))
TOTAL = B["total"]
DUR = TOTAL / FPS
N = ns(DUR)
TARGET_LUFS, CEIL_DBTP = -14.0, -1.0
DUCK_DB, SFX_DB, MUSIC_TRIM = -1.5, -9.0, -1.0
fr = lambda f: f / FPS


# ---------------- v2: old authoring time -> new time through the edit list (story.ts EDL) ----------------
EDL = [(0, TOTAL, 0, TOTAL)]
OLD_SHOTS = [0,146,271,332,403,608,678,725,777,854,896,996,1104,1141,1243,1503,1556,1689,1790,1969,2056]
def remap(t):
    o = t * FPS
    for a, b, oa, ob in EDL:
        if oa <= o < ob: return (a + (o - oa) * (b - a) / (ob - oa)) / FPS
    return None
def to_old(f):
    for a, b, oa, ob in EDL:
        if a <= f < b: return oa + (f - a) * (ob - oa) / (b - a)
    return EDL[-1][3]
def shot_of(o):
    i = 0
    while i + 1 < len(OLD_SHOTS) - 1 and o >= OLD_SHOTS[i + 1]: i += 1
    return i
JOINS = []
for f in range(1, TOTAL):
    a, b = to_old(f - 1), to_old(f)
    if (abs(b - a) > 6 or shot_of(a) != shot_of(b) or (a < 795 <= b)) and f - (JOINS[-1] if JOINS else -99) > 8: JOINS.append(f)

# ---------------- picture beats (story.ts W, frames, OLD timeline) ----------------
Wf = dict(y1995=4, robbed=41, banks=55, mask=76, his=97, face=101, lemon=122, juice=128, name=146, mcA=165, wheeler=178, friend=201, secret=216,
  lemon2=229, invisible=248, ink=256, so=271, rub=274, face2=287, cameras=299, cant=307, see=318, mcA2=332, stupid=357, wanted=375, proof=383,
  rubbed=419, lemon3=428, over=447, face3=458, burned=476, barely=493, took=518, polaroid=524, himself=541, photo=558, came=563, no=581, nothing=597,
  detectives=608, aimed=635, wrong=658, mcA3=678, thought=688, im=701, invisible2=707, january=725, sixth=733, broad=754, daylight=760, walked=779, bank=795, noMasks=810, just=832, juice2=835,
  then=854, robbed2=862, another=870, cam1=902, cam2=925, got=934, everything=940, chin=961, eyebrow=979, months=996, face4=1019, news=1060, less=1076, hour=1093, police=1108, door=1130,
  showed=1144, tape=1158, believe=1183, but=1200, wore=1206, lemon4=1215, juice3=1221, luckily=1243, smelled=1266, wonderful=1276, unluckily=1297, camera=1335,
  here=1349, problem=1366, hides=1412, words=1425, hide=1447, paper=1456, mcA4=1470, paper2=1491, got2=1506, years=1523, prison=1539, professor=1566, read=1575, question=1614, wrong2=1656, sure=1677,
  tested=1701, people=1727, least=1746, most=1766, confident=1772, today=1790, dunning=1816, effect=1838, so2=1854, invisible3=1891, taught=1912, classrooms=1924, world=1954, honestly=1969, more=1999, juice4=2005, end=2013)
T = {k: fr(v) for k, v in Wf.items()}
FLASH = fr(144); SNAP = fr(543); CLANG = fr(1541); BAMS = [fr(1112), fr(1121), fr(1131)]; OFFICER = fr(2036); OH = fr(2044)
SHOTS = [(1, 0, 146), (2, 146, 271), (3, 271, 332), (4, 332, 403), (5, 403, 608), (6, 608, 678), (7, 678, 725), (8, 725, 777), (9, 777, 854), (10, 854, 896), (11, 896, 996), (12, 996, 1104), (13, 1104, 1141), (14, 1141, 1243), (15, 1243, 1503), (16, 1503, 1556), (17, 1556, 1689), (18, 1689, 1790), (19, 1790, 1969), (20, 1969, TOTAL)]
st_ = lambda i: fr(SHOTS[i - 1][1])
en_ = lambda i: fr(SHOTS[i - 1][2])

R = rng(2026)
def rr(): return rng(int(R.integers(1 << 30)))
def lufs_m(x): return momentary_max(st(x))
def lufs_i(x): return integrated(st(x))

# =====================================================================================================
# SOUND GENERATORS (own synthesis)
# =====================================================================================================
def thud(r, a=1.0, f=55, dur=0.7):
    t = tt(dur)
    y = np.sin(phase(f * (1 + 0.8 * np.exp(-t / 0.03)))) * np.exp(-t / 0.18) + lp(r.standard_normal(len(t)), 300) * np.exp(-t / 0.06) * 0.7
    return fades(y * a, 0.001, 0.1)
def trumpet(r, f0=520, dur=0.7, a=1.0, shake=0.0):
    """an elephant trumpet: a bright brassy buzz gliding up, then breaking and falling; f0 ~ 300 adult, 900 baby squeak"""
    t = tt(dur); u = t / dur
    f = f0 * (0.72 + 0.5 * np.minimum(1, u / 0.3) - 0.28 * np.maximum(0, (u - 0.6) / 0.4)) * (1 + 0.014 * np.sin(TAU * 27 * t)) * (1 + shake * np.sin(TAU * 9 * t))
    ph = phase(f); y = sum(np.sin(ph * h) / h ** 0.65 for h in range(1, 11))
    y = np.tanh(y * 1.4)
    y = 0.65 * bp(y, f0 * 0.9, f0 * 3.6, 1) + 0.5 * bp(y, f0 * 4, min(9000, f0 * 9), 1)
    y += hp(r.standard_normal(len(t)), 2000) * 0.05
    return fades(y * np.sin(np.pi * np.minimum(1, u * 1.02)) ** 0.35 * a, 0.015, 0.05)
def rumble(dur, r, a=1.0, f=42):
    t = tt(dur); y = np.sin(phase(f * (1 + 0.1 * smooth_noise(len(t), r, 3)))) + 0.4 * np.sin(phase(2.03 * f)); return fades(y * a, 0.15, 0.3)
def footfall(r, a=1.0, big=1.0):
    d = 0.35; t = tt(d); y = np.sin(phase(62 / big * (1 + 0.8 * np.exp(-t / 0.02)))) * np.exp(-t / (0.09 * big)) + lp(r.standard_normal(len(t)), 900) * np.exp(-t / 0.03) * 0.5
    return fades(y * a, 0.0008, 0.05)
def plop(r, a=1.0, f=320):
    t = tt(0.18); y = np.sin(phase(f * (1 + 1.6 * t / 0.18))) * np.exp(-t / 0.05); return fades(y * a, 0.001, 0.02)
def smack(r, a=1.0):
    t = tt(0.25); y = bp(r.standard_normal(len(t)), 500, 4500, 1) * np.exp(-t / 0.012) * 1.6 + np.sin(phase(170 * (1 + np.exp(-t / 0.015)))) * np.exp(-t / 0.05); return fades(y * a, 0.0004, 0.02)
def mud_splat(r, a=1.0, big=1.0):
    d = 0.6; t = tt(d); s = bp(r.standard_normal(len(t)), 250, 2600, 1) * np.exp(-t / (0.04 * big)) * 1.2
    f = np.sin(phase(r.uniform(70, 110) * (1 + 0.6 * np.exp(-t / 0.02)))) * np.exp(-t / (0.1 * big))
    g = G.bubbles(d, r, 40 * big, 250, 1200, (0.006, 0.02)) * 0.3 * np.exp(-t / 0.2)
    return fades((s + f + g) * a, 0.0005, 0.05)
def slurp(dur, r, a=1.0):
    t = tt(dur); f = 500 + 900 * (t / dur) ** 1.5; y = G.bubbles(dur, r, 26, 300, 1800, (0.008, 0.03)); return fades(y + 0.3 * bp(r.standard_normal(len(t)), 600, 2500, 1) * (0.5 + 0.5 * np.sin(phase(f / 80))), 0.03, 0.08) * a
def suck(r, a=1.0):
    t = tt(0.22); f = 420 + 300 * t / 0.22; return fades(np.sin(phase(f)) * np.sin(np.pi * t / 0.22) ** 2 * a, 0.004, 0.02)
def boing(r, f0=180, a=1.0, dur=0.5):
    t = tt(dur); f = f0 * (1 + 0.6 * np.sin(TAU * 11 * t) * np.exp(-t / 0.15)); return fades(np.sin(phase(f)) * np.exp(-t / 0.2) * a, 0.001, 0.05)
def slide_whistle(r, f0, f1, dur, a=1.0):
    t = tt(dur); f = f0 + (f1 - f0) * (t / dur); y = np.sin(phase(f * (1 + 0.012 * np.sin(TAU * 6 * t)))); return fades(y * a, 0.01, 0.03)
def coin_ding(r, a=1.0, f=2400):
    return fades(modal(0.4, [(f, 1.0, 0.12), (f * 2.76, 0.5, 0.06), (f * 5.4, 0.2, 0.03)], r) * a, 0.0004, 0.05)
def twinkle(r, a=1.0):
    y = np.zeros(ns(0.8))
    for k in range(6):
        x = coin_ding(r, r.uniform(0.4, 0.9), 2600 + 300 * k); i = ns(k * 0.07); y[i:i + len(x)] += x[: len(y) - i]
    return y * a
def drip(r, a=1.0):
    t = tt(0.1); return fades(np.sin(phase(900 + 900 * t / 0.1)) * np.exp(-t / 0.025) * a, 0.0005, 0.01)
def sputter(r, a=1.0):
    """calf blowing water: a wet raspberry"""
    d = 0.45; t = tt(d); y = np.sign(np.sin(phase(70 + 30 * np.sin(TAU * 4 * t)))) * 0.6 + bp(r.standard_normal(len(t)), 800, 4000, 1) * 0.6
    return fades(lp(y, 2600) * np.sin(np.pi * t / d) * a, 0.005, 0.03)
def pop_sfx(r, a=1.0, f=600):
    t = tt(0.12); return fades(np.sin(phase(f * (1 + 2 * np.exp(-t / 0.01)))) * np.exp(-t / 0.03) * a, 0.0005, 0.02)
def frogs(dur, r, a=1.0):
    y = np.zeros(ns(dur)); k = 0.1
    while k < dur - 0.3:
        x = bp(np.sign(np.sin(phase(np.full(ns(0.14), r.uniform(700, 1000))))), 400, 2400, 1) * (np.sin(TAU * 26 * tt(0.14)) > 0) * np.sin(np.pi * tt(0.14) / 0.14)
        i = ns(k); y[i:i + len(x)] += x[: len(y) - i]; k += r.uniform(0.35, 1.1)
    return y * a
def herd_gallop(dur, r, a=1.0):
    y = np.zeros(ns(dur)); k = 0.0
    while k < dur - 0.3:
        x = footfall(r, r.uniform(0.6, 1.0), 1.3); i = ns(k); y[i:i + len(x)] += x[: len(y) - i]; k += r.uniform(0.09, 0.2)
    return y * a


def handclap(r, a=1.0):
    y = np.zeros(ns(0.25))
    for k, d in enumerate([0.0, 0.009, 0.019]):
        t = tt(0.16); x = bp(r.standard_normal(len(t)), 900, 3200, 1) * np.exp(-t / (0.008 if k < 2 else 0.05)); i = ns(d); y[i:i + len(x)] += x[: len(y) - i]
    return fades(y * a, 0.0003, 0.02)
def clang(r, a=1.0):
    return fades(modal(0.9, [(410, 1.0, 0.25), (1033, 0.8, 0.16), (1789, 0.6, 0.1), (2914, 0.35, 0.06)], r) * a, 0.0004, 0.08)
def doorslam(r, a=1.0):
    t = tt(0.45); y = np.sin(phase(92 * (1 + 0.9 * np.exp(-t / 0.02)))) * np.exp(-t / 0.09) + bp(r.standard_normal(len(t)), 300, 2600, 1) * np.exp(-t / 0.02) * 0.9
    return fades(y * a, 0.0004, 0.05)
def chaching(r, a=1.0):
    y = np.zeros(ns(1.0)); y[:ns(0.1)] += bp(r.standard_normal(ns(0.1)), 1500, 6000, 1) * 0.5 * np.exp(-tt(0.1) / 0.02)
    x = coin_ding(r, 1.0, 3100); i = ns(0.09); y[i:i + len(x)] += x[: len(y) - i]; x = coin_ding(r, 0.9, 4200); i = ns(0.17); y[i:i + len(x)] += x[: len(y) - i]
    return y * a
def poof(r, a=1.0):
    return fades(lp(G.whoosh(0.55, r, 0.08, 300, 2400), 3200) * a, 0.001, 0.1)
def lock_clunk(r, a=1.0):
    t = tt(0.3); return fades((modal(0.3, [(260, 1.0, 0.08), (740, 0.7, 0.05), (1500, 0.4, 0.03)], r) + bp(r.standard_normal(len(t)), 1000, 5000, 1) * np.exp(-t / 0.01)) * a, 0.0003, 0.03)
def flex(r, dur=0.4, a=1.0, f0=90, f1=260):
    t = tt(dur); y = np.sin(phase(f0 + (f1 - f0) * t / dur)) + 0.4 * np.sin(phase(2 * (f0 + (f1 - f0) * t / dur))); return fades(y * a, 0.01, 0.05)
def timber(r, a=1.0):
    """the fall: a stiff creak, then a falling whistle"""
    return G.creak(0.34, r) * a
def buzz_note(r, f, dur, a=1.0):
    t = tt(dur); ph = phase(np.full(len(t), f)); y = sum(np.sin(ph * h) / h ** 0.7 for h in range(1, 12)); return fades(np.tanh(y * 1.6) * a, 0.005, 0.03)

def shutter(r, a=1.0):
    y = np.zeros(ns(0.4)); t = tt(0.04)
    x = bp(r.standard_normal(len(t)), 1500, 7000, 1) * np.exp(-t / 0.008); y[:len(x)] += x; i = ns(0.09); y[i:i + len(x)] += x * 0.7
    tw = tt(0.26); w = np.sin(phase(820 + 400 * tw / 0.26)) * 0.18 * np.sin(np.pi * tw / 0.26); i = ns(0.12); y[i:i + len(w)] += w
    return y * a
def sizzle(dur, r, a=1.0):
    t = tt(dur); return fades(hp(r.standard_normal(len(t)), 3500) * (0.6 + 0.4 * smooth_noise(len(t), r, 14)) * a, 0.03, 0.08)
def squirt(r, a=1.0):
    d = 0.18; t = tt(d); return fades(bp(r.standard_normal(len(t)), 1800, 6000, 1) * np.exp(-t / 0.05) + np.sin(phase(1200 - 700 * t / d)) * 0.3 * np.exp(-t / 0.08), 0.001, 0.02) * a
def yowl(r, a=1.0, dur=0.55):
    return G.oof(r, "oof") * a
def bam(r, a=1.0):
    t = tt(0.5); y = np.sin(phase(78 * (1 + 0.8 * np.exp(-t / 0.02)))) * np.exp(-t / 0.13) + bp(r.standard_normal(len(t)), 250, 2200, 1) * np.exp(-t / 0.025)
    return fades(y * a, 0.0004, 0.05)
def clink_gate(r, a=1.0):
    return fades(modal(1.4, [(180, 1.0, 0.5), (433, 0.9, 0.3), (921, 0.7, 0.2), (1740, 0.45, 0.12), (3120, 0.3, 0.07)], r) * a, 0.0004, 0.1)
def tick(r, a=1.0):
    t = tt(0.05); return fades(bp(r.standard_normal(len(t)), 2000, 7000, 1) * np.exp(-t / 0.006) * a, 0.0002, 0.005)
def servo(dur, r, a=1.0):
    t = tt(dur); y = np.sin(phase(320 + 60 * np.sin(TAU * 3 * t))) + 0.4 * np.sign(np.sin(phase(np.full(len(t), 640.0)))); return fades(bp(y, 300, 2800, 1) * a, 0.02, 0.03)
def sniff(r, a=1.0):
    d = 0.3; t = tt(d); return fades(bp(r.standard_normal(len(t)), 900, 4200, 1) * np.sin(np.pi * t / d) ** 1.5 * a, 0.02, 0.02)
def ahh(r, a=1.0):
    return fades(slide_whistle(r, 700, 460, 0.6, 1.0) * np.sin(np.pi * tt(0.6) / 0.6) * a, 0.02, 0.05)
def pop_pin(r, a=1.0, f=800): return pop_sfx(r, a, f)
def chalk(dur, r, a=1.0):
    t = tt(dur); return fades(bp(r.standard_normal(len(t)), 2500, 7500, 1) * (0.5 + 0.5 * np.sin(TAU * 16 * t) ** 2) * a, 0.01, 0.02)

# =====================================================================================================
# MUSIC (original): sneaky heist jazz in D minor, 112 bpm: walking upright bass, brush swing, muted horn; a proud major
# "genius" fanfare whenever he thinks it is working; it drops out for every reality check
# =====================================================================================================
BPM = 112.0
Q = 60 / BPM
M = lambda name: {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11, "Bb": 10, "Eb": 3, "Ab": 8, "F#": 6, "C#": 1}[name]
def mid(s): return 12 * (int(s[-1]) + 1) + M(s[:-1])
F_ = I.m2f
WALK = ["D2", "F2", "A2", "C3", "Bb2", "A2", "G2", "E2", "D2", "F2", "A2", "D3", "G2", "A2", "Bb2", "C#3"]
SNEAK = [("D4", 2), ("F4", 1), ("A4", 1), ("Ab4", 2), ("G4", 2), ("F4", 1), ("E4", 1), ("D4", 2), (None, 2), ("A4", 1), ("Bb4", 1), ("A4", 1), ("F4", 1), ("E4", 2), ("D4", 2), (None, 2)]
def build_bed():  # steady, quiet, tonal
    """steady, quiet, tonal: D minor walk + brushes + a soft pad, no drops (the reference bed barely changes level)"""
    out = np.zeros((2, N)); t, k = 0.0, 0
    prog = [["D3", "F3", "A3"], ["Bb2", "D3", "F3"], ["G2", "Bb2", "D3"], ["A2", "C#3", "E3"]]
    while t < DUR:
        x = pan(I.pluck(F_(mid(WALK[k % len(WALK)])), 0.5, rr(), 0.55, 0.42), -0.08)
        if t + x.shape[1] / SR < DUR: place(out, x, t)
        b = pan(I.brush(0.3 if k % 2 else 0.4, rr(), 0.16, swish=k % 2 == 0), 0.2)
        if t + b.shape[1] / SR < DUR: place(out, b, t, 0.5)
        if k % 8 == 0:
            d = min(Q * 8 + 0.4, DUR - t - 0.05)
            if d > 0.5: place(out, I.pad([F_(mid(n)) for n in prog[(k // 8) % 4]], d, 0.26, rr(), att=0.3, rel=0.6, warm=900), t)
        t += Q; k += 1
    return out, []

def build_music():
    out = np.zeros((2, N)); notes = []
    def put(x, t, g=1.0, p=0.0):
        if 0 <= t < DUR: place(out, pan(x, p) if x.ndim == 1 else x, t, g)
    def walk(t0, t1, vel=0.6, tr=0):
        t, k = t0, 0
        while t < t1 - 0.02:
            put(I.pluck(F_(mid(WALK[k % len(WALK)]) + tr), vel, rr(), 0.55, 0.42), t, 1.0, -0.08)
            put(I.brush(0.3 if k % 2 else 0.42, rr(), 0.16, swish=k % 2 == 0), t, 0.5, 0.2)
            put(I.brush(0.24, rr(), 0.1), t + Q * 0.66, 0.42, 0.2)
            t += Q; k += 1
    def sneak(t0, t1, vel=0.5, inst="horn", tr=0):
        t, k = t0, 0; e = Q / 2
        while t < t1 - 0.02:
            nm, d = SNEAK[k % len(SNEAK)]; k += 1
            if nm:
                f = F_(mid(nm) + tr)
                x = I.vibes(f, vel * 0.8, rr(), 1.0) if inst == "vibes" else I.brass(f, d * e * 0.82, vel, rr(), "horn", scoop=-30)
                put(x, t, 0.55, 0.12)
            t += d * e
        notes.append((t0, f"sneak tune ({inst})"))
    def fanfare(t, a=1.0):
        for k, nm in enumerate(["D4", "F#4", "A4", "D5"]): put(I.brass(F_(mid(nm)), 0.5, 0.7, rr(), "horn"), t + k * 0.06, 0.5 * a, (k - 1.5) * 0.2)
        put(I.glock(F_(mid("D6")), 0.5, rr(), 1.0), t + 0.2, 0.6 * a, 0.2)
    def pad(t0, dur, names, vel=0.3, warm=900): place(out, I.pad([F_(mid(n)) for n in names], dur, vel, rr(), att=0.3, rel=0.6, warm=warm), t0)
    def sroll(t0, dur, v0, v1, g=0.5):
        for (tt_, v) in I.snare_roll(t0, t0 + dur, v0, v1, rr()): put(I.snare(v, rr(), 0.2, buzz=True), tt_, g, 0)
    def wahwah(t0, n=4, start="F4"):
        for k in range(n): put(I.brass(F_(mid(start) - k), Q * (1.6 if k == n - 1 else 0.7), 0.6, rr(), "horn", fall=-180 if k == n - 1 else 0), t0 + k * Q * 0.72, 0.6, 0)
    # 1 hook
    walk(0.05, FLASH - 0.05, 0.62); sneak(0.05, FLASH - 0.05, 0.5); place(out, st(I.cymbal(0.3, rr(), 1.0)), FLASH - 0.3, 0.2)
    # 2-4 the secret: quiet bass, vibes on the idea, fanfare on "proof"
    walk(st_(2), T["lemon2"], 0.5)
    for k in range(int((T["so"] - T["lemon2"]) / (Q / 2))): put(I.glock(F_(mid(["A5", "F5", "D5", "F5"][k % 4])), 0.34, rr(), 0.9), T["lemon2"] + k * Q / 2, 0.8, 0.2 * (-1) ** k)
    walk(st_(3), T["proof"], 0.5); sneak(st_(3), T["proof"], 0.42, "vibes"); fanfare(T["proof"] + 0.02, 0.9)
    # 5 rub: the groove, cut dead on "burned"; camera wobble; silence at the snap; a slow rise as the photo develops
    walk(st_(5), T["burned"] - 0.03, 0.5); sneak(st_(5), T["burned"] - 0.03, 0.45)
    pad(T["burned"] + 0.1, T["took"] - T["burned"], ["D3", "Ab3", "B3", "F4"], 0.24, 700)
    sroll(T["came"], T["no"] - T["came"], 0.12, 0.5, 0.32); fanfare(T["nothing"] + 0.1, 0.5)
    # 6-7: deadpan pizz; "I'm invisible" big proud fanfare
    walk(st_(6), T["mcA3"] - 0.05, 0.42); fanfare(T["im"], 1.2); walk(T["im"] + 0.2, en_(7) - 0.05, 0.6, 7)
    # 8-10 heist: full band, brass stabs; it gets faster
    walk(st_(8), en_(10), 0.66); sneak(st_(8), en_(10), 0.6)
    for t in (T["broad"], T["bank"], T["juice2"]): 
        for k, nm in enumerate(["D3", "A3", "F4"]): put(I.brass(F_(mid(nm)), 0.2, 0.75, rr(), "horn"), t, 0.5, (k - 1) * 0.2)
    # 11 cameras: cold ticking, a stab per word
    for k in range(int((en_(11) - st_(11)) / (Q / 2))): put(I.pluck(F_(mid("D3")), 0.34, rr(), 0.2, 0.3), st_(11) + k * Q / 2, 0.7, 0)
    pad(st_(11), en_(11) - st_(11), ["D3", "F3", "Bb3", "E4"], 0.22, 700)
    # 12 news: smooth, oblivious lounge; the clock runs; 13 knock with no music at all
    walk(st_(12), T["less"] - 0.05, 0.46); sneak(st_(12), T["less"] - 0.05, 0.4, "vibes")
    sroll(T["less"], en_(12) - T["less"], 0.1, 0.5, 0.3)
    # 14 the tape: low pedal; a sting on "juice"
    pad(st_(14), T["but"] - st_(14), ["D3", "A3", "D4"], 0.24, 700); wahwah(T["juice3"] + 0.3, 3, "F4")
    # 15 smell + paper: walking again, polite
    walk(st_(15), T["unluckily"] - 0.05, 0.42); sneak(st_(15), T["unluckily"] - 0.05, 0.36, "vibes")
    pad(T["unluckily"], en_(15) - T["unluckily"], ["D3", "F3", "A3", "C4"], 0.22, 800)
    for k in range(int((T["paper"] - T["here"]) / Q)): put(I.pluck(F_(mid(["D3", "A2"][k % 2])), 0.5, rr(), 0.4, 0.4), T["here"] + k * Q, 0.8, 0)
    fanfare(T["paper2"] + 0.05, 0.55)
    # 16 jail: slow sad wah-wah
    wahwah(T["years"] - 0.2, 4, "A3")
    # 17-19 the science turn: curious vibes -> a warm, rising major walk, big finish on "world"
    pad(st_(17), en_(17) - st_(17), ["D3", "F3", "A3", "E4"], 0.24, 800); sneak(st_(17), en_(17) - 0.05, 0.36, "vibes")
    walk(st_(18), T["taught"] - 0.03, 0.52, 5); 
    for k in range(int((T["most"] - T["people"]) / (Q / 2))): put(I.glock(F_(mid("D5") + k), 0.3 + 0.015 * k, rr(), 0.8), T["people"] + k * Q / 2, 0.8, 0.2)
    fanfare(T["confident"] + 0.15, 1.0); fanfare(T["dunning"], 1.0)
    walk(T["taught"], en_(19) - 0.05, 0.62, 7); sneak(T["taught"], en_(19) - 0.05, 0.56, tr=7); fanfare(T["world"], 1.3)
    # 20 the last word: bass alone; proud fanfare on "juice", cut dead by the officer
    walk(st_(20), T["juice4"], 0.46); fanfare(T["juice4"] + 0.1, 1.2); walk(T["juice4"] + 0.4, OFFICER - 0.03, 0.55, 7)
    put(I.pluck(F_(mid("D2")), 0.8, rr(), 0.8, 0.4), OH, 1, 0)
    notes.sort()
    return out, notes

MSEC = [(0, DUR, -19.0)]

def cues():
    C = []
    def c(t, name, x, lu, p=0.0): C.append((t, name, x, lu, p))
    b = lambda k, d=0: (B[k] + d) / FPS
    ding = lambda f=2400: coin_ding(rr(), 1.0, f)
    splash_ = lambda: mud_splat(rr(), 1.0, 0.8)
    bell = lambda: coin_ding(rr(), 1.0, 880)
    gulp = lambda: slurp(0.5, rr(), 1.0)
    # hook: rope and the jar swinging over the deck
    for k in range(5): c(0.12 + k * 0.52, f"rope creak {k}", slide_whistle(rr(), 200 + 20 * k, 150, 0.2, 1.0), -14, 0.2 * (-1) ** k)
    c(0.3, "jar knock", thud(rr(), 1.0, 70, 0.4), 1); c(1.0, "jar knock 2", smack(rr(), 1.0), 1); c(1.75, "rope snap", smack(rr(), 1.0), 1); c(2.5, "hull thud", thud(rr(), 1.0, 60, 0.4), 1); c(0.35, "jar ring", clang(rr(), 1.0), 3); c(1.05, "gull", slide_whistle(rr(), 1500, 2000, 0.18, 1.0), 0, 0.4); c(1.7, "jar ring 2", clang(rr(), 1.0), 1); c(2.35, "wave splash", splash_(), 2)
    c(b("notb", 8), "pop", pop_sfx(rr(), 1.0, 700), -7); c(b("bucket", 8), "pop", pop_sfx(rr(), 1.0, 520), -7)
    c(b("giant", 2), "silver gleam", twinkle(rr()), -7); c(b("giant", 18), "lower whoosh", G.whoosh(1.0, rr(), 0.3, 300, 1100), -14)
    c(b("giant", 52), "jar lands", thud(rr(), 1.0, 60, 0.6), -5); c(b("giant", 53), "jar ring", clang(rr(), 1.0), -7)
    for k in range(9): c(b("filled", k * 5), f"water {k}", drip(rr()), -9, 0.1)
    c(b("filled", 6), "slosh", gulp(), -8)
    for k in range(int((B["melted"] - B["coins"]) / 3)): c(b("coins", k * 3), f"tally {k}", tick(rr(), 1.0), -13, 0.2)
    for k in range(12): c(b("coins", 4 + k * 7), f"coin {k}", ding(2200 + 120 * (k % 5)), -11, 0.3 * (-1) ** k)
    c(b("biggest", 4), "gleam", twinkle(rr()), -6)
    # water everywhere
    c(b("eng", -6), "whoosh", G.whoosh(0.34, rr(), 0.3, 400, 2600), -13); c(b("eng", 10), "wave", G.whoosh(0.7, rr(), 0.2, 200, 800), -10)
    c(b("surr", 4), "pull out", G.whoosh(0.8, rr(), 0.3, 300, 1800), -11); c(b("surr", 40), "gull", slide_whistle(rr(), 1600, 2100, 0.18, 1.0), -13, -0.4)
    c(b("care", 8), "sip", gulp(), -6)
    # palace, ship
    c(b("this", -2), "whoosh", G.whoosh(0.4, rr(), 0.3, 400, 2400), -13); c(b("invited", 2), "paper", chalk(0.3, rr()), -9); c(b("showing", 2), "gleam", twinkle(rr()), -7)
    c(b("stranger", 4), "whoosh", G.whoosh(0.5, rr(), 0.3, 400, 2400), -13); c(b("beef", 8), "buzz", boing(rr(), 150, 1.0, 0.35), -7); c(b("god", -2), "temple bell", bell(), -7); c(b("god", 10), "temple bell", bell(), -9)
    c(b("wait", 2), "slide", slide_whistle(rr(), 1300, 420, 0.4, 1.0), -8)
    # the reveal
    c(b("black", 2), "deep sea", rumble(1.2, rr(), 1.0, 44), -9); c(b("priests", 2), "bell", bell(), -9)
    for k in range(4): c(b("meal", 8 + k * 7), f"bowl {k}", pop_sfx(rr(), 1.0, 500 + 70 * k), -9)
    for k in range(6): c(b("holy", k * 5), f"pour {k}", drip(rr()), -8)
    # London
    c(b("reached", -6), "whoosh", G.whoosh(0.7, rr(), 0.3, 400, 2400), -12)
    for k in range(5): c(b("kings", 6 + k * 6), f"clap {k}", handclap(rr(), 1.0), -13, 0.3 * (-1) ** k)
    c(b("ready", 2), "gleam", twinkle(rr()), -6)
    c(b("then2", 2), "low hit", thud(rr(), 1.0, 50, 0.6), -6)
    for k in range(7): c(b("crown", 10 + k * 5), f"run {k}", footfall(rr(), 1.0, 0.7), -10, 0.2 * (-1) ** k)
    c(b("surgery", 26), "door slam", doorslam(rr(), 1.0), -5)
    c(b("off", 12), "crown drops", clang(rr(), 1.0), -7); c(b("off", 2), "gasp", G.oof(rr(), "oof"), -11)
    c(b("final", 40), "sip", gulp(), -6); c(b("other", -1), "whoosh to the palace", G.whoosh(0.7, rr(), 0.3, 400, 2400), -13); c(b("table", -8), "clink", ding(3100), -9)
    return C

def beds():
    B = []
    a, b = st_(1), st_(2); B.append((a, "bank murmur", fades(st(G.babble(b - a, rr(), 160, 1.0)), 0.2, 0.2), -27))
    a, b = st_(8), st_(11); B.append((a, "street air + birds", fades(st(G.breeze(b - a, rr(), 1.0, 0.2, 1000)) + st(G.bird_chirps(b - a, rr(), 0.25)) * 0.5, 0.3, 0.3), -25))
    return B

def limiter(x, ceil_db, look=0.004, rel=0.08):
    up = signal.resample_poly(x, 4, 1, axis=1)
    pk = np.max(np.abs(up), axis=0).reshape(-1, 4).max(axis=1)[: x.shape[1]]
    g = np.minimum(1.0, dbg(ceil_db) / np.maximum(pk, 1e-9))
    L = ns(look); g = ndimage.minimum_filter1d(g, 2 * L + 1)
    a = np.exp(-1 / (rel * SR)); sm = np.empty_like(g); v = 1.0
    for i in range(len(g)):
        v = g[i] if g[i] < v else a * v + (1 - a) * g[i]; sm[i] = v
    return x * sm[None, :], sm

def main():
    words = json.load(open(os.path.join(VOICE_DIR, "words.json")))
    v, sr = read_wav(os.path.join(VOICE_DIR, "voice_eq.wav"))
    assert sr == SR, sr
    voice = np.zeros((2, N)); vv = st(v[0] if v.shape[0] == 1 else v); voice[:, : min(N, vv.shape[1])] = vv[:, :N]
    # real dynamics: setup lines sit back, punch lines come forward (LRA was 1.2, reference 2.1)
    off = json.load(open(os.path.join(VOICE_DIR, "lines.json")))["line_offsets"] + [N / SR]
    LINE_DB = [0.3, 0.2, -0.2, 0.1, -0.3, -0.2, 0.2, 0.3, -0.3, -0.2, -0.2, 0.3, 0.3]
    ride = np.zeros(N)
    for k, d_ in enumerate(LINE_DB): ride[ns(off[k]): ns(off[k + 1])] = d_
    voice = voice * dbg(ndimage.uniform_filter1d(ride, ns(0.25)))[None, :]
    vI = lufs_i(voice)
    print(f"voice {vI:.2f} LUFS")
    mus, notes = build_bed()
    gain = np.ones(N)
    for a, b, rel in MSEC:
        i0, i1 = ns(a), min(N, ns(b)); seg = mus[:, i0:i1]
        if seg.shape[1] < ns(0.4) or not np.any(seg): continue
        cur = integrated(seg); vs = integrated(voice[:, i0:i1]) if np.any(voice[:, i0:i1]) else vI
        if np.isfinite(cur): gain[i0:i1] = dbg(vs + rel - cur + 3.0)
    duck = np.zeros(N)
    for w in words: duck[ns(max(0, w["start"] - 0.06)): ns(w["end"] + 0.12)] = 1
    duck = ndimage.uniform_filter1d(duck, ns(0.12))
    gain = ndimage.uniform_filter1d(gain, ns(0.3)) * dbg(DUCK_DB * duck)
    mus = mus * gain[None, :] * dbg(-3.0 + MUSIC_TRIM)
    mus = convolve_st(mus, make_ir(1.1, 7, hf=0.8)) * 0.18 + mus
    sfx = np.zeros((2, N)); log = []
    ir = make_ir(0.8, 11, hf=0.7)
    C = []
    for (t, name, x, lu, p) in cues():
        nt = remap(t)
        if nt is not None: C.append((nt, name, x, lu, p))
    print(len(C), "sfx events,", len(JOINS), "joins")
    for (t, name, x, lu, p) in C:
        x = np.asarray(x, float); xs = pan(x, p) if x.ndim == 1 else x
        cur = lufs_m(xs)
        if not np.isfinite(cur): continue
        xs = xs * dbg(vI + lu + SFX_DB - cur)
        xs = xs + convolve_st(xs, ir)[:, : xs.shape[1]] * 0.15
        place(sfx, xs, t); log.append((t, name, lu, lu + SFX_DB, p))
    sfx = sfx * dbg(-2.0 * duck)[None, :]
    PUNCH = {"juice", "secret", "ink", "proof", "burned", "polaroid", "nothing", "invisible", "juice!", "everything", "chin", "eyebrow", "news", "door", "wonderful", "unluckily", "paper", "prison", "sure", "confident", "effect", "world"}
    pd = np.zeros(N)
    for w_ in words:
        if w_["word"].strip(".,:;?!%").lower() in {p.strip(".") for p in PUNCH}: pd[ns(max(0, w_["start"] - 0.05)): ns(w_["end"] + 0.08)] = 1
    pd = ndimage.uniform_filter1d(pd, ns(0.06))
    bedg = dbg(-1.5 * pd)[None, :]
    mus, sfx = mus * bedg, sfx * bedg
    # per-word adaptive duck: keep every word >= 10.5 dB above the music and >= 12 dB above the SFX (RMS over the word)
    rms = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
    for it in range(3):
        em, es = np.zeros(N), np.zeros(N)
        for w_ in words:
            i0, i1 = ns(max(0, w_["start"] - 0.03)), ns(max(w_["end"], w_["start"] + 0.14) + 0.03)
            vr = rms(voice[:, i0:i1])
            em[i0:i1] = np.minimum(em[i0:i1], min(0.0, vr - rms(mus[:, i0:i1]) - 11.5))
            es[i0:i1] = np.minimum(es[i0:i1], min(0.0, vr - rms(sfx[:, i0:i1]) - 13.0))
        em = ndimage.uniform_filter1d(ndimage.minimum_filter1d(em, ns(0.06)), ns(0.05))
        es = ndimage.uniform_filter1d(ndimage.minimum_filter1d(es, ns(0.06)), ns(0.05))
        mus, sfx = mus * dbg(em)[None, :], sfx * dbg(es)[None, :]
    mix0 = voice + mus + sfx
    G0 = TARGET_LUFS - integrated(mix0)
    for it in range(6):
        y, gr = limiter(mix0 * dbg(G0), CEIL_DBTP)
        L = integrated(y)
        if abs(L - TARGET_LUFS) < 0.03: break
        G0 += TARGET_LUFS - L
    tp = true_peak(y)
    write_wav(os.path.join(HERE, "mix.wav"), y)
    for nm, s in [("voice", voice), ("music", mus), ("sfx", sfx)]: write_wav(os.path.join(HERE, f"stem_{nm}.wav"), s * dbg(G0))
    gv, gm, gs = voice * dbg(G0), mus * dbg(G0), sfx * dbg(G0)
    margins = []
    for w_ in words:
        i0, i1 = ns(w_["start"]), ns(max(w_["end"], w_["start"] + 0.12))
        bi = 20 * np.log10(np.sqrt(np.mean((gm + gs)[:, i0:i1] ** 2)) + 1e-9)
        vr = 20 * np.log10(np.sqrt(np.mean(gv[:, i0:i1] ** 2)) + 1e-9)
        margins.append((vr - bi, w_["word"], w_["start"]))
    mg = np.array([m[0] for m in margins])
    with open(os.path.join(HERE, "cues.md"), "w") as f:
        w = lambda s="": f.write(s + "\n")
        w("# But I Wore the Juice - soundtrack cue sheet\n")
        w("All sound is original, synthesized by `lemon_audio.py` (+ the channel's instrument/sfx libraries). Voice = `voice_vs/voice.wav` (VoiceStudio, Shorts Narrator (EN)), gain only.\n")
        w(f"- mix.wav: 48 kHz stereo 24-bit, {N} samples = {N / SR:.3f} s (= {TOTAL} frames @ 30 fps)")
        w(f"- Integrated **{integrated(y):.1f} LUFS**, true peak **{tp:.2f} dBTP**, LRA {lra(y):.1f} LU, max momentary {momentary_max(y):.1f} LUFS")
        w(f"- Stems: voice {integrated(gv):.1f}, music {integrated(gm):.1f}, sfx {integrated(gs):.1f} LUFS; limiter max GR {-20 * np.log10(gr.min()):.2f} dB")
        w(f"- Voice vs bed per word (RMS dB): median {np.median(mg):.1f}, 10th pct {np.percentile(mg, 10):.1f}, min {mg.min():.1f} ('{margins[int(np.argmin(mg))][1]}' @ {margins[int(np.argmin(mg))][2]:.2f}s)\n")
        w("## Music map\n")
        for t, s in notes: w(f"- {t:6.2f} s  {s}")
        w("\n## SFX events + beds\n\n| time s | frame | cue | naive | applied | pan |\n|---|---|---|---|---|---|")
        for t, name, lu, ap, p in sorted(log): w(f"| {t:.2f} | {round(t * FPS)} | {name} | {lu:+.0f} | {ap:+.0f} | {p:+.1f} |")
    print(f"mix {integrated(y):.2f} LUFS, TP {tp:.2f} dBTP, music {integrated(gm):.1f}, sfx {integrated(gs):.1f}, voice {integrated(gv):.1f}")
    for m_ in sorted(margins, key=lambda q: q[0])[:6]: print(f"  low: {m_[0]:.1f} dB '{m_[1]}' @ {m_[2]:.2f}s")
    print(f"word margin median {np.median(mg):.1f} dB, p10 {np.percentile(mg, 10):.1f}, min {mg.min():.1f} at '{margins[int(np.argmin(mg))][1]}' {margins[int(np.argmin(mg))][2]:.2f}s")

if __name__ == "__main__":
    main()
