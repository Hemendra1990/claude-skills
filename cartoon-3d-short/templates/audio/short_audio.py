# Soundtrack of "The Ant That Picks the Lion's Dinner": original score + synthesized SFX + mix, all numpy/scipy.
# Picture constants mirror the Remotion story (src/videos/ants/story.ts: TOTAL 2050 f @ 30 fps, beats locked to
# voice/words.json). Standard mix: music bed +3 dB vs the old -13 LU (=-10 LU under the voice per section, ducked
# 3 dB while words are spoken), SFX events -6 dB under their naive level, voice gain only.
# Writes mix.wav (48 kHz, stereo, 24-bit, exact length), stem_voice/music/sfx.wav (mix gain, pre-limiter), cues.md.
import os, json
import numpy as np
from scipy import ndimage, signal
from dsp import (SR, TAU, ns, tt, rng, dbg, lp, hp, bp, reson, peq, colored, smooth_noise, fades, phase, modal, pan, st, place,
                 widen, make_ir, convolve_st, integrated, momentary, momentary_max, true_peak, lra, read_wav, write_wav)
import instruments as I
import sfx_gen as G
import bz

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FPS, TOTAL = 30, 2050  # authoring timeline; remapped to the VoiceStudio take below
DUR = TOTAL / FPS
N = ns(DUR)
TARGET_LUFS, CEIL_DBTP = -15.0, -1.2
MUSIC_REL, DUCK_DB, SFX_DB = -10.0, -5.0, -6.0
MUSIC_TRIM = 3.0  # +2 dB: bed matched to the bee short (music ~ -10.5 LU under the voice overall)
fr = lambda f: f / FPS

# ---------------- picture beats (story.ts) ----------------
LIONS_W, HOOK_END = 2.02, 3.1
CHEW, THORNS_SW, WIND, BOTTLES, BODYG = 5.82, 6.58, 7.72, 8.78, 9.94
GRABS, POUR, CHARGE, SOFT = 11.28, 12.4, 13.0, 14.32
SIX, PACKING = 15.94, 17.24
SMASH, BUT, TALL = 19.54, 21.16, 22.26
POUNCE = 26.16
THEN, NEWANT, MOVED, BIGHEAD, ISLAND = 27.4, 29.28, 29.52, 30.44, 31.98
KILLED, GUARDED = 33.54, 34.92
NOTICED, TREES2, BREAKS = 35.98, 37.1, [37.52, 37.84, 38.38]
LUCKILY, UNLUCKY, HUNGRY = 39.66, 42.26, 44.22
RUNS, BREATH, SNEAK = 45.64, 46.2, 47.48
HIDE, FURNITURE = 49.2, 50.46
SPREAD, FEWER = 51.8, 53.82
SWITCHED, BIGGER, FIGHT = 55.1, 56.2, 57.64
Y2003, ZERO, Y2020, FORTY2 = 58.28, 59.98, 61.52, 62.52
KING, ORDERS, ANT_END = 64.42, 66.14, 66.74
FLASH = fr(92)
SHOTS = [(1, 0, 94), (2, 94, 160), (3, 160, 283), (4, 283, 322), (5, 322, 476), (6, 476, 568), (7, 568, 702), (8, 702, 815),
         (9, 815, 905), (10, 905, 1000), (11, 1000, 1072), (12, 1072, 1190), (13, 1190, 1262), (14, 1262, 1342), (15, 1342, 1458),
         (16, 1458, 1534), (17, 1534, 1640), (18, 1640, 1745), (19, 1745, 1892), (20, 1892, TOTAL)]
# ---- remap the authoring timeline onto the VoiceStudio narration (same warp as the picture: story.ts toOld) ----
VOICE_DIR = os.path.join(ROOT, "voice_vs")
_TW = json.load(open(os.path.join(VOICE_DIR, "timewarp.json")))
_P = _TW["pairs"]
def W(t_old):
    """authoring time -> output time (inverse of story.ts toOld)"""
    for i in range(len(_P) - 1):
        (a0, b0), (a1, b1) = _P[i], _P[i + 1]
        if b0 <= t_old <= b1: return a0 + (a1 - a0) * (t_old - b0) / (b1 - b0)
    return _P[-1][0]
for _n in ["LIONS_W", "HOOK_END", "CHEW", "THORNS_SW", "WIND", "BOTTLES", "BODYG", "GRABS", "POUR", "CHARGE", "SOFT", "SIX", "PACKING", "SMASH", "BUT",
           "TALL", "POUNCE", "THEN", "NEWANT", "MOVED", "BIGHEAD", "ISLAND", "KILLED", "GUARDED", "NOTICED", "TREES2", "LUCKILY", "UNLUCKY", "HUNGRY",
           "RUNS", "BREATH", "SNEAK", "HIDE", "FURNITURE", "SPREAD", "FEWER", "SWITCHED", "BIGGER", "FIGHT", "Y2003", "ZERO", "Y2020", "FORTY2",
           "KING", "ORDERS", "ANT_END", "FLASH"]:
    globals()[_n] = W(globals()[_n])
BREAKS = [W(b) for b in BREAKS]
SHOTS = [(i, round(W(a / 30) * 30), round(W(b / 30) * 30)) for i, a, b in SHOTS]
TOTAL = _TW["new_total_frames"]
SHOTS[-1] = (SHOTS[-1][0], SHOTS[-1][1], TOTAL)
DUR = TOTAL / FPS
N = ns(DUR)
GOLDEN = {9, 10, 11, 20}
st_ = lambda i: fr(SHOTS[i - 1][1])
en_ = lambda i: fr(SHOTS[i - 1][2])

R = rng(2024)
def rr(): return rng(int(R.integers(1 << 30)))
def lufs_m(x): return momentary_max(st(x))
def lufs_i(x): return integrated(st(x))

# =====================================================================================================
# SOUND GENERATORS (own synthesis)
# =====================================================================================================
def tick(r, f=4200, dur=0.012, a=1.0):
    t = tt(dur); return hp(r.standard_normal(len(t)), f) * np.exp(-t / 0.0018) * a
def ant_feet(dur, r, rate=26.0, heavy=False):
    """tiny tapping legs: dense high ticks (heavy = the big-headed ant, lower and slower)"""
    y = np.zeros(ns(dur))
    t = 0.0
    while t < dur - 0.02:
        x = tick(r, 2600 if heavy else 4800, 0.012, r.uniform(0.4, 1.0))
        i = ns(t); y[i:i + len(x)] += x[: len(y) - i]
        t += r.exponential(1 / rate)
    return fades(y, 0.01, 0.05)
def swarm(dur, r, rate=180.0):
    """many ants pouring: dense rustle of ticks + a dry hiss"""
    y = ant_feet(dur, r, rate) * 0.6
    y += bp(r.standard_normal(ns(dur)), 3000, 9000, 1) * 0.08 * (0.6 + 0.4 * smooth_noise(ns(dur), r, 6))
    return fades(y, 0.08, 0.15)
def pop(r, f=900, a=1.0):
    t = tt(0.09); f_ = f * (1 + 1.6 * np.exp(-t / 0.01))
    return fades(np.sin(phase(f_)) * np.exp(-t / 0.025) * a + tick(r, 2000, 0.09, 0.3), 0.0005, 0.02)
def bottle(f0, dur, r, a=1.0):
    """wind across a hole: breathy sine with slow wobble (the whistling thorn)"""
    t = tt(dur)
    f = f0 * (1 + 0.012 * np.sin(TAU * 4.8 * t) + 0.006 * smooth_noise(len(t), r, 3))
    env = np.minimum(1, t / 0.15) * np.minimum(1, (dur - t) / 0.3)
    y = np.sin(phase(f)) + 0.12 * np.sin(2 * phase(f))
    y += bp(r.standard_normal(len(t)), f0 * 0.8, f0 * 1.3, 1) * 0.35
    return fades(y * env * a, 0.01, 0.05)
def rustle(dur, r, bright=2500, a=1.0):
    n = ns(dur)
    m = np.clip(smooth_noise(n, r, 9) * 1.4, 0, None) ** 2
    return fades(bp(r.standard_normal(n), bright * 0.4, bright * 2.4, 1) * (0.25 + m) * a, 0.03, 0.08)
def slurp(r, a=1.0):
    t = tt(0.45); f = 600 + 1400 * (t / 0.45)
    y = bp(r.standard_normal(len(t)), 500, 3500, 1) * np.abs(np.sin(TAU * 7 * t)) ** 2
    y += 0.4 * np.sin(phase(f)) * np.exp(-((t - 0.32) / 0.06) ** 2)
    return fades(y * np.minimum(1, (0.45 - t) / 0.1) * a, 0.01, 0.04)
def growl(dur, r, f0=70, a=1.0, roar=0.0):
    """lion growl/roar: rough low pulse train through formants; roar>0 opens up to a bright 'aaar'"""
    t = tt(dur)
    jit = 1 + 0.08 * smooth_noise(len(t), r, 25)
    env = np.minimum(1, t / (0.08 + 0.1 * roar)) * np.exp(-np.maximum(0, t - dur * 0.55) / (0.25 + 0.2 * roar))
    f = f0 * (1 + roar * 1.4 * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 0.7) * jit
    pulses = np.sign(np.sin(phase(f))) * 0.5 + np.sin(phase(f))
    noise = r.standard_normal(len(t)) * (0.5 + 0.5 * np.abs(np.sin(phase(f))))
    y = lp(pulses * 0.6 + noise * 0.5, 900 + 1800 * roar)
    for fc, q, g in [(350 + 400 * roar, 4, 1.0), (900 + 400 * roar, 5, 0.6), (2300, 6, 0.25 * (0.4 + roar))]:
        y = y + reson(y, fc, q) * g * 0.3
    return fades(np.tanh(y * 1.4) * env * a, 0.01, 0.1)
def zebra_bark(r, a=1.0):
    """zebra alarm: a sharp 'kwa-ha' (two squeaky honks)"""
    out = np.zeros(ns(0.55))
    for k, (t0, f0, d) in enumerate([(0.0, 520, 0.16), (0.2, 430, 0.26)]):
        t = tt(d); f = f0 * (1 + 0.3 * np.sin(np.pi * t / d)) * (1 + 0.04 * r.standard_normal(len(t)).cumsum() / 200)
        y = np.sign(np.sin(phase(f))) * 0.4 + np.sin(phase(f))
        y = bp(y, 400, 3800, 1) + bp(r.standard_normal(len(t)), 1200, 4000, 1) * 0.3
        y *= np.sin(np.pi * t / d) ** 0.6
        i = ns(t0); out[i:i + len(y)] += y[: len(out) - i]
    return fades(out * a, 0.005, 0.05)
def snort(r, a=1.0, low=1.0):
    t = tt(0.35)
    y = bp(r.standard_normal(len(t)), 250 * low, 2200 * low, 1) * np.exp(-t / 0.09) * (1 + 0.6 * np.sin(TAU * 38 * t))
    return fades(y * a, 0.003, 0.04)
def hoof(r, a=1.0, f=180):
    t = tt(0.12); return fades((np.sin(TAU * f * t) * np.exp(-t / 0.02) + tick(r, 1500, 0.12, 0.5)) * a, 0.0005, 0.02)
def hooves(dur, r, rate=7.0, a=1.0, f=180):
    y = np.zeros(ns(dur)); t = 0.0; k = 0
    while t < dur - 0.1:
        x = hoof(r, r.uniform(0.6, 1.0) * a, f * r.uniform(0.9, 1.1)); i = ns(t); y[i:i + len(x)] += x[: len(y) - i]
        k += 1; t += (1 / rate) * (0.55 if k % 2 else 1.45) * 0.5 + (1 / rate) * 0.5
    return y
def thud(r, a=1.0, f=55, dur=0.7):
    t = tt(dur)
    y = np.sin(phase(f * (1 + 0.8 * np.exp(-t / 0.03)))) * np.exp(-t / 0.18) + lp(r.standard_normal(len(t)), 300) * np.exp(-t / 0.06) * 0.7
    y += bp(r.standard_normal(len(t)), 600, 3000, 1) * np.exp(-t / 0.25) * 0.12
    return fades(y * a, 0.001, 0.1)
def pant(dur, r, rate=2.6, a=1.0):
    y = np.zeros(ns(dur)); t = 0.0; k = 0
    while t < dur - 0.2:
        d = 0.16 if k % 2 == 0 else 0.13
        x = bp(r.standard_normal(ns(d)), 500 if k % 2 == 0 else 800, 2600, 1) * np.sin(np.pi * tt(d) / d) ** 1.5
        i = ns(t); y[i:i + len(x)] += x[: len(y) - i] * (1.0 if k % 2 == 0 else 0.7)
        t += 1 / (2 * rate); k += 1
    return fades(y * a, 0.02, 0.1)
def snore(dur, r, a=1.0):
    t = tt(dur)
    breath = np.clip(np.sin(TAU * 0.9 * t), 0, None) ** 2
    y = bp(r.standard_normal(len(t)), 150, 900, 1) * (1 + 0.8 * np.sin(TAU * 32 * t)) * breath
    y += 0.3 * np.sin(phase(1400 + 300 * np.sin(TAU * 0.9 * t))) * np.clip(-np.sin(TAU * 0.9 * t), 0, None) ** 3
    return fades(y * a, 0.05, 0.2)
def clinkplate(r, a=1.0):
    return fades(modal(0.9, [(2350, 1.0, 0.25), (3720, 0.6, 0.16), (5400, 0.35, 0.09), (1180, 0.3, 0.3)], r) * a, 0.0005, 0.05)
def woodblock(r, f=1250, a=1.0):
    return fades(modal(0.25, [(f, 1.0, 0.05), (f * 2.7, 0.4, 0.02)], r) * a, 0.0005, 0.02)
def yelp(r, a=1.0):
    t = tt(0.3); f = 700 * (1 + 0.6 * np.sin(np.pi * t / 0.3))
    y = bp(np.sign(np.sin(phase(f))) * 0.3 + np.sin(phase(f)), 400, 4000, 1) * np.sin(np.pi * t / 0.3)
    return fades(y * a, 0.005, 0.03)
def chirp(r, a=1.0):
    t = tt(0.18); f = 2400 + 1800 * t / 0.18
    return fades(np.sin(phase(f)) * np.sin(np.pi * t / 0.18) * a, 0.002, 0.02)

# =====================================================================================================
# MUSIC (original): F major, 104 bpm; marimba + pizzicato + shaker; sections follow the picture
# =====================================================================================================
BPM = 104.0
Q = 60 / BPM
def marimba(f, vel=0.7, r=None, dur=1.2):
    r = r or rng(0)
    k = (440 / f) ** 0.3
    y = modal(dur, [(f, 1.0, 0.55 * k), (f * 3.93, 0.22 * vel, 0.08), (f * 9.2, 0.06 * vel, 0.02)], r)
    t = tt(dur); y += lp(r.standard_normal(len(t)), 2500) * np.exp(-t / 0.002) * 0.15 * vel
    return fades(y * vel, 0.0005, 0.06)
def shaker(r, vel=0.4):
    t = tt(0.09); return fades(hp(r.standard_normal(len(t)), 5000) * np.exp(-((t - 0.02) / 0.018) ** 2) * vel, 0.001, 0.01)
def kick(r, vel=0.8):
    t = tt(0.4); return fades(np.sin(phase(52 * (1 + 2.0 * np.exp(-t / 0.025)))) * np.exp(-t / 0.16) * vel, 0.0005, 0.03)
M = lambda name: {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11, "Bb": 10, "Eb": 3, "Ab": 8, "Db": 1, "F#": 6, "C#": 1, "G#": 8}[name]
def mid(s):
    """'C5', 'Bb4' -> midi"""
    n, o = (s[:-1], int(s[-1]))
    return 12 * (o + 1) + M(n)
F_ = I.m2f

# melody in eighths: (pitch or None, eighths)
THEME = [("C5", 1), ("A4", 1), ("C5", 1), ("F5", 1), ("E5", 1), ("C5", 1), ("D5", 2),
         ("Bb4", 1), ("D5", 1), ("F5", 1), ("E5", 1), ("C5", 3), (None, 1),
         ("C5", 1), ("A4", 1), ("C5", 1), ("F5", 1), ("G5", 1), ("F5", 1), ("E5", 1), ("D5", 1),
         ("Bb4", 1), ("G4", 1), ("E4", 1), ("G4", 1), ("F4", 3), (None, 1)]
CHORDS = [["F2", "C3"], ["Bb2", "F2"], ["F2", "C3"], ["C3", "G2"]]  # per bar root-fifth for the pizz bass
SNEAK_BASS = ["D2", "F2", "G#2", "A2", "D2", "F2", "A2", "G#2"]

def build_music():
    out = np.zeros((2, N))
    notes = []  # (t, name) for the cue sheet
    def put(x, t, g=1.0, p=0.0):
        if t < 0 or t >= DUR: return
        place(out, pan(x, p) if x.ndim == 1 else x, t, g)
    def theme(t0, bars=4, vel=0.75, inst="marimba", tr=0, p=0.15):
        t = t0
        for nm, e in THEME:
            if t >= t0 + bars * 4 * Q - 1e-6: break
            if nm:
                f = F_(mid(nm) + tr)
                x = marimba(f, vel, rr()) if inst == "marimba" else I.pluck(f, vel * 0.9, rr(), 0.6, 0.7) if inst == "pluck" else I.glock(f, vel * 0.7, rr(), 1.4)
                put(x, t, 1.0, p)
            t += e * Q / 2
        notes.append((t0, f"theme ({inst}, {bars} bars)"))
    def bass(t0, t1, vel=0.55, pat=CHORDS, swing=False):
        b, t = 0, t0
        while t < t1 - 0.05:
            ch = pat[(b // 4) % len(pat)] if pat is CHORDS else None
            nm = ch[(b % 4) % 2] if ch else pat[b % len(pat)]
            put(I.pluck(F_(mid(nm)), vel, rr(), 0.55, 0.3), t, 1.0, -0.1)
            b += 1; t += Q
    def groove(t0, t1, vel=0.35, kicks=True):
        t, k = t0, 0
        while t < t1 - 0.02:
            put(shaker(rr(), vel * (1.0 if k % 2 else 0.6)), t, 1.0, 0.35)
            if kicks and k % 4 == 0: put(kick(rr(), 0.6), t, 1.0, 0)
            t += Q / 2; k += 1
    def chord_pad(t0, dur, names, vel=0.35, warm=900):
        x = I.pad([F_(mid(n)) for n in names], dur, vel, rr(), att=0.4, rel=0.8, warm=warm)
        place(out, x, t0)
    def sroll(t0, dur, v0, v1, g=0.5):
        for (tt_, v) in I.snare_roll(t0, t0 + dur, v0, v1, rr()): put(I.snare(v, rr(), 0.2, buzz=True), tt_, g, 0)
    def stab(t, names, vel=0.6, kind="stab"):
        for n in names: put(I.brass(F_(mid(n)), 0.22, vel, rr(), kind), t, 0.5, 0)
    # ---- hook: pizz pickup, little tiptoe line, stab + cymbal into the flash ----
    for i, nm in enumerate(["C4", "F4", "A4", "C5", "A4", "F4"]):
        put(I.pluck(F_(mid(nm)), 0.55, rr(), 0.5, 0.6), 0.15 + i * Q / 2, 1.0, 0.1)
    put(I.pluck(F_(mid("D5")), 0.6, rr(), 0.6, 0.6), LIONS_W - 0.02, 1, 0.1)
    put(I.pluck(F_(mid("C#5")), 0.6, rr(), 0.6, 0.6), LIONS_W + Q / 2, 1, 0.1)
    stab(W(3.02), ["F3", "A3", "C4", "F4"], 0.3)
    place(out, st(I.cymbal(0.45, rr(), 1.8)), FLASH - 0.6, 0.35)
    notes.append((0.15, "hook: pizz tiptoe + stab"))
    # ---- story A: setting, bodyguards, grab (bright) ----
    tA = HOOK_END
    theme(tA, 4, 0.7)
    bass(tA, SOFT - 0.2); groove(tA + 4 * Q, SOFT - 0.2, 0.3)
    theme(tA + 16 * Q, 3, 0.62, "glock", 12, -0.2)
    put(I.triangle(0.5, rr()), BODYG - 0.02, 0.6, 0.4)
    for k in range(6):  # pour: rising pizz run into the trunk charge
        put(I.pluck(F_(mid("C4") + [0, 2, 4, 5, 7, 9][k] + 12), 0.5, rr(), 0.4, 0.8), POUR + k * Q / 3, 1, 0.2)
    stab(SOFT, ["Db4", "F4", "Ab4"], 0.7)
    notes.append((SOFT, "ouch stab (Db)"))
    # ---- flee: fast pizz run down + timpani ----
    for k in range(16):
        put(I.pluck(F_(mid("F5") - [0, 2, 4, 5, 7, 9, 10, 12][k % 8] - 12 * (k // 8)), 0.45, rr(), 0.3, 0.8), SIX - 0.1 + k * Q / 4, 1, 0.1 * (-1) ** k)
    put(I.timpani(F_(mid("F2")), 0.8, rr()), PACKING, 0.7, 0)
    bass(PACKING + Q, SMASH - 0.3)
    groove(SIX + 4 * Q, SMASH - 0.3, 0.3)
    # ---- smash + plains reveal: theme fuller ----
    put(I.timpani(F_(mid("C2")), 0.9, rr()), SMASH + 0.5, 0.8, 0)
    place(out, st(I.cymbal(0.55, rr(), 2.4)), TALL - 0.5, 0.35)
    theme(BUT - 0.5, 3, 0.72)
    chord_pad(BUT - 0.5, en_(7) - BUT + 0.2, ["F3", "A3", "C4"], 0.3)
    bass(BUT - 0.5, en_(7))
    # ---- ambush: sneaky minor tiptoe ----
    tS = en_(7)
    t = tS; k = 0
    while t < POUNCE - 0.05:
        put(I.pluck(F_(mid(SNEAK_BASS[k % 8])), 0.6, rr(), 0.35, 0.3), t, 1, -0.1)
        if k % 2: put(I.pluck(F_(mid(SNEAK_BASS[k % 8]) + 24), 0.3, rr(), 0.25, 0.7), t + Q / 2, 1, 0.3)
        t += Q; k += 1
    notes.append((tS, "ambush tiptoe (D minor)"))
    put(I.timpani(F_(mid("D2")), 0.6, rr()), POUNCE + 0.05, 0.5)
    stab(POUNCE + 0.62, ["D4", "F4", "A4", "D5"], 0.6)  # after "pouncing", in the gap before "on zebras"
    # ---- the new ant (golden, ominous): low pad + vibes ----
    chord_pad(THEN - 0.2, 4.4, ["D2", "A2", "D3", "F3"], 0.45, 600)
    for k, nm in enumerate(["D4", "F4", "E4", "C#4"]):
        put(I.vibes(F_(mid(nm)), 0.45, rr(), 1.6), THEN + 0.3 + k * 1.1, 1, -0.2)
    chord_pad(BIGHEAD - 0.4, KILLED - BIGHEAD + 0.2, ["Bb1", "F2", "Bb2", "D3"], 0.4, 600)
    for k, nm in enumerate(["C5", "E5", "G5", "C6", "G5"]):  # island lick (steel-pan-ish vibes)
        put(I.vibes(F_(mid(nm)), 0.5, rr(), 1.0, trem=7), ISLAND + k * Q / 2, 1, 0.25)
    sroll(KILLED - 0.05, 0.9, 0.3, 0.7)
    stab(KILLED + 0.9, ["A3", "C#4", "E4"], 0.55)
    put(I.pluck(F_(mid("A2")), 0.5, rr(), 1.2, 0.2), GUARDED, 1, 0)  # lazy low note: "guarded nothing"
    put(I.pluck(F_(mid("G#2")), 0.4, rr(), 1.2, 0.2), GUARDED + 0.45, 1, 0)
    # ---- the breaking: tension pulse, timpani on each crash ----
    chord_pad(st_(12), en_(12) - st_(12), ["D2", "A2", "D3", "E3"], 0.35, 700)
    t = st_(12); k = 0
    while t < en_(12) - 0.1:
        put(I.pluck(F_(mid("D2")), 0.5 + 0.03 * k, rr(), 0.3, 0.3), t, 1, 0); t += Q / 2; k += 1
    for tb in BREAKS: put(I.timpani(F_(mid("A1")), 0.9, rr()), tb + 0.45, 0.75)
    # ---- deadpan: stop. "Luckily" = glock ding; "Unluckily" = low brass womp ----
    put(I.glock(F_(mid("C6")), 0.55, rr(), 2.0), LUCKILY + 0.05, 1, 0.2)
    put(I.glock(F_(mid("F6")), 0.45, rr(), 2.0), LUCKILY + 0.05 + Q, 1, 0.2)
    put(I.brass(F_(mid("F2")), 0.5, 0.7, rr(), "tuba", fall=-200), UNLUCKY + 0.05, 0.8)
    put(I.brass(F_(mid("E2")), 0.9, 0.7, rr(), "tuba", fall=-400), UNLUCKY + 0.05 + 2 * Q, 0.8)
    # ---- explanation: walking pizz bass + shaker, music box in the room ----
    bass(en_(14), st_(16), 0.5, ["F2", "A2", "C3", "D3", "Bb2", "A2", "G2", "C3"])
    groove(en_(14), st_(16), 0.25, kicks=False)
    for k, nm in enumerate(["F5", "A5", "C6", "A5", "G5", "E5", "F5", None, "C6", "Bb5", "A5", "G5"]):
        if nm: put(I.musicbox(F_(mid(nm)), 0.5, rr(), 1.4), st_(16) + 0.1 + k * Q / 2, 1, 0.2)
    # ---- spotted -> buffalo: theme in D minor, drums build, hit on "fight back" ----
    theme(st_(17), 3, 0.62, "pluck", -3)
    bass(st_(17), FIGHT - 0.05, 0.5, ["D2", "A2", "D2", "A2", "Bb2", "F2", "A2", "E2"])
    groove(SWITCHED - 0.3, FIGHT - 0.05, 0.4)
    sroll(SWITCHED, FIGHT - SWITCHED - 0.05, 0.2, 0.8, 0.45)
    put(I.timpani(F_(mid("D2")), 0.55, rr()), FIGHT + 0.08, 0.45)  # soft: "fight back" stays on top
    # ---- the plate: counting plinks; woodblock "zero"; stinger on forty-two ----
    for k in range(8): put(I.pluck(F_(mid(["F4", "A4", "C5", "A4"][k % 4])), 0.4, rr(), 0.35, 0.6), Y2003 + k * Q / 2, 1, 0.2)
    put(woodblock(rr(), 1250, 0.9), ZERO + 0.02, 0.8, 0)
    put(woodblock(rr(), 900, 0.9), ZERO + 0.02 + Q / 2, 0.8, 0)
    for k in range(6): put(I.pluck(F_(mid(["D4", "F4", "A4"][k % 3])), 0.42, rr(), 0.35, 0.6), Y2020 + k * Q / 2, 1, -0.2)
    stab(FORTY2 + 0.75, ["Bb3", "D4", "F4"], 0.5)
    put(I.glock(F_(mid("D6")), 0.5, rr()), FORTY2 + 0.75, 1, 0.2)
    # ---- finale: theme with horns + pad, final chord, a tiny ant plink ----
    tF = st_(20) - 0.2
    theme(tF, 3, 0.7)
    for k, nm in enumerate(["F3", "A3", "C4"]): put(I.brass(F_(mid(nm)), 1.4, 0.45, rr(), "horn"), KING - 0.05, 0.5, (k - 1) * 0.3)
    chord_pad(tF, DUR - tF - 0.6, ["F2", "C3", "F3", "A3"], 0.35)
    bass(tF, ORDERS - 0.2)
    for k, nm in enumerate(["F3", "A3", "C4", "F4"]): put(I.brass(F_(mid(nm)), 1.2, 0.5, rr(), "horn"), ANT_END + 0.5, 0.5, (k - 1.5) * 0.2)
    place(out, st(I.cymbal(0.4, rr(), 2.0)), ANT_END + 0.5, 0.3)
    put(I.glock(F_(mid("F7")), 0.5, rr(), 1.2), ANT_END + 1.1, 0.8, 0.3)
    notes.sort()
    return out, notes

# music sections for the level automation (start, end, LU vs voice)
MSEC = [(0, HOOK_END, -9.5), (HOOK_END, SOFT, -10.0), (SOFT, en_(7), -10.0), (en_(7), en_(8), -10.5), (en_(8), en_(11), -11.0),
        (en_(11), en_(12), -10.5), (en_(12), en_(14), -10.5), (en_(14), en_(16), -11.5), (en_(16), en_(18), -10.0),
        (en_(18), en_(19), -11.0), (en_(19), DUR, -9.5)]

# =====================================================================================================
# SFX cue list: (time, name, generator, naive LU vs voice, pan)   [event level = naive - 6 dB]
# =====================================================================================================
def cues():
    C = []
    def c(t, name, x, lu, p=0.0): C.append((t, name, x, lu, p))
    c(W(0.1), "ant legs tapping (hook)", ant_feet(1.3, rr(), 20), -14, -0.1)
    c(HOOK_END - 0.12, "lion lick slurp", slurp(rr()), -16, 0.2)
    c(CHEW - 0.12, "ant pops out of the hole", pop(rr(), 900), -10, -0.1)
    c(CHEW + 0.33, "second ant pops out", pop(rr(), 1150), -11, 0.15)
    c(WIND - 0.3, "gust across the thorns", G.breeze(1.8, rr(), 1.0, 0.4, 1600), -12, 0)
    c(BOTTLES - 0.5, "thorn whistle 1", bottle(740, 1.1, rr()), -10, -0.2)
    c(BOTTLES - 0.25, "thorn whistle 2", bottle(988, 0.9, rr()), -12, 0.25)
    c(BODYG - 0.1, "gasters up: tk-tk-tk", sum_at([tick(rr(), 3000, 0.02, 1.0) for _ in range(3)], 0.05), -12, 0)
    c(GRABS - 0.45, "trunk swish", G.whoosh(0.45, rr(), 0.3, 300, 1800), -13, -0.2)
    c(GRABS - 0.05, "branch rustle (grab)", rustle(0.6, rr(), 2200), -11, -0.3)
    c(POUR - 0.15, "ants pour out (swarm)", swarm(1.6, rr()), -9, -0.2)
    c(CHARGE, "ants charge up the trunk", swarm(1.3, rr(), 240), -10, 0.0)
    c(SOFT, "elephant trumpet (ouch)", bz.ele_trumpet(0.9, rr(), 1.0), -4, 0.1)
    for k in range(7): c(SIX - 0.2 + k * 0.38, f"elephant footfall {k + 1} (run)", bz.ele_step(rr(), 1.0), -10, 0.1 + 0.05 * k)
    c(PACKING - 0.15, "whoosh (sent packing)", G.whoosh(0.5, rr(), 0.35, 400, 2600), -12, 0.3)
    c(SMASH - 0.1, "trunk crack (tree smash)", G.wood_crack(rr()), -6, -0.1)
    c(SMASH + 0.05, "timber tear", G.timber_tear(rr(), 0.6), -10, -0.2)
    c(SMASH + 0.55, "tree lands: thud", thud(rr(), 1.0, 50), -6, -0.3)
    c(SMASH + 0.6, "leaves crash", rustle(0.8, rr(), 2600, 1.0), -11, -0.3)
    c(SMASH + 1.2, "happy elephant rumble", bz.ele_rumble(0.8, rr(), 0.8), -12, 0.1)
    c(st_(8) + 0.3, "lion creeps in the grass", rustle(1.4, rr(), 1800, 0.6), -15, 0.25)
    c(POUNCE - 0.05, "pounce whoosh", G.whoosh(0.45, rr(), 0.4, 300, 2400), -9, 0.3)
    c(POUNCE + 0.05, "lion roar (pounce)", growl(0.75, rr(), 75, 1.0, 0.8), -11, 0.2)
    c(POUNCE + 0.2, "zebra alarm bark", zebra_bark(rr()), -8, -0.3)
    c(POUNCE + 0.35, "zebra hooves gallop", hooves(0.9, rr(), 9, 1.0), -11, -0.3)
    c(THEN + 0.1, "big-headed ant footsteps", ant_feet(2.1, rr(), 12, heavy=True), -12, 0.25)
    c(NEWANT + 0.02, "native ant gasp", pop(rr(), 1600, 0.6), -14, -0.2)
    c(ISLAND - 0.06, "bubble pop", pop(rr(), 700, 1.0), -10, -0.2)
    c(KILLED - 0.1, "scuffle", np.concatenate([swarm(0.95, rr(), 320)]) + 0, -8, 0)
    for k in range(4): c(KILLED + k * 0.2, f"scuffle hit {k + 1}", tick(rr(), 1200, 0.06, 1.0) + 0, -12, (-1) ** k * 0.2)
    c(GUARDED + 0.1, "ant snore", snore(1.4, rr()), -13, 0)
    c(NOTICED, "elephant 'hmm' rumble", bz.ele_rumble(0.9, rr(), 1.0, tone=0.9), -9, 0.1)
    for k, tb in enumerate(BREAKS):
        c(tb - 0.02, f"thorn snap {k + 1}", G.wood_crack(rr()), -7, [-0.3, 0.2, 0.4][k])
        c(tb + 0.42, f"thorn hits the ground {k + 1}", thud(rr(), 0.9, 60, 0.5), -8, [-0.3, 0.2, 0.4][k])
    c(LUCKILY + 0.3, "content zebra snort", snort(rr(), 1.0, 1.2), -13, -0.2)
    c(UNLUCKY + 0.3, "buffalo snort (alert)", snort(rr(), 1.0, 0.6), -11, 0.1)
    c(HUNGRY - 0.05, "lion lick slurp", slurp(rr()), -10, -0.2)
    c(st_(15) + 0.1, "chase: zebra gallop", hooves(1.8, rr(), 10, 1.0), -11, -0.2)
    c(st_(15) + 0.3, "chase: lion paws", hooves(1.4, rr(), 8, 0.7, 120), -13, 0.2)
    c(BREATH - 0.05, "lion pants", pant(1.3, rr()), -9, 0.1)
    c(SNEAK, "sneaky paws in grass", rustle(0.9, rr(), 1500, 0.5), -15, 0.1)
    c(HIDE + 0.4, "floorboard creak", G.creak(0.4, rr(), 120, 160), -15, -0.2)
    for k in range(4): c(SPREAD + k * 0.08, f"zebra heads up {k + 1}", snort(rr(), 0.6, 1.4), -15, -0.3 + 0.15 * k)
    c(FEWER - 0.3, "zebras trot away", hooves(1.1, rr(), 6, 0.8), -13, -0.3)
    c(FEWER + 0.1, "lion sulk 'hmph'", growl(0.4, rr(), 95, 0.6, 0.0), -13, 0.2)
    c(BIGGER - 0.15, "buffalo snort (brace)", snort(rr(), 1.0, 0.5), -9, -0.2)
    c(BIGGER + 0.45, "hoof scrape", rustle(0.5, rr(), 900, 1.0), -12, -0.2)
    c(FIGHT - 0.25, "buffalo charge", hooves(0.5, rr(), 14, 1.0, 110), -9, -0.2)
    c(FIGHT + 0.1, "impact thump", thud(rr(), 1.0, 70, 0.6), -12, 0)
    c(Y2003 + 0.05, "plate set down: clink", clinkplate(rr()), -12, -0.1)
    c(ZERO + 0.25, "lion lick slurp", slurp(rr()), -13, 0.15)
    c(Y2020 + 0.3, "plate slices shift: swish", G.whoosh(0.5, rr(), 0.3, 800, 3200), -14, -0.1)
    c(FORTY2 + 0.4, "lion gulp", pop(rr(), 260, 1.0), -12, 0.1)
    c(KING - 0.05, "king roar", growl(1.0, rr(), 80, 1.0, 1.0), -11, 0)
    c(ORDERS - 0.25, "tiny ant 'hup!'", chirp(rr()), -11, -0.1)
    c(ANT_END + 0.05, "tiny salute tick", tick(rr(), 2500, 0.03, 1.0), -14, -0.1)
    return C

def sum_at(xs, gap):
    out = np.zeros(int(sum(len(x) for x in xs) + ns(gap) * len(xs)))
    i = 0
    for x in xs:
        out[i:i + len(x)] += x; i += len(x) + ns(gap)
    return out

def beds():
    """ambience beds per place (integrated LU vs voice)"""
    B = []
    day = [(st_(i), en_(i)) for i in range(1, 21) if i not in GOLDEN and i != 16]
    for (a, b) in day:
        n = b - a
        x = G.breeze(n + 0.6, rr(), 1.0, 0.15, 900)
        x = st(x) + pan(G.bird_chirps(n + 0.6, rr(), 0.35, "sparrow") * 0.12, 0.5)
        B.append((a - 0.3, f"savanna day air ({a:.1f}-{b:.1f})", fades(x, 0.3, 0.3), -24))
    for i in sorted(GOLDEN):
        a, b = st_(i), en_(i)
        x = st(G.breeze(b - a + 0.6, rr(), 0.8, 0.1, 700)) + pan(G.crickets(b - a + 0.6, rr(), 3) * 0.5, -0.3)
        B.append((a - 0.3, f"golden hour: breeze + crickets (shot {i})", fades(x, 0.3, 0.3), -24))
    a, b = st_(16), en_(16)
    B.append((a, "empty room tone", fades(st(lp(colored(ns(b - a), rr(), -1.0), 400)), 0.1, 0.1), -30))
    return B

# =====================================================================================================
def limiter(x, ceil_db, look=0.004, rel=0.08):
    """4x oversampled true-peak look-ahead limiter (gain from the max of the oversampled peaks)"""
    up = signal.resample_poly(x, 4, 1, axis=1)
    pk = np.max(np.abs(up), axis=0).reshape(-1, 4).max(axis=1)[: x.shape[1]]
    c = dbg(ceil_db)
    g = np.minimum(1.0, c / np.maximum(pk, 1e-9))
    L = ns(look)
    g = ndimage.minimum_filter1d(g, 2 * L + 1)
    a = np.exp(-1 / (rel * SR))
    sm = np.empty_like(g); v = 1.0
    for i in range(len(g)):  # attack instant, release smooth
        v = g[i] if g[i] < v else a * v + (1 - a) * g[i]; sm[i] = v
    return x * sm[None, :], sm

def main():
    words = json.load(open(os.path.join(VOICE_DIR, "words.json")))
    v, sr = read_wav(os.path.join(VOICE_DIR, "voice.wav"))
    assert sr == SR, sr
    voice = np.zeros((2, N)); vv = st(v[0] if v.shape[0] == 1 else v); voice[:, : min(N, vv.shape[1])] = vv[:, :N]
    vI = lufs_i(voice)
    print(f"voice {vI:.2f} LUFS")
    # ---- music with section levels + ducking ----
    mus, notes = build_music()
    gain = np.ones(N)
    for a, b, rel in MSEC:
        i0, i1 = ns(a), min(N, ns(b))
        seg = mus[:, i0:i1]
        if seg.shape[1] < ns(0.4) or not np.any(seg): continue
        cur = integrated(seg)
        vs = integrated(voice[:, i0:i1]) if np.any(voice[:, i0:i1]) else vI
        if np.isfinite(cur): gain[i0:i1] = dbg(vs + rel - cur + 3.0)  # +3 dB: duck below brings speech parts back to rel
    duck = np.zeros(N)
    for w in words: duck[ns(max(0, w["start"] - 0.06)): ns(w["end"] + 0.12)] = 1
    duck = ndimage.uniform_filter1d(duck, ns(0.12))
    gain = ndimage.uniform_filter1d(gain, ns(0.3)) * dbg(DUCK_DB * duck + (-3.0) * 0)
    gain *= dbg(-3.0 * 0)
    mus = mus * gain[None, :] * dbg(-3.0 + MUSIC_TRIM)
    mus = convolve_st(mus, make_ir(1.1, 7, hf=0.8)) * 0.18 + mus
    # ---- sfx ----
    sfx = np.zeros((2, N)); log = []
    ir = make_ir(0.8, 11, hf=0.7)
    for (t, name, x, lu, p) in cues():
        x = np.asarray(x, float)
        xs = pan(x, p) if x.ndim == 1 else x
        cur = lufs_m(xs)
        if not np.isfinite(cur): continue
        g = dbg(vI + lu + SFX_DB - cur)
        xs = xs * g
        xs = xs + convolve_st(xs, ir)[:, : xs.shape[1]] * 0.15
        place(sfx, xs, t)
        log.append((t, name, lu, lu + SFX_DB, p))
    sfx = sfx * dbg(-4.0 * duck)[None, :]
    for (t, name, x, lu) in beds():
        cur = lufs_i(x)
        place(sfx, x * dbg(vI + lu - cur), t)
        log.append((t, name, lu, lu, 0.0))
    # ---- punch words: the bed drops a further 6 dB under them ----
    PUNCH = {"dinner", "pouncing", "fight", "back", "king", "ant", "bodyguards", "packing", "nothing", "zero", "forty-two", "42", "2003", "2020", "fewer", "buffalo"}
    pd = np.zeros(N)
    for w_ in words:
        if w_["word"].strip(".,:;?!%").lower() in PUNCH: pd[ns(max(0, w_["start"] - 0.05)): ns(w_["end"] + 0.08)] = 1
    pd = ndimage.uniform_filter1d(pd, ns(0.06))
    bedg = dbg(-6.0 * pd)[None, :]
    mus, sfx = mus * bedg, sfx * bedg
    # ---- master ----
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
    # ---- cue sheet ----
    gv, gm, gs = voice * dbg(G0), mus * dbg(G0), sfx * dbg(G0)
    with open(os.path.join(HERE, "cues.md"), "w") as f:
        w = lambda s="": f.write(s + "\n")
        w("# The Ant That Picks the Lion's Dinner - soundtrack cue sheet\n")
        w("All sound is original, synthesized by `ants_audio.py` (+ instrument/sfx libraries from the bee short). Voice = `voice_vs/voice.wav` (VoiceStudio, Shorts Narrator (EN)), gain only.\n")
        w(f"- mix.wav: 48 kHz stereo 24-bit, {N} samples = {N / SR:.3f} s (= {TOTAL} frames @ 30 fps)")
        w(f"- Integrated **{integrated(y):.1f} LUFS**, true peak **{tp:.2f} dBTP**, LRA {lra(y):.1f} LU, max momentary {momentary_max(y):.1f} LUFS")
        w(f"- Stems: voice {integrated(gv):.1f}, music {integrated(gm):.1f}, sfx {integrated(gs):.1f} LUFS; limiter max GR {-20 * np.log10(gr.min()):.2f} dB, "
          f">0.5 dB on {100 * np.mean(gr < dbg(-0.5)):.2f} % of samples\n")
        w("## Voice vs bed per shot (LUFS integrated, at mix gain)\n")
        w("| shot | time s | voice | music | sfx | voice - (music+sfx) LU |")
        w("|---|---|---|---|---|---|")
        for (i, a, b) in SHOTS:
            i0, i1 = ns(fr(a)), ns(fr(b))
            vi, mi, si = (integrated(s[:, i0:i1]) if np.any(s[:, i0:i1]) else -99 for s in (gv, gm, gs))
            bi = integrated((gm + gs)[:, i0:i1])
            w(f"| {i} | {fr(a):.2f}-{fr(b):.2f} | {vi:.1f} | {mi:.1f} | {si:.1f} | {vi - bi:.1f} |")
        w("\n## Music map\n")
        for t, s in notes: w(f"- {t:6.2f} s  {s}")
        w("\n## SFX events + beds (naive LU vs voice, applied LU after the -6 dB event standard)\n")
        w("| time s | frame | cue | naive | applied | pan |")
        w("|---|---|---|---|---|---|")
        for t, name, lu, ap, p in sorted(log): w(f"| {t:.2f} | {round(t * FPS)} | {name} | {lu:+.0f} | {ap:+.0f} | {p:+.1f} |")
    print(f"mix {integrated(y):.2f} LUFS, TP {tp:.2f} dBTP, music {integrated(gm):.1f}, sfx {integrated(gs):.1f}, voice {integrated(gv):.1f}")

if __name__ == "__main__":
    main()
