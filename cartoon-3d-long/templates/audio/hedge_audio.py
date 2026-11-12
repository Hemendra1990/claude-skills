# Soundtrack of the great-hedge short: original score + synthesized SFX + our library sounds + mix, numpy/scipy only.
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
# BGM (original): "Saga Sail" - a D-minor Norse-ish march at 108 bpm: open-fifth drone, frame drum (low timpani) on 1 and 3,
# horn tune, fife counter, plucked lyre. Sparse fog pad, music box on the ice, full horn for the fleet, drops to drum rolls + low
# pad in the storm (no tune), warm horn for the reveal, music box for the records, grumpy tuba for Flóki, full band + glock button.
# =====================================================================================================
BQ = 60 / 108.0
M = lambda name: {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11, "Bb": 10, "Eb": 3, "Ab": 8, "F#": 6, "C#": 1, "D#": 3}[name]
def mid(s): return 12 * (int(s[-1]) + 1) + M(s[:-1])
F_ = I.m2f
MEL = [("D5", 0.5), ("Eb5", 0.5), ("F#5", 1), ("G5", 0.5), ("F#5", 0.5), ("Eb5", 1), ("D5", 1), ("A4", 1), ("D5", 2),
       ("G5", 1), ("A5", 0.5), ("Bb5", 0.5), ("A5", 1), ("G5", 0.5), ("F#5", 0.5), ("Eb5", 1), ("F#5", 0.5), ("Eb5", 0.5), ("D5", 2)]
CH = [["D2", "A2", "D3", "F#3"], ["D2", "A2", "D3", "F#3"], ["Eb2", "Bb2", "Eb3", "G3"], ["D2", "A2", "D3", "F#3"], ["G1", "D2", "G2", "Bb2"], ["D2", "A2", "D3", "F#3"], ["C2", "G2", "C3", "Eb3"], ["D2", "A2", "D3", "F#3"]]
MELs = [("A4", 2), ("D5", 2), ("Eb5", 1.5), ("D5", 0.5), ("A4", 3), (None, 1)]
CHs = [["D2", "A2", "D3", "F#3"], ["Eb2", "Bb2", "Eb3", "G3"], ["D2", "A2", "D3", "F#3"], ["C2", "G2", "C3", "Eb3"]]
def build_bgm():
    out = np.zeros((2, N)); notes = []
    t = lambda k, d=0: (B[k] + d) / FPS
    def put(x, at, g=1.0, p=0.0):
        if 0 <= at < DUR - 0.05: place(out, pan(x, p) if x.ndim == 1 else x, at, g)
    def band(t0, t1, inst="horn", vel=0.7, mel=True, sparse=False, drum=True, drone=True):
        chs, mels = (CHs, MELs) if sparse else (CH, MEL)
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
    band(0.0, t("boss", -4), "pluck", 0.85)                                       # hook to the smugglers: plucked march on a drone
    band(t("boss", -2), t("camel", -8), "horn", 0.8)                              # Hume grows the hedge
    band(t("camel", -6), t("first", -2), "tuba", 0.75, sparse=True)               # the camel's verdict
    band(t("first", 0), t("wait", -3), "pluck", 0.9)                              # through, over, the tally
    band(t("wait", 6), t("see", -4), "", 0.6, mel=False, sparse=True)             # worst: night, drums + drone only
    band(t("see", -2), t("evened", -2), "box", 0.65, sparse=True, drum=False)     # x-ray: salt is water
    band(t("evened", 0), t("century", -4), "vibes", 0.7, sparse=True)             # same price, everyone walks away
    band(t("century", 2), t("built", -4), "pluck", 0.6, sparse=True, drum=False)  # a century later
    band(t("built", -2), DUR, "horn", 0.9)                                        # payoff
    for k, nm in enumerate(["D6", "F#6", "A6"]): put(I.glock(F_(mid(nm)), 0.5, rr(), 0.7), t("crunchy", 4) + k * 0.08, 0.9, 0)
    for k in range(2): put(I.timpani(F_(mid("D3")), 0.6, rr(), 1.0), t("wait", 0) + k * 0.3, 0.8, 0)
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

def cues():
    C = []
    def c(t, name, x, lu, p=0.0): C.append((t, name, x, lu, p))
    b = lambda k, d=0: (B[k] + d) / FPS
    fr_ = lambda f: f / FPS
    whoosh = lambda d=0.6, hi=2600: G.whoosh(d, rr(), 0.3, 350, hi)
    lib = lambda p: libwav(f"{LIB}/{p}")
    cheer_s = lib("kevit_football_e01/audio/sfx/crowd_cheer_small.wav"); gasp = lib("kevit_football_e01/audio/sfx/crowd_gasp.wav"); laugh = lib("ramu_jungle/audio/sfx/crowd_laugh.wav")
    # HOOK: three heel clicks down the saluting row, a lathi thump, the hedge rustles (3+ events in the first 3 s)
    for k in range(3): c(fr_(1 + k * 7), f"heel click {k}", smack(rr(), 0.9), -8, 0.3 - k * 0.3)
    c(fr_(30), "lathi thump", thunk(rr()), -9); c(b("hedge", -2), "hedge rustle", rustle(rr(), 1.0, 0.9), -11)
    c(b("thorns", -10), "crane whoosh up", whoosh(0.9, 2400), -11); c(b("thorns", 0), "thorn snap", crunch(rr(), 1.0, 0.2), -9)
    c(b("day", -4), "time-lapse whoosh", whoosh(1.0, 3000), -11); c(b("day", 0), "time-lapse ticks", ratchet(1.2, rr(), 1.0, 18), -15)
    c(b("night", -2), "night falls", lp(rumble(0.8, rr(), 0.7, 60), 500), -14); c(b("night", 2), "owl", (lambda r: np.concatenate([fades(np.sin(phase(np.full(ns(0.25), 420.0))) * np.sin(np.pi * tt(0.25) / 0.25), 0.02, 0.05), np.zeros(ns(0.08)), fades(np.sin(phase(np.full(ns(0.35), 380.0))) * np.sin(np.pi * tt(0.35) / 0.35), 0.02, 0.05)]))(rr()), -15)
    c(b("guarding", 0), "dawn chime", chime(rr(), 0.8, 784), -13)
    c(b("hedge", -2), "giant hedge boom", thud(rr(), 1.0, 40, 1.2), -8); c(b("hedge", 4), "thorns creak", G.creak(0.8, rr()), -13)
    c(b("aslong", -6), "whoosh to the sky", whoosh(0.7, 3200), -10); c(b("london", -8), "BIG BEN BONG", bell(rr(), 1.0, 165), -9)
    c(b("const", -10), "travel whoosh", whoosh(0.6, 5200), -8); c(b("const", 4), "gulls", gull(rr()), -13); c(b("const", 8), "sea wind", lp(G.breeze(1.0, rr(), 0.8), 1600), -16)
    c(b("posts", -4), "whoosh back", whoosh(0.5, 4200), -10)
    for k in range(6): c(b("posts", 0) + k * 0.18, f"post ding {k}", ding(rr(), 0.7, 880 + 110 * k), -16)
    c(b("hunting", 0), "swoop down", whoosh(0.7, 3000), -10); c(b("salt1", -2), "sack poke", thunk(rr(), 0.8), -10); c(b("salt1", -8), "salt trickle", sizzle(1.6, rr()), -12); c(b("salt1", 2), "salt sparkle", twinkle(rr()), -12)
    c(b("taxed", 2), "ka-ching", chaching(rr()), -9)
    c(b("smugglers", -6), "over the top whoosh", whoosh(0.8, 2800), -10)
    for k in range(6): c(b("sneak", -6) + k * 0.22, f"tiptoe {k}", plop(rr(), 0.7, 260 + 40 * (k % 2)), -17)
    c(b("bigger", -2), "hedge grows", flex(rr(), 0.8, 1.0, 80, 260), -11); c(b("bigger", 0), "growing rustle", rustle(rr(), 1.0, 1.0), -11); c(b("thick", 2), "hedge lands", thud(rr(), 1.0, 50, 0.8), -9)
    c(b("nothing", 6), "smug ding", ding(rr(), 0.8, 660), -14)
    for k in range(5): c(b("camel", 0) + k * 0.32, f"camel chew {k}", crunch(rr(), 0.6, 0.12), -17, -0.2)
    c(b("crunchy", 10), "BIG CRUNCH", crunch(rr(), 1.0, 0.4), -7, -0.2); c(b("crunchy", 14), "thorn snap", crunch(rr(), 1.0, 0.15), -11)
    c(b("first", -2), "crane whoosh", whoosh(1.0, 2600), -10); c(b("herds", -4), "camel herd gallop", herd_gallop(2.4, rr()), -9)
    c(b("straight", -4), "hedge bursts", bam(rr()), -7); c(b("straight", -2), "branches rip", rustle(rr(), 1.0, 0.8), -9); c(b("straight", 8), "villagers gasp", gasp, -12)
    for k in range(4): c((B["threw"] - 8 + k * 12) / FPS, f"sack whoosh {k}", whoosh(0.7, 3400), -12, 0.2); c((B["threw"] - 8 + k * 12 + 26) / FPS, f"sack catch {k}", paper_slap(rr(), 0.9), -11, -0.1)
    c(b("overtop", 10), "snore", snore(rr(), 0.8, 1.4), -15, 0.3)
    for k in ("n2", "n3", "n6"): c(b(k, -6), f"chalk {k}", chalk(0.35, rr()), -11); c(b(k, 0), f"tally ding {k}", ding(rr(), 1.0, 990 if k != "n6" else 1320), -10)
    c(b("n6", 8), "crowd gasp", gasp, -13)
    c(b("wait", -2), "record scratch", slide_whistle(rr(), 1200, 500, 0.3, 1.0), -8)
    for k in range(10): c(b("wait", 10) + k * 0.33, f"night sack whoosh {k}", whoosh(0.5, 3200), -16, (k % 3 - 1) * 0.5)
    c(b("see", -4), "WHIP to x-ray", whoosh(0.4, 5200), -8); c(b("see", 4), "x-ray hum", lp(rumble(2.5, rr(), 0.6, 55), 400), -15)
    c(b("water", 0), "water rush", slurp(1.2, rr()), -12); c(b("cheap", 0), "low coin", coin_ding(rr(), 0.9, 1400), -12); c(b("costly", 0), "coin stack", twinkle(rr()), -11)
    c(b("pours", 0), "jets pour", splash(rr()), -10); c(b("holes", 4), "trickle", drip(rr()), -13); c(b("hill", 0), "low rumble", rumble(1.2, rr(), 1.0, 45), -12)
    c(b("evened", 2), "levels even out", shimmer(rr()), -9); c(b("evened", 24), "jets stop", deflate(rr(), 1.0, 0.9), -12)
    c(b("same", 0), "warm chime", chime(rr(), 0.9, 587), -11)
    for k in range(8): c(b("everyone", 0) + k * 0.24, f"walk-off step {k}", footfall(rr(), 0.5, 0.6), -18, (k % 2) * 0.4 - 0.2)
    c(b("walked", 4), "small cheer", cheer_s[: ns(1.6)], -14)
    c(b("century", -12), "tilt to sky whoosh", whoosh(1.0, 2200), -11); c(b("century", 2), "time bell", bell(rr(), 0.8, 392), -12)
    for k in range(6): c(b("writer", 0) + k * 0.4, f"writer step {k}", rustle(rr(), 0.6, 0.18), -18)
    c(b("bank", 0), "soft thud", thud(rr(), 0.7, 60, 0.5), -12); c(b("dirt", 4), "sad horn", sad_horn(rr()), -12)
    c(b("through2", -4), "step boing", boing(rr(), 220, 1.0, 0.35), -11); c(b("find", -2), "LAST BUSH CRUNCH", crunch(rr(), 1.0, 0.35), -7, 0.2); c(b("find", 6), "gulp", plop(rr(), 1.0, 220), -11, 0.2)
    return C

def beds():
    Bd = []
    def bed(a, b, name, x, lu): Bd.append((a, name, fades(x, 0.3, 0.3), lu))
    t = lambda k, d=0: (B[k] + d) / FPS
    murmur = lambda d: st(libloop(f"{LIB}/kevit_football_e01/audio/sfx/crowd_murmur.wav", d))
    room = lambda d: st(lp(G.breeze(d, rr(), 0.5), 600))
    wind = lambda d: st(lp(G.breeze(d, rr(), 0.7), 1400))
    def crickets(d):
        y = np.zeros(ns(d)); k = 0.0; r_ = rr()
        while k < d - 0.2:
            x = bp(np.sin(phase(np.full(ns(0.09), 4300))) * (np.sin(TAU * 60 * tt(0.09)) > 0), 3000, 6000, 1) * np.sin(np.pi * tt(0.09) / 0.09); i = ns(k); y[i:i + len(x)] += x[: len(y) - i]; k += r_.uniform(0.12, 0.5)
        return st(y)
    seg = [(0, t("smugglers", -4), "village murmur at the post", lambda d: murmur(d), -26),
           (t("smugglers", -4), t("first", 0), "dry wind, far side", lambda d: wind(d), -27),
           (t("first", 0), t("wait", 0), "village murmur", lambda d: murmur(d), -26),
           (t("wait", 0), t("see", -3), "night crickets", lambda d: crickets(d), -28),
           (t("see", -3), t("same", 0), "x-ray hush", lambda d: room(d), -33),
           (t("same", 0), t("century", 0), "village murmur", lambda d: murmur(d), -27),
           (t("century", 0), DUR, "fields breeze", lambda d: wind(d), -28)]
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
    LINE_DB = [1.6, -0.8, -0.6, -0.7, 0.8, 1.0, -0.5, 1.0, 0.6, 1.3, -0.7, 0.7, -0.6, 0.8, -0.6, 0.6, 1.6]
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
    PUNCH = {"crunchy", "salt", "over", "dirt", "find", "nobody", "hill"}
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
        w("# Great Hedge short - soundtrack cue sheet\n")
        w("Music and most SFX are original, synthesized by `hedge_audio.py`; thunder, rain, wind, crowd cheer/gasp/murmur, gate and cart creaks come from our own audio library. Voice = `voice_vs/voice.wav` (VoiceStudio, Shorts Narrator Bright Locked (EN) ca2b8a4d, speed 0.95, +2.5 dB at 2.6 kHz), gain only.\n")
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
