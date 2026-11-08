# Soundtrack of "The Roller Coaster You Paid to Watch": original score + synthesized SFX + mix, numpy/scipy only.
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
DUCK_DB, SFX_DB, MUSIC_TRIM = -1.5, -9.0, 4.0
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
# extra generators for this story
# =====================================================================================================
LIB = "/Volumes/Learning/KevitChannel2DAnimation/cartoon/projects"
def libwav(path, speed=1.0):
    """a sound from our own library (mono, at SR); speed > 1 plays it faster and higher"""
    x, sr = read_wav(path); x = x.mean(axis=0) if x.ndim == 2 else x
    up, down = SR, int(round(sr * speed))
    g = np.gcd(up, down); return signal.resample_poly(x, up // g, down // g)
def hi_whistle(r, a=1.0, dur=0.5):
    """the 'silent' whistle: a thin, very high tone with air, so viewers sense a sound most people can't hear"""
    t = tt(dur); y = np.sin(phase(np.full(len(t), 9200) * (1 + 0.004 * np.sin(TAU * 6 * t)))) * 0.6 + hp(r.standard_normal(len(t)), 6000) * 0.25
    return fades(y * a, 0.02, 0.12)
def growl(r, a=1.0, dur=0.7):
    t = tt(dur); f = 85 * (1 + 0.25 * np.sin(np.pi * t / dur)); y = np.tanh(2.5 * np.sin(phase(f))) * (0.6 + 0.4 * np.abs(np.sin(TAU * 23 * t)))
    y = lp(y + 0.4 * lp(r.standard_normal(len(t)), 600), 900) * np.sin(np.pi * t / dur) ** 0.6; return fades(y * a, 0.02, 0.1)
def neigh(r, a=1.0, dur=0.9):
    t = tt(dur); u = t / dur; f = 520 * (1.25 - 0.55 * u) * (1 + 0.06 * np.sin(TAU * 11 * t))
    ph = phase(f); y = sum(np.sin(ph * h) / h for h in range(1, 7)); y = bp(y, 400, 3500, 1) + 0.2 * bp(r.standard_normal(len(t)), 1000, 4000, 1)
    return fades(y * np.sin(np.pi * np.minimum(1, u * 1.05)) ** 0.5 * a, 0.02, 0.1)
def yip(r, a=1.0, f0=900):
    t = tt(0.14); y = np.sin(phase(f0 * (1.2 - 0.4 * t / 0.14))) + 0.3 * bp(r.standard_normal(len(t)), 800, 3000, 1)
    return fades(y * np.sin(np.pi * t / 0.14) * a, 0.003, 0.02)
def snore(r, a=1.0, dur=1.6):
    t = tt(dur); env = np.sin(np.pi * t / dur) ** 2; y = lp(r.standard_normal(len(t)), 500) * (0.5 + 0.5 * np.sin(TAU * 32 * t)) + 0.4 * np.sin(phase(np.full(len(t), 70)))
    return fades(y * env * a, 0.05, 0.1)
def bell(r, a=1.0, f=330):
    return fades(modal(3.0, [(f, 1.0, 2.2), (f * 2.0, 0.6, 1.6), (f * 2.4, 0.5, 1.2), (f * 3.0, 0.3, 0.9), (f * 4.2, 0.2, 0.6)], r) * a, 0.002, 0.5)
def chime(r, a=1.0, f=523):
    return fades(modal(1.6, [(f, 1.0, 0.8), (f * 2.01, 0.5, 0.5), (f * 2.92, 0.3, 0.3), (f * 4.1, 0.15, 0.2)], r) * a, 0.002, 0.2)
def ratchet(dur, r, a=1.0, rate=14):
    y = np.zeros(ns(dur)); k = 0.0
    while k < dur - 0.06:
        x = tick(r, 1.0); i = ns(k); y[i:i + len(x)] += x[: len(y) - i]; k += 1 / rate
    return y * a
def flap(r, a=1.0):
    y = np.zeros(ns(0.4))
    for k in range(2): x = bp(r.standard_normal(ns(0.06)), 300, 2500, 1) * np.exp(-tt(0.06) / 0.02); i = ns(k * 0.09); y[i:i + len(x)] += x
    return y * a
def beep(r, a=1.0, f=1000): return buzz_note(r, f, 0.16, a)


# =====================================================================================================
# BGM (original): "Boardwalk Calliope" - a bouncy D-minor carnival oom-pah at 116 bpm (tuba + plucks + glock/fife tune),
# a music box for the 1895 flashback, brassy for the 1901 gallery, a slow sad box at night, curious vibes for the force
# view, the calliope again (brighter) for today; ends on the last word.
# =====================================================================================================
BQ = 60 / 116.0
M = lambda name: {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11, "Bb": 10, "Eb": 3, "Ab": 8, "F#": 6, "C#": 1, "D#": 3}[name]
def mid(s): return 12 * (int(s[-1]) + 1) + M(s[:-1])
F_ = I.m2f
MEL = [("D5", 0.5), ("F5", 0.5), ("A5", 0.5), ("F5", 0.5), ("G5", 1), ("E5", 1), ("F5", 0.5), ("E5", 0.5), ("D5", 0.5), ("C#5", 0.5), ("D5", 1), (None, 1),
       ("A4", 0.5), ("D5", 0.5), ("F5", 0.5), ("D5", 0.5), ("E5", 1), ("C#5", 1), ("D5", 0.5), ("E5", 0.5), ("F5", 0.5), ("E5", 0.5), ("D5", 1.5), (None, 0.5)]
CH = [["D2", "A3", "D4", "F4"], ["D2", "A3", "D4", "F4"], ["G2", "Bb3", "D4", "G4"], ["A2", "C#4", "E4", "G4"], ["D2", "A3", "D4", "F4"], ["Bb1", "Bb3", "D4", "F4"], ["G2", "Bb3", "D4", "G4"], ["A2", "C#4", "E4", "A4"]]
MELm = [("A4", 1), ("D5", 1), ("F5", 1.5), ("E5", 0.5), ("D5", 2), (None, 1), ("C5", 1), ("Bb4", 1), ("A4", 1.5), ("G4", 0.5), ("A4", 2), (None, 1)]
CHm = [["D2", "A3", "D4", "F4"], ["D2", "A3", "D4", "F4"], ["Bb1", "Bb3", "D4", "F4"], ["A1", "A3", "C#4", "E4"]]
def build_bgm():
    out = np.zeros((2, N)); notes = []
    t = lambda k, d=0: (B[k] + d) / FPS
    def put(x, at, g=1.0, p=0.0):
        if 0 <= at < DUR - 0.05: place(out, pan(x, p) if x.ndim == 1 else x, at, g)
    def band(t0, t1, inst="pluck", vel=0.6, mel=True, minor=False, half=False):
        chs, mels = (CHm, MELm) if minor else (CH, MEL)
        q = BQ * (2 if half else 1); k, at = 0, t0
        while at < t1 - 0.05:
            ch = chs[(k // 4) % len(chs)]; beat = k % 4
            if beat in (0, 2): put(I.brass(F_(mid(ch[0]) + 12 + (7 if beat == 2 else 0)), q * 0.45, 0.7 * vel, rr(), "tuba"), at, 1.0, -0.1)
            else:
                for j, nm in enumerate(ch[1:]): put(I.pluck(F_(mid(nm)), 0.4 * vel, rr(), 0.14, 0.3), at, 0.55, (j - 1) * 0.25)
                put(I.brush(0.3, rr(), 0.1), at, 0.5, 0.2)
            k += 1; at += q
        if mel:
            at, i = t0, 0
            while at < t1 - 0.1:
                nm, d = mels[i % len(mels)]; i += 1
                if nm:
                    f = F_(mid(nm))
                    x = I.glock(f, 0.42 * vel, rr(), 0.9) if inst == "glock" else I.brass(f, d * q * 0.8, 0.5 * vel, rr(), "horn") if inst == "horn" else I.vibes(f, 0.5 * vel, rr(), 1.2) if inst == "vibes" else I.musicbox(f, 0.5 * vel, rr(), 1.4) if inst == "box" else I.fife(f, d * q * 0.85, 0.5 * vel, rr()) if inst == "fife" else I.pluck(f * 2, 0.55 * vel, rr(), 0.3, 0.2)
                    put(x, at, 0.7, 0.15)
                at += d * q
        notes.append((t0, f"tune ({inst}{', minor' if minor else ''}) to {t1:.1f}s"))
    band(0.0, t("goback", -6), "glock", 0.85)                          # the 1901 gallery: calliope
    band(t("goback", 4), t("squeezed", -4), "box", 0.75, minor=True)   # 1895 flashback
    band(t("squeezed", 6), t("even", -2), "horn", 0.8)                 # back in 1901, the one-car problem
    band(t("even", 0), t("see", -6), "box", 0.7, minor=True, half=True)  # it lost money, closed for good
    band(t("see", 8), t("y1976", -4), "vibes", 0.75, minor=True)       # the force view
    band(t("y1976", 2), t("honest", 8), "fife", 0.8)                   # 1976 and today
    for k, nm in enumerate(["A5", "D6"]): put(I.glock(F_(mid(nm)), 0.4, rr(), 0.35), (B["honest"] + 6) / FPS + k * 0.08, 0.8, 0)
    return out, notes

MSEC = [(0, DUR, -12.0)]

def libloop(path, dur, speed=1.0):
    x = libwav(path, speed); n = ns(dur); reps = int(np.ceil(n / len(x))) + 1
    y = np.concatenate([fades(x, 0.15, 0.15)] * reps)[:n]; return y

def cues():
    C = []
    def c(t, name, x, lu, p=0.0): C.append((t, name, x, lu, p))
    b = lambda k, d=0: (B[k] + d) / FPS
    whoosh = lambda d=0.6: G.whoosh(d, rr(), 0.3, 400, 2400)
    coin = libwav(f"{LIB}/kevit_pixelpur/audio/sfx/coin.wav"); coins = libwav(f"{LIB}/kevit_pixelpur/audio/sfx/coins.wav")
    gasp = libwav(f"{LIB}/kevit_football_e01/audio/sfx/crowd_gasp.wav"); cheer_s = libwav(f"{LIB}/kevit_football_e01/audio/sfx/crowd_cheer_small.wav")
    cheer = libwav(f"{LIB}/kevit_football_e01/audio/sfx/crowd_cheer.wav"); kids = libwav(f"{LIB}/more_than_a_smile/audio/sfx/kids_cheer.wav")
    clack = lambda dur, rate=16: lp(ratchet(dur, rr(), 1.0, rate), 2600)
    steps = lambda t0, n, gap=0.3, lu=-13: [c(t0 + k * gap, f"step {k}", G.stroll_step(rr(), 0.4), lu, 0.2 * (-1) ** k) for k in range(n)]
    # hook: coin in the hand, the car roars over the crown, the crowd gasps (3 events in 3 s)
    c(0.02, "coin into hand", coin, -5); c(0.35, "car over the crown (clack)", clack(1.2, 18), -8, 0.3); c(0.9, "crowd gasp", gasp, -6); c(1.9, "small cheer", cheer_s[: ns(1.6)], -9)
    c(b("coney", -16), "crane whoosh", G.whoosh(1.0, rr(), 0.35, 300, 2800), -10)
    c(b("ten", 2), "ka-ching (ten cents)", chaching(rr()), -7); c(b("gallery", 0), "crowd laugh", cheer_s[: ns(1.2)], -10)
    c(b("look", -10), "pan whoosh", whoosh(0.7), -10)
    # back six years: rewind + long travel down the beach
    c(b("goback", -2), "rewind", slide_whistle(rr(), 1600, 500, 0.7, 1.0), -7); c(b("goback", 8), "travel whoosh", G.whoosh(1.6, rr(), 0.4, 250, 3000), -8)
    c(b("circle", 4), "circle ding", chime(rr(), 1.0, 784), -9)
    c(b("riders", -6), "wheels clack", clack(2.2, 20), -8, 0.2); c(b("riders", 4), "riders whee", kids[: ns(1.4)], -8); c(b("two", 6), "bottom slam oof", thud(rr(), 1.0, 60, 0.5), -6); c(b("two", 10), "oof", G.oof(rr(), "oof"), -7)
    c(b("stagger", 0), "dizzy slide", slide_whistle(rr(), 900, 380, 0.9, 1.0), -9); steps(b("stagger", 6), 4, 0.34, -14)
    c(b("necks", 0), "neck crick", pop_sfx(rr(), 1.0, 1400), -7); c(b("necks", 3), "ow", G.oof(rr(), "oof"), -9)
    c(b("wait", -3), "record scratch", slide_whistle(rr(), 1400, 500, 0.3, 1.0), -6); c(b("smooth", 4), "question boing", boing(rr(), 260, 1.0, 0.35), -9)
    c(b("plenty", 0), "sad blip", slide_whistle(rr(), 520, 320, 0.4, 1.0), -10); steps(b("never", -4), 6, 0.3, -13)
    c(b("squeezed", -2), "squeeze", flex(rr(), 0.5, 1.0, 260, 90), -7); c(b("squeezed", 10), "travel whoosh back", G.whoosh(1.4, rr(), 0.4, 250, 3200), -8)
    c(b("oval", 2), "oval ding", chime(rr(), 1.0, 1047), -8)
    c(b("insp", -2), "inspector whistle", buzz_note(rr(), 2400, 0.35, 1.0), -9); c(b("onecar", 2), "ONE stamp", bam(rr()), -7); c(b("onecar", 20), "lone car clack", clack(1.6, 14), -10, -0.2)
    c(b("tiny", 0), "crowd grumble", libwav(f"{LIB}/kevit_football_e01/audio/sfx/crowd_murmur.wav")[: ns(2.2)], -9)
    c(b("sold", 4), "ka-ching", chaching(rr()), -6); c(b("sold", 24), "coins", coins, -9); c(b("view", 2), "gallery cheer", cheer[: ns(2.0)], -8)
    c(b("even", 0), "sad trombone slide", slide_whistle(rr(), 420, 200, 0.9, 1.0), -8); c(b("lost", 6), "coins spill", coins, -9)
    c(b("closed", 2), "plank drop whoosh", whoosh(0.4), -9); c(b("closed", 8), "nail bam 1", bam(rr()), -6); c(b("closed", 16), "nail bam 2", bam(rr()), -7)
    c(b("see", -6), "x-ray whoosh", G.whoosh(1.0, rr(), 0.35, 800, 5000), -7); c(b("see", 6), "x-ray hum", buzz_note(rr(), 60, 1.2, 0.5), -15)
    c(b("crest", 0), "speed rise", slide_whistle(rr(), 300, 1100, 0.8, 1.0), -10); c(b("seats", 0), "seat thump", thud(rr(), 0.6, 90, 0.3), -10)
    c(b("carry", 2), "plunge whoosh", G.whoosh(1.2, rr(), 0.35, 300, 3500), -7)
    for k in range(6): c((B["bottom"] - 4 + k * (B["six"] + 4 - B["bottom"] + 4) / 5) / FPS, f"counter tick {k + 1}", coin_ding(rr(), 1.0, 1200 + 260 * k), -8)
    c(b("crush", 0), "crush slam", thud(rr(), 1.0, 48, 0.8), -5); c(b("crush", 4), "squash", flex(rr(), 0.35, 1.0, 200, 70), -8); c(b("six", 2), "six clang", clang(rr()), -7)
    c(b("fix", 0), "fix chime", chime(rr(), 1.0, 1047), -8); c(b("teardrop", -2), "morph", slide_whistle(rr(), 400, 1200, 1.4, 1.0), -10)
    c(b("tight", 2), "tight ding", coin_ding(rr(), 1.0, 2400), -9); c(b("wide", 2), "wide ding", coin_ding(rr(), 1.0, 1300), -9); c(b("fast", 0), "smooth whoosh", G.whoosh(1.0, rr(), 0.3, 300, 2600), -9)
    c(b("y1976", -4), "flash whoosh", G.whoosh(0.6, rr(), 0.35, 300, 4000), -6); c(b("y1976", 2), "flash chime", chime(rr(), 1.0, 880), -10)
    for k in range(3): c(b("y1976", 20 + k * 84), f"modern roar {k}", G.whoosh(1.4, rr(), 0.45, 200, 2600), -9, 0.3); c(b("built", 6), "modern riders cheer", kids[: ns(1.6)], -9)
    c(b("fortune", 4), "ka-ching", chaching(rr()), -7)
    for k in range(5): c(b("hour", -4 + k * 7), f"clock tick {k}", tick(rr(), 1.0), -9)
    c(b("watching", 4), "coaster roar", G.whoosh(1.2, rr(), 0.45, 200, 2600), -9, -0.3); c(b("watching", 18), "distant whee", kids[: ns(1.2)], -12)
    c(b("coney2", -2), "smirk pop", pop_sfx(rr(), 1.0, 900), -10)
    return C

def beds():
    Bd = []
    def bed(a, b, name, x, lu): Bd.append((a, name, fades(x, 0.3, 0.3), lu))
    t = lambda k, d=0: (B[k] + d) / FPS
    sea = lambda d: st(lp(colored(ns(d), rr(), 0.6), 1400) * (0.6 + 0.4 * np.sin(TAU * 0.11 * tt(d))))
    murmur = lambda d: st(libloop(f"{LIB}/kevit_football_e01/audio/sfx/crowd_murmur.wav", d))
    bed(0, t("see", -4), "sea", sea(t("see", -4)), -28)
    bed(0, t("goback", 6), "boardwalk crowd", murmur(t("goback", 6)), -24)
    bed(t("squeezed", 8), t("closed", 0), "boardwalk crowd 2", murmur(t("closed", 0) - t("squeezed", 8)), -25)
    bed(t("closed", 0), t("see", -2), "night crickets", st(G.crickets(t("see", -2) - t("closed", 0), rr())), -30)
    bed(t("see", 4), t("y1976", -2), "x-ray room tone", st(lp(colored(ns(t("y1976", -2) - t("see", 4)), rr(), 1.2), 1200)), -32)
    bed(t("y1976", 0), DUR, "park crowd today", murmur(DUR - t("y1976", 0)), -25)
    return Bd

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
    LINE_DB = [1.0, -0.6, -0.4, 0.4, 0.8, -0.3, 0.3, 0.5, -0.5, -0.4, 0.8, 0.4, -0.3, 0.9]
    ride = np.zeros(N)
    for k, d_ in enumerate(LINE_DB): ride[ns(off[k]): ns(off[k + 1])] = d_
    voice = voice * dbg(ndimage.uniform_filter1d(ride, ns(0.25)))[None, :]
    vI = lufs_i(voice)
    print(f"voice {vI:.2f} LUFS")
    mus, notes = build_bgm()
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
    print(len(C), "sfx events")
    for (t, name, x, lu, p) in C:
        x = np.asarray(x, float); xs = pan(x, p) if x.ndim == 1 else x
        cur = lufs_m(xs)
        if not np.isfinite(cur): continue
        xs = xs * dbg(vI + lu + SFX_DB - cur)
        xs = xs + convolve_st(xs, ir)[:, : xs.shape[1]] * 0.15
        place(sfx, xs, t); log.append((t, name, lu, lu + SFX_DB, p))
    for (t, name, x, lu) in beds():
        cur = lufs_i(x)
        if np.isfinite(cur): place(sfx, x * dbg(vI + lu - cur), t); log.append((t, name, lu, lu, 0.0))
    sfx = sfx * dbg(-2.0 * duck)[None, :]
    PUNCH = {"watch", "circle", "view", "six", "teardrop", "honest"}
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
            em[i0:i1] = np.minimum(em[i0:i1], min(0.0, vr - rms(mus[:, i0:i1]) - 10.5))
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
        w("# The Roller Coaster You Paid to Watch - soundtrack cue sheet\n")
        w("Music and most SFX are original, synthesized by `whistle_audio.py`; coin, coins, crowd gasp/cheer/murmur and kids cheer come from our own audio library. Voice = `voice_vs/voice.wav` (VoiceStudio, Shorts Narrator Bright Locked (EN) ca2b8a4d, speed 0.875, +2.5 dB at 2.6 kHz), gain only.\n")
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
