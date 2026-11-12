# Soundtrack of the langur men short "Why India Pays Men to Scream Like Monkeys": original score + synthesized SFX + our library sounds + mix, numpy/scipy only.
# Picture constants mirror src/videos/langur/dstory.ts (TOTAL 1944 f @ 30 fps; beats = word starts in voice_vs/words.json).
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


def remap(t): return t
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
# BGM (original): "The Suspect" - a sneaking E minor tune at 116 bpm (plucked for the cage, fife for the dock, tuba for the case,
# vibes for the air-conditioned room, music box for the dim months), and a bright G major race tune for Taiwan and the sea.
# =====================================================================================================
BQ = 60 / 116.0
M = lambda name: {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11, "Bb": 10, "Eb": 3, "Ab": 8, "F#": 6, "C#": 1, "D#": 3}[name]
def mid(s): return 12 * (int(s[-1]) + 1) + M(s[:-1])
F_ = I.m2f
SPY = [("E4", 0.5), ("G4", 0.5), ("F#4", 0.5), ("E4", 0.5), ("B3", 1), ("D#4", 0.5), ("E4", 0.5), ("E4", 0.5), ("G4", 0.5), ("F#4", 0.5), ("E4", 0.5), ("A4", 1), ("G4", 0.5), ("F#4", 0.5),
       ("B4", 0.5), ("A4", 0.5), ("G4", 0.5), ("F#4", 0.5), ("E4", 1), ("D#4", 0.5), ("B3", 0.5), ("C4", 0.5), ("D#4", 0.5), ("F#4", 0.5), ("B3", 0.5), ("E4", 2)]
RACE = [("D5", 0.5), ("B4", 0.5), ("G4", 0.5), ("B4", 0.5), ("D5", 1), ("E5", 1), ("D5", 0.5), ("B4", 0.5), ("A4", 0.5), ("B4", 0.5), ("G4", 2),
        ("E5", 0.5), ("D5", 0.5), ("B4", 0.5), ("D5", 0.5), ("E5", 1), ("G5", 1), ("F#5", 0.5), ("E5", 0.5), ("D5", 0.5), ("A4", 0.5), ("G4", 2)]
SAD = [("B4", 2), ("G4", 2), ("F#4", 1.5), ("E4", 0.5), ("B3", 3), (None, 1)]
_Em, _Am, _B, _C, _G, _D = ["E2", "B2", "E3", "G3"], ["A1", "E2", "A2", "C3"], ["B1", "F#2", "B2", "D#3"], ["C2", "G2", "C3", "E3"], ["G2", "D3", "G3", "B3"], ["D2", "A2", "D3", "F#3"]
CH_SPY, CH_RACE, CH_SAD = [_Em, _Am, _Em, _B], [_G, _Em, _C, _D], [_Em, _C, _Am, _B]
MONK = [("G4", 0.5), ("B4", 0.5), ("D5", 0.5), ("B4", 0.5), ("E5", 1), ("D5", 1), ("C5", 0.5), ("E5", 0.5), ("D5", 0.5), ("B4", 0.5), ("A4", 1), ("D5", 1),
        ("G4", 0.5), ("B4", 0.5), ("D5", 0.5), ("G5", 0.5), ("F#5", 1), ("E5", 1), ("D5", 0.5), ("C5", 0.5), ("B4", 0.5), ("A4", 0.5), ("G4", 2)]
THIEF = [("E4", 0.5), ("E4", 0.5), ("G4", 0.5), ("E4", 0.5), ("B4", 1), ("A4", 0.5), ("G4", 0.5), ("F#4", 0.5), ("F#4", 0.5), ("A4", 0.5), ("F#4", 0.5), ("B3", 1), ("D#4", 1),
         ("E4", 0.5), ("G4", 0.5), ("B4", 0.5), ("G4", 0.5), ("C5", 1), ("B4", 0.5), ("A4", 0.5), ("G4", 0.5), ("F#4", 0.5), ("E4", 0.5), ("D#4", 0.5), ("E4", 2)]
def build_bgm():
    out = np.zeros((2, N)); notes = []
    t = lambda k, d=0: (B[k] + d) / FPS
    def put(x, at, g=1.0, p=0.0):
        if 0 <= at < DUR - 0.05: place(out, pan(x, p) if x.ndim == 1 else x, at, g)
    def band(t0, t1, inst="horn", vel=0.7, mels=SPY, chs=CH_SPY, mel=True, sparse=False, drum=True, drone=True):
        q = BQ * (2 if sparse else 1); k, at = 0, t0
        while at < t1 - 0.05:
            ch = chs[(k // 4) % len(chs)]; beat = k % 4
            if beat == 0 and drone: put(I.pad([F_(mid(ch[0]) + 12), F_(mid(ch[1]) + 12)], q * 4.1, 0.38 * vel, rr(), 0.3, 0.5, 700), at, 0.9, 0)
            if drum and beat in (0, 2): put(I.timpani(F_(mid(ch[0]) + 12), 0.55 * vel, rr(), 0.9), at, 1.0, -0.1)
            if drum and beat in (1, 3): put(I.brush(0.35 * vel, rr(), 0.18), at, 0.6, 0.25)
            if beat in (1, 3):
                for j, nm in enumerate(ch[1:]): put(I.pluck(F_(mid(nm) + 12), 0.4 * vel, rr(), 0.5, 0.45), at + j * 0.03, 0.5, (j - 1) * 0.3)
            k += 1; at += q
        if mel:
            at, i = t0, 0
            while at < t1 - 0.1:
                nm, d = mels[i % len(mels)]; i += 1
                if nm:
                    f = F_(mid(nm))
                    x = I.brass(f, d * q * 0.85, 0.5 * vel, rr(), "horn") if inst == "horn" else I.fife(f, d * q * 0.85, 0.48 * vel, rr()) if inst == "fife" else I.musicbox(f * 2, 0.5 * vel, rr(), 1.4) if inst == "box" else I.vibes(f, 0.5 * vel, rr(), 1.3) if inst == "vibes" else I.brass(f / 2, d * q * 0.8, 0.55 * vel, rr(), "tuba") if inst == "tuba" else I.pluck(f, 0.55 * vel, rr(), 0.4, 0.7)
                    put(x, at, 0.75, 0.15)
                at += d * q
        notes.append((t0, f"{inst}{' sparse' if sparse else ''} to {t1:.1f}s"))
    band(0.0, t("this", -3), "pluck", 0.9, MONK, CH_RACE)                                       # the hook: the cheeky march
    band(t("this", 0), t("they1", -3), "horn", 0.85, MONK, CH_RACE)                             # New Delhi, grand
    band(t("they1", 0), t("nobody", -3), "pluck", 0.85, THIEF, CH_SPY)                          # the thieves
    band(t("nobody", 0), t("so1", -3), "vibes", 0.6, MONK, CH_RACE, drum=False)                 # sacred, fed
    band(t("so1", 0), t("about", -3), "tuba", 0.85, MONK, CH_RACE)                              # the langur
    band(t("about", 0), t("then", -3), "horn", 0.9, MONK, CH_RACE)                              # the patrol
    band(t("then", 0), t("see", -3), "box", 0.5, SAD, CH_SAD, sparse=True, drum=False)          # fired
    band(t("see", 0), t("so2", -3), "", 0.5, chs=CH_SAD, mel=False, sparse=True)                # the law
    band(t("so2", 0), t("worked", -3), "fife", 0.85, MONK, CH_RACE)                             # forty men
    band(t("worked", 0), t("for", -3), "vibes", 0.6, THIEF, CH_SPY, drum=False)                 # temporarily
    band(t("for", 0), t("officials", -3), "horn", 0.8, MONK, CH_RACE)                              # the summit
    band(t("officials", 0), t("so3", -3), "pluck", 0.8, THIEF, CH_SPY)                             # the monkeys caught on
    band(t("so3", 0), t("fourteen", -3), "fife", 0.8, MONK, CH_RACE)                            # a new plan
    band(t("fourteen", 0), t("delhi2", -3), "box", 0.5, SAD, CH_SAD, sparse=True, drum=False)   # fourteen years
    band(t("delhi2", 0), DUR, "horn", 0.95, MONK, CH_RACE)                                      # payoff
    put(I.timpani(F_(mid("E3")), 0.6, rr(), 0.6), t("wait", -3), 0.8, 0)
    for k, nm in enumerate(["G6", "B6", "D7"]): put(I.glock(F_(mid(nm)), 0.5, rr(), 0.7), (B["end"] + 44) / FPS + k * 0.07, 0.9, 0)
    return out, notes

MSEC = [(0, DUR, -12.0)]
def libloop(path, dur, speed=1.0):
    x = libwav(path, speed); n = ns(dur); reps = int(np.ceil(n / len(x))) + 1
    return np.concatenate([fades(x, 0.15, 0.15)] * reps)[:n]
def thunk(r, a=1.0):
    """a wooden pole driven into ice/earth: low knock + crunch"""
    t = tt(0.5); y = np.sin(phase(88 * (1 + 0.7 * np.exp(-t / 0.02)))) * np.exp(-t / 0.12) + bp(r.standard_normal(len(t)), 900, 5000, 1) * np.exp(-t / 0.04) * 0.6
    return fades(y * a, 0.0005, 0.05)
def crunch(r, a=1.0, dur=0.25):
    t = tt(dur); return fades(bp(r.standard_normal(len(t)), 1500, 7000, 1) * (np.abs(np.sin(TAU * 31 * t)) ** 3) * np.exp(-t / 0.1) * a, 0.002, 0.03)
def bleat(r, a=1.0, f0=420, dur=0.7):
    """a sheep 'baa': nasal tone with a fast goat-like tremolo"""
    t = tt(dur); u = t / dur; f = f0 * (1.05 - 0.15 * u) * (1 + 0.035 * np.sin(TAU * 21 * t))
    ph = phase(f); y = sum(np.sin(ph * h) / h ** 0.8 for h in range(1, 10)); y = bp(y, 500, 3200, 1) * (0.7 + 0.3 * np.sin(TAU * 21 * t))
    return fades(y * np.sin(np.pi * np.minimum(1, u * 1.05)) ** 0.5 * a, 0.02, 0.08)
def moo(r, a=1.0, dur=1.0):
    t = tt(dur); u = t / dur; f = 150 * (0.9 + 0.25 * np.sin(np.pi * u)); ph = phase(f); y = sum(np.sin(ph * h) / h for h in range(1, 8))
    return fades(lp(y, 1400) * np.sin(np.pi * u) ** 0.6 * a, 0.05, 0.1)
def gull(r, a=1.0):
    y = np.zeros(ns(1.2)); k = 0.0
    for _ in range(3):
        d = 0.22; t = tt(d); x = np.sin(phase(1700 * (1.2 - 0.5 * t / d))) * np.sin(np.pi * t / d) + 0.3 * bp(r.standard_normal(len(t)), 1500, 4000, 1) * np.sin(np.pi * t / d)
        i = ns(k); y[i:i + len(x)] += x[: len(y) - i]; k += 0.28
    return y * a
def caw(r, a=1.0):
    d = 0.35; t = tt(d); f = 620 * (1 - 0.2 * t / d); y = np.tanh(3 * np.sin(phase(f))) + 0.5 * bp(r.standard_normal(len(t)), 600, 2800, 1)
    return fades(bp(y, 400, 3000, 1) * np.sin(np.pi * t / d) ** 0.4 * a, 0.01, 0.05)
def pop_up(r, a=1.0, f=500):
    t = tt(0.18); return fades(np.sin(phase(f * (1 + 1.8 * t / 0.18))) * np.exp(-t / 0.06) * a, 0.0005, 0.02)
def ding(r, a=1.0, f=1320):
    return fades(modal(0.8, [(f, 1.0, 0.4), (f * 2.76, 0.4, 0.2), (f * 5.4, 0.15, 0.1)], r) * a, 0.0004, 0.08)
def splash(r, a=1.0):
    d = 0.6; t = tt(d); return fades(bp(r.standard_normal(len(t)), 400, 5000, 1) * np.exp(-t / 0.15) * a, 0.002, 0.08)
def reel(dur, r, a=1.0):
    y = np.zeros(ns(dur)); k = 0.0
    while k < dur - 0.03:
        t = tt(0.02); x = bp(r.standard_normal(len(t)), 2500, 7000, 1) * np.exp(-t / 0.004); i = ns(k); y[i:i + len(x)] += x[: len(y) - i]; k += 0.035
    return y * a
def quill(dur, r, a=1.0):
    t = tt(dur); return fades(bp(r.standard_normal(len(t)), 2500, 7500, 1) * (0.4 + 0.6 * np.abs(np.sin(TAU * 7 * t))) * a, 0.01, 0.03)
def rustle(r, a=1.0, dur=0.7):
    t = tt(dur); return fades(bp(r.standard_normal(len(t)), 700, 5000, 1) * (0.5 + 0.5 * smooth_noise(len(t), r, 18)) * np.sin(np.pi * t / dur) * a, 0.02, 0.05)
def shimmer(r, a=1.0):
    y = np.zeros(ns(1.2))
    for k in range(7): x = ding(r, 0.6, 1760 + 220 * k); i = ns(k * 0.06); y[i:i + len(x)] += x[: len(y) - i]
    return y * a

def tape_screech(r, a=1.0, dur=0.45):
    """packing tape pulled off a roll: a bright ratcheting rip"""
    t = tt(dur); y = bp(r.standard_normal(len(t)), 1800, 7500, 1) * (0.55 + 0.45 * np.abs(np.sin(TAU * 38 * t))) * np.sin(np.pi * t / dur) ** 0.4
    return fades(y * a, 0.005, 0.03)
def paper_slap(r, a=1.0):
    t = tt(0.3); y = bp(r.standard_normal(len(t)), 300, 6000, 1) * np.exp(-t / 0.025) * 1.4 + np.sin(phase(140 * (1 + np.exp(-t / 0.01)))) * np.exp(-t / 0.04) * 0.6
    return fades(y * a, 0.0004, 0.03)
def roller_squish(dur, r, a=1.0):
    t = tt(dur); y = lp(r.standard_normal(len(t)), 1800) * (0.5 + 0.5 * np.sin(TAU * 1.2 * t)) ** 2; return fades(y * a, 0.05, 0.08)
def clang(r, a=1.0):
    return fades(modal(1.6, [(180, 1.0, 0.9), (412, 0.7, 0.6), (731, 0.5, 0.4), (1290, 0.3, 0.25)], r) * a, 0.0004, 0.2)
def deflate(r, a=1.0, dur=1.2):
    t = tt(dur); u = t / dur; y = bp(r.standard_normal(len(t)), 400, 2500, 1) * (1 - u) ** 1.5 + 0.3 * np.sin(phase(220 * (1 - 0.6 * u))) * (1 - u)
    return fades(y * a, 0.02, 0.1)
def heartbeat(r, a=1.0):
    y = np.zeros(ns(0.8))
    for k, g in [(0.0, 1.0), (0.22, 0.7)]: x = thud(r, g, 48, 0.3); i = ns(k); y[i:i + len(x)] += x[: len(y) - i]
    return y * a
def sad_horn(r, a=1.0):
    y = np.zeros(ns(1.8)); k = 0.0
    for nm in ["G3", "F#3", "F3", "E3"]:
        x = I.brass(F_(mid(nm)), 0.4 if nm != "E3" else 0.8, 0.6, r, "tuba"); i = ns(k); y[i:i + x.shape[-1]] += (x if x.ndim == 1 else x[0])[: len(y) - i]; k += 0.36
    return y * a

def toot(r, dur=0.6, f0=92, a=1.0, bend=0.3):
    """the gag: a brassy raspberry, pitch sagging, sputtering out"""
    t = tt(dur); u = t / dur
    f = f0 * (1 + bend * np.sin(np.pi * u) + 0.06 * smooth_noise(len(t), r, 9)) * (1 - 0.25 * u ** 3)
    ph = phase(f); pulse = (np.sin(ph) > 0.5).astype(float) - 0.3
    y = bp(pulse, 120, 2600, 1) * 1.4 + bp(r.standard_normal(len(t)), 500, 3500, 1) * 0.25 * (pulse > 0) + 0.5 * np.sin(ph)
    sput = np.where(u > 0.72, (np.sin(TAU * 17 * t) > -0.2).astype(float), 1.0)
    env = np.minimum(1, u / 0.04) * (1 - u) ** 0.35
    return fades(np.tanh(y * 1.5) * env * sput * a, 0.002, 0.04)
def roar(r, a=1.0, dur=1.0):
    t = tt(dur); u = t / dur; f = 110 * (1.25 - 0.4 * u) * (1 + 0.05 * np.sin(TAU * 31 * t))
    ph = phase(f); y = np.tanh(3 * sum(np.sin(ph * h) / h for h in range(1, 9))) * (0.6 + 0.4 * np.abs(np.sin(TAU * 27 * t)))
    y = bp(y, 150, 2600, 1) + 0.5 * bp(r.standard_normal(len(t)), 400, 3000, 1) * np.sin(np.pi * u)
    return fades(y * np.sin(np.pi * np.minimum(1, u * 1.1)) ** 0.4 * a, 0.03, 0.15)
def chatter(dur, r, a=1.0):
    return ratchet(dur, r, a, 19)
def gulp(r, a=1.0):
    t = tt(0.22); return fades(np.sin(phase(260 - 150 * (t / 0.22) ** 0.5)) * np.sin(np.pi * t / 0.22) * a, 0.004, 0.02)

def ook(r, a=1.0, f0=620, n=4):
    """macaque chatter: quick rising-falling chirps"""
    out = np.zeros(ns(0.11 * n + 0.25))
    for k in range(n):
        d = 0.085; t = tt(d); u = t / d
        f = f0 * (1.0 + 0.5 * np.sin(np.pi * u)) * (1 + 0.12 * k) * r.uniform(0.9, 1.1)
        ph = phase(f); y = sum(np.sin(ph * h) / h for h in range(1, 6)); y = bp(y, 600, 3200, 1) * np.sin(np.pi * u) ** 0.6
        i0 = ns(k * 0.11 + r.uniform(0, 0.012)); out[i0:i0 + len(y)] += y
    return fades(out * a, 0.005, 0.05)
def whoop(r, a=1.0, f0=260, dur=0.45):
    """a langur whoop: a hooting glide up"""
    t = tt(dur); u = t / dur; f = f0 * (1 + 1.1 * u ** 1.6) * (1 + 0.02 * np.sin(TAU * 11 * t)); ph = phase(f)
    y = sum(np.sin(ph * h) / h ** 1.1 for h in range(1, 7)); y = bp(y, 250, 2600, 1) * np.sin(np.pi * np.minimum(1, u * 1.05)) ** 0.5
    return fades(y * a, 0.02, 0.06)
def scream(r, a=1.0, f0=300, dur=0.8):
    """a man yelling: saw with vowel formants and a wobble"""
    t = tt(dur); u = t / dur; f = f0 * (1 + 0.25 * np.sin(np.pi * u)) * (1 + 0.035 * np.sin(TAU * 7 * t) + 0.02 * smooth_noise(len(t), r, 12)); ph = phase(f)
    y = sum(np.sin(ph * h) / h for h in range(1, 14)); y = bp(y, 650, 1150, 1) + bp(y, 1250, 1900, 1) * 0.8 + bp(y, 2500, 3400, 1) * 0.35
    y = np.tanh(y * 1.5) + hp(r.standard_normal(len(t)), 3000) * 0.04
    return fades(y * a * np.minimum(1, u * 8) * (1 - u ** 4), 0.01, 0.1)
def crowd_scream(r, n=10, dur=1.0, a=1.0, lo=210, hi=380):
    out = np.zeros(ns(dur + 0.45))
    for k in range(n):
        y = scream(r, 1.0, r.uniform(lo, hi), r.uniform(0.6, dur)); i0 = ns(r.uniform(0, 0.25)); out[i0:i0 + len(y)] += y * r.uniform(0.5, 1)
    return fades(out * a / np.sqrt(n), 0.01, 0.1)
def whipcrack(r, a=1.0):
    t = tt(0.3); y = hp(r.standard_normal(len(t)), 1800) * np.exp(-t / 0.012) * 2 + bp(r.standard_normal(len(t)), 300, 1500, 1) * np.exp(-t / 0.05)
    return fades(y * a, 0.0003, 0.05)
def stampfx(r, a=1.0): return np.concatenate([paper_slap(r, a), np.zeros(10)])[: ns(0.3)] if False else paper_slap(r, a)

def cues():
    C = []
    def c(t, name, x, lu, p=0.0):
        if 0 <= t < DUR - 0.05: C.append((t, name, x, lu, p))
    b = lambda k, d=0: (B[k] + d) / FPS
    whoosh = lambda d=0.6, hi=2600: G.whoosh(d, rr(), 0.3, 350, hi)
    lib = lambda p: libwav(f"{LIB}/{p}")
    gasp = lib("kevit_football_e01/audio/sfx/crowd_gasp.wav"); cheer_s = lib("kevit_football_e01/audio/sfx/crowd_cheer_small.wav")
    def engine(d, f0, f1, a=1.0):
        fq = np.linspace(f0, f1, ns(d)); x = np.sign(np.sin(phase(fq))) * 0.5 + np.sin(phase(fq * 0.5)) * 0.6; x = lp(x, 1400) * (1 + 0.35 * np.sin(TAU * 23 * tt(d))); return fades(x * a * np.sin(np.pi * tt(d) / d) ** 0.6, 0.05, 0.15)
    def steps(t0, n, gap, lu, big=1.0, p0=-0.3, p1=0.3):
        for i in range(n): c(t0 + i * gap, "step", footfall(rr(), 1.0, big), lu, p0 + (p1 - p0) * i / max(1, n - 1))
    def chat(t0, n, lu, f0=620, p=0.0):
        for i in range(n): c(t0 + i * 0.28, "monkey chatter", ook(rr(), 1.0, f0 * (1 + 0.1 * (i % 3)), 3 + i % 3), lu, p + (i % 3 - 1) * 0.3)
    # HOOK
    c(0.0, "slip swish", whoosh(0.35, 3200), -8, 0.3); c(b("fired", 0), "fired: stamp", thud(rr(), 1.0, 70, 0.5), -3); c(b("fired", 1), "slip slap", paper_slap(rr(), 1.0), -4, 0.2); c(b("monkey", 4), "sad horn", sad_horn(rr(), 0.9), -7, -0.2)
    steps(b("hired", 0), 7, 0.11, -8, 1.2); c(b("scream", -2), "forty men scream", crowd_scream(rr(), 12, 0.9), -3); c(b("place", 2), "the boss laughs", ook(rr(), 1.0, 700, 5), -6, 0.4)
    # NEW DELHI
    c(b("this", 0), "rise", whoosh(0.9, 2200), -8); c(b("parliament", 0), "ding", ding(rr(), 1.0, 1320), -8, 0.3); c(b("president", 5), "bell", bell(rr(), 1.0, 392), -10, -0.2); c(b("tens", 2), "dive", whoosh(0.7, 3000), -8)
    chat(b("tens", 6), 6, -6)
    # THEFTS
    c(b("they1", 0), "to the office", whoosh(0.5, 3000), -7); c(b("lunches", -3), "snatch", pop_sfx(rr(), 1.0, 520), -5, 0.3); c(b("lunches", 0), "tiffin clink", clink_gate(rr(), 0.9), -6, 0.3); c(b("lunches", 8), "laugh", ook(rr(), 1.0, 720, 4), -6, 0.4)
    c(b("they2", 4), "pop up", pop_up(rr(), 1.0, 480), -7, 0.3); c(b("phones", -2), "snatch", pop_sfx(rr(), 1.0, 640), -5, 0.3); c(b("phones", 8), "selfie", shutter(rr(), 1.0), -6, 0.3); c(b("phones", 12), "gasp", gasp[: ns(0.7)], -9)
    c(b("shred", -2), "into the office", whoosh(0.4, 3200), -8)
    for i in range(7): c(b("shred", 2) + i * 0.13, "rip", crunch(rr(), 0.9, 0.16), -7, (i % 3 - 1) * 0.4)
    c(b("files", 0), "paper storm", rustle(rr(), 1.0, 0.9), -7); c(b("files", 6), "whee", ook(rr(), 1.0, 900, 5), -7, -0.3)
    # PM OFFICE
    c(b("they5", 2), "to the big office", whoosh(0.5, 2800), -8)
    for i in range(6): c(b("strolled", 0) + i * 0.17, "little steps", plop(rr(), 0.8, 300 + (i % 2) * 60), -9, -0.4 + i * 0.1)
    c(b("office", -8), "into the chair", flex(rr(), 0.35, 0.9, 120, 300), -8); c(b("office", 0), "desk bell", ding(rr(), 1.0, 1760), -5); c(b("office", 9), "phone monkey", ook(rr(), 1.0, 760, 4), -7, 0.4)
    # NOBODY, SACRED
    c(b("nobody", 0), "the guard steps up", footfall(rr(), 1.0, 1.2), -8, -0.4); c(b("dare", -2), "thinks again", boing(rr(), 200, 0.8, 0.4), -8, -0.4); c(b("hurt", 2), "innocent whistle", hi_whistle(rr(), 0.8, 0.6), -9, -0.4)
    c(b("sacred", -24), "over the avenue", whoosh(0.9, 2400), -8); c(b("sacred", 0), "bell", bell(rr(), 1.0, 523), -7); c(b("sacred", 10), "happy chatter", ook(rr(), 0.9, 640, 4), -8, 0.3)
    for i in range(3): c(b("so1", 2) + i * 0.16, "munch", crunch(rr(), 0.8, 0.12), -8, 0.2)
    # THE LANGUR
    c(b("hired2", 0), "hired", coin_ding(rr(), 1.0, 2200), -7); c(b("fear", -12), "they freeze", gasp[: ns(0.8)], -7); c(b("fear", -2), "a heavy step", thud(rr(), 1.0, 55, 0.6), -4); c(b("fear", 8), "turn", whoosh(0.4, 3200), -8)
    c(b("bigger", 0), "step", footfall(rr(), 1.0, 1.6), -6); c(b("bigger", 9), "step", footfall(rr(), 1.0, 1.6), -6); c(b("langur", -2), "the langur whoops", whoop(rr(), 1.0, 240, 0.5), -4); c(b("langur", 6), "drum", thud(rr(), 1.0, 60, 0.6), -6)
    # PATROL
    c(b("about", 0), "up over the avenue", whoosh(0.6, 2600), -8); steps(b("about", 4), 14, 0.27, -8, 1.5, -0.2, 0.2)
    for i in range(3): c(b("patrolled", 0) + i * 0.3, "patrol whoop", whoop(rr(), 1.0, 230 + i * 30, 0.4), -6, (i - 1) * 0.5)
    c(b("capital", 6), "the thieves panic", gasp[: ns(0.6)], -9); chat(b("thieves", -18) if False else b("ran", -22), 5, -6, 900); c(b("ran", -12), "stampede", herd_gallop(1.2, rr(), 1.0), -6)
    # FIRED
    c(b("then", 0), "back to the gate", whoosh(0.7, 2400), -7); c(b("fired2", 0), "fired", thud(rr(), 1.0, 70, 0.5), -4); c(b("fired2", 1), "slip", paper_slap(rr(), 1.0), -5, 0.2)
    for i in range(5): c(b("every", 0) + i * 0.14, "slip after slip", paper_slap(rr(), 0.8), -7, -0.5 + i * 0.25)
    c(b("langur2", 2), "sad horn", sad_horn(rr(), 1.0), -6); c(b("wait", -5), "record scratch", tape_screech(rr(), 1.0, 0.28), -5); c(b("plan", 8), "peek", pop_up(rr(), 1.0, 520), -9, -0.4); c(b("working", 6), "snicker", ook(rr(), 0.9, 760, 4), -7, -0.4)
    # YOU SEE
    steps(b("see", -4), 4, 0.12, -9, 1.0, 0.5, 0.2); c(b("protected", -2), "the rule book", thunk(rr(), 1.0), -5, 0.3); c(b("wildlife", 4), "ding", ding(rr(), 1.0, 1568), -8, 0.3); c(b("leash", 0), "the leash", flex(rr(), 0.4, 0.9, 150, 90), -7, -0.3)
    c(b("three", 6), "bars fall", slide_whistle(rr(), 900, 200, 0.4, 0.9), -7, -0.3); c(b("jail", -1), "clang", clang(rr(), 1.0), -3, -0.3); c(b("jail", 0), "slam", doorslam(rr(), 1.0), -4, -0.3); c(b("jail", 10), "gulp", gulp(rr(), 1.0), -7, -0.3)
    c(b("illegal", -1), "ILLEGAL", bam(rr(), 1.0), -3); c(b("illegal", 10), "wah", sad_horn(rr(), 0.8), -8)
    # FORTY MEN
    c(b("kept", 0), "idea", pop_sfx(rr(), 1.0, 700), -8); c(b("replaced", -2), "swap", whoosh(0.45, 3400), -7); c(b("monkey2", 0), "salute", handclap(rr(), 0.9), -7); steps(b("forty2", 4), 8, 0.12, -8, 1.2)
    c(b("hoot", -1), "hoot", whoop(rr(), 1.0, 200, 0.3), -4, 0.5); c(b("hoot", 5), "hoot", whoop(rr(), 1.0, 220, 0.3), -5, 0.3); c(b("bark", -1), "bark", growl(rr(), 1.0, 0.22), -4, 0.0); c(b("bark", 5), "bark", growl(rr(), 1.0, 0.2), -5, -0.1)
    c(b("screech", -1), "screech", crowd_scream(rr(), 4, 0.7, 1.0, 380, 560), -3, -0.4); c(b("like", 4), "all forty", crowd_scream(rr(), 14, 1.1), -5); c(b("like", 20), "a banana, unimpressed", crunch(rr(), 0.9, 0.15), -8, 0.3)
    # UNTIL THE MEN WENT HOME
    c(b("worked", -2), "the thieves bolt", ook(rr(), 1.0, 1000, 5), -6, 0.3); c(b("temp", 0), "sun down", slide_whistle(rr(), 800, 300, 0.5, 0.8), -8)
    for i in range(3): c(b("temp", 4) + i * 0.14, "clock", tick(rr(), 1.0), -9)
    steps(b("thieves", 0), 5, 0.13, -10, 1.0, 0.0, 0.8)
    for i in range(6): c(b("temp", 10) + i * 0.08, "pop back", pop_up(rr(), 0.9, 420 + i * 60), -7, -0.6 + i * 0.2)
    chat(b("home", 2), 2, -6)
    # SUMMIT
    c(b("for", 0), "down the avenue", whoosh(0.8, 2400), -7); c(b("summit", 6), "motorcade", engine(1.6, 90, 120, 0.8), -9)
    for i, nm in enumerate(["G4", "B4", "D5"]): c(b("summit", 0) + i * 0.1, "fanfare", I.brass(F_(mid(nm)), 0.22 if i < 2 else 0.5, 0.6, rr(), "horn"), -7)
    c(b("added", 2), "plant", thunk(rr(), 0.9), -6, -0.3); c(b("life", 2), "ta-da", pop_up(rr(), 1.0, 600), -7, -0.3); c(b("cutouts", -4), "plant", thunk(rr(), 0.9), -6, -0.2); c(b("cutouts", 6), "plant", thunk(rr(), 0.8), -7, 0.2)
    # THEY SIT ON TOP
    c(b("officials", 4), "facepalm", smack(rr(), 0.8), -8, -0.4); 
    for i in range(4): c(b("officials", -4) + i * 0.13, "hop on", boing(rr(), 260 + i * 50, 0.7, 0.25), -8, -0.3 + i * 0.3)
    c(b("top", 4), "banana", crunch(rr(), 0.9, 0.15), -8, 0.2); c(b("top", 10), "wah wah", sad_horn(rr(), 0.9), -7)
    # NEW PLAN
    c(b("so3", 0), "back to the gate", whoosh(0.7, 2400), -7); c(b("plan2", -1), "poster", paper_slap(rr(), 1.0), -4); c(b("out", 2), "pin", tick(rr(), 1.0), -8); c(b("hire", 2), "turn", whoosh(0.4, 3000), -8)
    c(b("hire", 6), "auditions", crowd_scream(rr(), 8, 0.9), -5); c(b("screaming", 10), "more", crowd_scream(rr(), 6, 0.7, 1.0, 300, 480), -6, 0.3); c(b("time", -4), "turn back", whoosh(0.4, 3000), -8)
    c(b("real", -1), "the strip", paper_slap(rr(), 1.0), -4); c(b("real", 0), "bam", bam(rr(), 0.9), -4); c(b("langur3", 6), "ding", ding(rr(), 1.0, 1760), -6)
    # PAYOFF
    c(b("fourteen", -6), "to the bench", whoosh(0.5, 2600), -8)
    for i in range(14): c(b("fourteen", 2) + i * 0.085, "years tick by", tick(rr(), 1.0), -8, -0.5 + i / 13)
    c(b("firing", 10), "steps", footfall(rr(), 1.0, 1.1), -9, -0.5); c(b("firing", 16), "steps", footfall(rr(), 1.0, 1.1), -9, -0.4); c(b("delhi2", 2), "hmm", pop_up(rr(), 1.0, 500), -8); c(b("wants", 2), "the cap", shimmer(rr(), 1.0), -7)
    c(b("back2", -4), "cap on", pop_sfx(rr(), 1.0, 620), -5); c(b("back2", 0), "ding", ding(rr(), 1.0, 1568), -6); c(b("turns", 4), "drum", thud(rr(), 1.0, 60, 0.5), -6); c(b("man", 0), "drum", thud(rr(), 1.0, 66, 0.5), -6)
    c(b("was", 2), "the real whoop", whoop(rr(), 1.0, 230, 0.6), -3); c(b("was", 6), "panic", ook(rr(), 1.0, 1000, 6), -4, 0.4); c(b("amonkey", 0), "they scatter", whoosh(0.4, 4000), -7, -0.3); c(b("amonkey", 4), "cheer", cheer_s[: ns(0.25)], -9)
    e = lambda d: (B["end"] + d) / FPS
    c(e(5), "true story", whoosh(0.35, 3000), -8); c(e(8), "the real photo", shutter(rr(), 1.0), -4); c(e(20), "headline", paper_slap(rr(), 1.0), -5, 0.3); c(e(32), "headline", paper_slap(rr(), 1.0), -5, 0.3)
    return C

def beds():
    Bd = []
    def bed(a, b, name, x, lu): Bd.append((a, name, fades(x, 0.3, 0.3), lu))
    t = lambda k, d=0: (B[k] + d) / FPS
    def mixin(o_, x, g):
        x = np.atleast_2d(x); n = min(o_.shape[1], x.shape[1]); o_[:, :n] += x[:, :n] * g; return o_
    room = lambda d: mixin(st(lp(G.breeze(d, rr(), 0.5), 600)), G.bird_chirps(d, rr(), 0.3), 0.5)
    wind = lambda d: st(lp(G.breeze(d, rr(), 0.7), 1400))
    harbour = lambda d: mixin(st(lp(G.breeze(d, rr(), 0.6), 900)), G.water_bed(d, rr(), 0.6, 0.7), 0.7)
    city = lambda d: mixin(st(lp(G.breeze(d, rr(), 0.6), 500)), chatter(d, rr(), 0.5), 0.6)
    crowd = lambda d: mixin(st(lp(G.breeze(d, rr(), 0.4), 600)), chatter(d, rr(), 0.9), 1.0)
    rain = lambda d: st(hp(lp(rr().standard_normal(ns(d)), 7000), 900) * 0.5 + lp(rr().standard_normal(ns(d)), 400) * 0.4)
    hum = lambda d: st(np.sin(phase(np.full(ns(d), 100.0))) * 0.4 + lp(rr().standard_normal(ns(d)), 1800) * 0.5)
    night = lambda d: mixin(st(G.water_bed(d, rr(), 0.5, 0.6)), G.crickets(d, rr(), 3), 0.5)
    dark = lambda d: st(lp(G.breeze(d, rr(), 0.5), 300))
    seg = [(0, t("this"), "the gate", city, -23), (t("this"), t("they1"), "high air", wind, -22), (t("they1"), t("they5"), "the office", city, -22),
           (t("they5"), t("sacred", -8), "the big office", room, -25), (t("sacred", -8), t("about"), "the lawn", room, -23), (t("about"), t("then"), "the avenue", city, -22), (t("then"), t("so2"), "the dark gate", dark, -24),
           (t("so2"), t("temp"), "the gate crowd", crowd, -21), (t("temp"), t("for"), "dusk", night, -23), (t("for"), t("so3"), "the summit crowd", crowd, -21), (t("so3"), t("fourteen"), "the gate", city, -22), (t("fourteen"), DUR, "morning birds", room, -23)]
    for a, b_, name, fn, lu in seg: bed(a, b_ - a, name, fn(b_ - a), lu)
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
    LINE_DB = [0.9, -0.3, 0.3, -0.4, 0.3, -0.3, 0.6, -0.4, 0.4, -0.3, -0.3, 0.3, 0.9]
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
    PUNCH = {"place", "monkeys", "files", "office", "langur", "whip", "ran", "working", "jail", "illegal", "langurs", "lungors", "lungor", "home", "them", "monkey"}
    pd = np.zeros(N)
    for w_ in words:
        if w_["word"].strip(".,:;?!%").lower() in {p.strip(".") for p in PUNCH}: pd[ns(max(0, w_["start"] - 0.05)): ns(w_["end"] + 0.08)] = 1
    pd = ndimage.uniform_filter1d(pd, ns(0.06))
    bedg = dbg(-1.5 * pd)[None, :]
    mus, sfx = mus * bedg, sfx * bedg
    # per-word adaptive duck: keep every word >= 10.5 dB above the music and >= 12 dB above the SFX (RMS over the word)
    rms = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
    for it in range(5):
        em, es = np.zeros(N), np.zeros(N)
        for w_ in words:
            i0, i1 = ns(max(0, w_["start"] - 0.03)), ns(max(w_["end"], w_["start"] + 0.14) + 0.03)
            vr = rms(voice[:, i0:i1])
            em[i0:i1] = np.minimum(em[i0:i1], min(0.0, vr - rms(mus[:, i0:i1]) - 12.0))
            es[i0:i1] = np.minimum(es[i0:i1], min(0.0, vr - rms(sfx[:, i0:i1]) - 13.0))
        em = ndimage.uniform_filter1d(ndimage.minimum_filter1d(em, ns(0.06)), ns(0.05))
        es = ndimage.uniform_filter1d(ndimage.minimum_filter1d(es, ns(0.06)), ns(0.05)); es[: ns(3.0)] = np.maximum(es[: ns(3.0)], -1.5)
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
        w("# Langur men short - soundtrack cue sheet\n")
        w("Music and most SFX are original, synthesized by `langur_audio.py`; gasp, cheer, cow moo, stomp and wind come from our own audio library. Voice = `voice_vs/voice.wav` (VoiceStudio, Shorts Narrator Bright Locked (EN) ca2b8a4d, speed 0.95, +4.2 dB at 2.8 kHz), gain only.\n")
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
