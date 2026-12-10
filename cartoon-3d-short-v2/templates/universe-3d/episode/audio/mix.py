#!/usr/bin/env python3
"""Episode soundtrack: original score + word-timed effects, all synthesized with the studio's numpy kit
(../../../audio). Voice stays about 9-10 LU over the score and the effects bus (user: Shorts beds louder).
Edit the two EPISODE sections; leave the engine and the mastering alone.
Writes mix.wav, stem_voice.wav, stem_music.wav, stem_sfx.wav, mix_stats.json next to this file."""
import os, sys, json
import numpy as np
from scipy import ndimage, signal
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE + '/../../../audio'); sys.path.insert(0, HERE + '/..')
from dsp import (SR, TAU, ns, tt, rng, dbg, lp, hp, bp, colored, smooth_noise, fades, phase, modal, shelf,
                 pan, st, place, make_ir, convolve_st, integrated, momentary_max, true_peak, lra, read_wav, write_wav)
from instruments import m2f, brass, glock, vibes, musicbox, fife, snare, snare_roll, cymbal, timpani, brush, pluck, pad, triangle
import sfx_gen as G
from timeline import T, DUR, WORDS

N = ns(DUR)
R0 = rng(20260101)  # change per episode: another seed, other takes of every noise effect


def rr():
    return rng(int(R0.integers(1 << 30)))


def thump(f=55.0, d=0.7, tau=0.18, drop=0.6):
    t = tt(d)
    return fades(np.sin(phase(f * (1 + drop * np.exp(-t / 0.03)))) * np.exp(-t / tau), 0.001, 0.05)


def knock(r, f=210.0, a=1.0):
    y = modal(0.32, [(f, 1.0, 0.05), (f * 2.3, 0.6, 0.035), (f * 4.1, 0.3, 0.02)], r)
    t = tt(0.32)
    return fades((y + bp(r.standard_normal(len(t)), 300, 3500, 1) * np.exp(-t / 0.006)) * a, 0.0005, 0.05)


def ice_clink(r, a=1.0, f=None):
    f = f or r.uniform(1500, 3400)
    return fades(modal(0.35, [(f, 1.0, 0.07), (f * 1.47, 0.6, 0.05), (f * 2.9, 0.35, 0.025)], r) * a, 0.0003, 0.05)


def shatter(r, d=0.7, n=46):
    y = np.zeros(ns(d))
    for _ in range(n):
        t0 = r.uniform(0, d * 0.45) ** 1.4
        c = ice_clink(r, r.uniform(0.2, 1.0), r.uniform(2200, 7500))
        i = ns(t0); m = min(len(c), len(y) - i)
        if m > 0:
            y[i:i + m] += c[:m]
    nz = hp(r.standard_normal(len(y)), 2500) * np.exp(-tt(d) / 0.08) * 1.5
    return fades(y + nz, 0.0, 0.1)


def eep(f0=700, f1=1500, d=0.22):
    t = tt(d)
    f = f0 + (f1 - f0) * (t / d) ** 0.6
    return fades((np.sin(phase(f)) + 0.25 * np.sin(phase(2 * f))) * np.sin(np.pi * t / d) ** 0.7, 0.003, 0.02)


def boing(f=190, d=0.45, depth=0.55, rate=13):
    t = tt(d)
    fr = f * (1 + depth * np.exp(-t / 0.16) * np.sin(TAU * rate * t)) * (1 + 0.7 * (t / d))
    return fades((np.sin(phase(fr)) + 0.3 * np.sin(phase(2 * fr))) * np.exp(-t / 0.2), 0.002, 0.04)


def rustle(r, d=0.6, lo=1500, hi=7000):
    n = ns(d)
    g = np.maximum(smooth_noise(n, r, 18), 0) ** 2 + 0.15
    return fades(bp(r.standard_normal(n), lo, hi, 1) * g * np.sin(np.pi * np.linspace(0, 1, n)) ** 0.6, 0.01, 0.08)


def sizzle(r, d=1.2):
    n = ns(d)
    return fades(hp(r.standard_normal(n), 4200) * (0.4 + 0.6 * np.maximum(smooth_noise(n, r, 25), 0)) * np.linspace(1, 0.2, n), 0.08, 0.3)


def saw_stroke(r, d=0.22, up=True):
    n = ns(d)
    u = np.linspace(0, 1, n)
    teeth = 0.55 + 0.45 * np.sign(np.sin(phase(np.linspace(70, 120, n) if up else np.linspace(120, 70, n))))
    y = bp(r.standard_normal(n), 900 if up else 600, 5200 if up else 3800, 1) * teeth * np.sin(np.pi * u) ** 0.8
    return fades(y, 0.004, 0.02)


def horn_ship(r, d=1.1):
    return fades(brass(m2f(38), d, 0.55, r, 'soft', rel=0.35) + 0.8 * brass(m2f(45), d, 0.5, r, 'soft', rel=0.35), 0.06, 0.2)


def riser(r, d=1.2):
    n = ns(d)
    u = np.linspace(0, 1, n)
    y = G.whoosh(d, r, peak=d * 0.97, f_lo=200, f_hi=5200, tail=0.03, air=0.4)
    y = y[:n] if y.ndim == 1 else y[:, :n]
    tone = np.sin(phase(180 * 2 ** (u * 2.0))) * u ** 2 * 0.12
    return fades(y + tone[:y.shape[-1]], 0.02, 0.01)


# ================================================================ voice
import soundfile as sf
raw, sr = sf.read(HERE + '/../voice/voice.wav')
assert sr == SR
voice = np.zeros(N); voice[:min(N, len(raw))] = raw[:N]
voice = shelf(hp(voice, 70), 2400, 2.5)
voice = st(voice)
voice = voice * dbg(-15.0 - integrated(voice))

# ================================================================ effects
sfx = np.zeros((2, N))
CUES = []


def cue(t, name, x, lufs, p=0.0):
    """place x so its loudest 400 ms sits at `lufs`"""
    x = pan(x, p) if np.ndim(x) == 1 else st(x)
    m = momentary_max(np.pad(x, ((0, 0), (0, ns(0.4)))))
    place(sfx, x * dbg(lufs - m), max(t, 0.0))
    CUES.append((round(t, 2), name, lufs))


def bed(t0, t1, name, x, lufs, fi=0.25, fo=0.35):
    x = st(x)[:, :ns(t1 - t0)]
    x = fades(x, fi, fo)
    place(sfx, x * dbg(lufs - integrated(x)), t0)
    CUES.append((t0, 'bed: ' + name, lufs))


# ================================================================ EPISODE: effects
# One cue per visible event, timed from the words: w(line, word). Loudness is the cue's loudest 400 ms in LUFS
# (hook hits about -13, ordinary foley -18 to -24, beds about -30 to -34). The ice-ship episode used 243 cues
# in 58 s; episodes/ice_ship/audio/mix.py in the project is the worked example.
w = T
HOLDS = []  # [(t0, t1, dB)] stretches where music and effects drop further (a quiet, serious moment)
bed(0.0, DUR, 'air', G.breeze(DUR + 0.2, rr(), 1.0, 0.35, 1100), -32, 0.02, 0.2)
cue(0.00, 'hook boom', thump(48, 1.1, 0.32), -13)
cue(0.00, 'hook bell', glock(m2f(86), 0.9, rr(), 1.6), -17, 0.2)
cue(0.35, 'ring', ice_clink(rr(), 1.0), -19, -0.2)

# ================================================================ score kit
mus = np.zeros((2, N))


def P(x, t, p=0.0, g=1.0):
    place(mus, (pan(np.asarray(x), p) if np.ndim(x) == 1 else st(x)) * g, t)


BEAT = 60 / 112


def ostinato(t0, t1, notes, step=BEAT / 2, vel=0.5, inst=pluck, dur=0.5, p=0.0):
    k, t = 0, t0
    while t < t1 - 0.05:
        m = notes[k % len(notes)]
        if m:
            acc = 1.0 if k % 4 == 0 else 0.72
            P(inst(m2f(m), vel * acc, rr(), dur), t, p + 0.25 * (-1) ** k)
        k += 1; t += step


def chord(t0, t1, ms, vel=0.4, att=0.3, rel=0.5, warm=900, g=1.0):
    P(pad([m2f(m) for m in ms], t1 - t0, vel, rr(), att, rel, warm), t0, 0, g)


def bass(t0, t1, m, every=BEAT, vel=0.7):
    t = t0
    while t < t1 - 0.1:
        P(pluck(m2f(m), vel, rr(), 0.7, 0.35), t); t += every


# ================================================================ EPISODE: score
# One musical idea per world, changing on the word that changes the story. End on a chord that makes frame 0's
# first note sound like the answer, so the loop is heard as well as seen.
chord(0.0, DUR - 0.05, [38, 50, 57, 62, 65], 0.42, 0.02, 0.3, 800)
ostinato(0.0, DUR - 0.1, [74, 81, 77, 81], BEAT / 2, 0.45, musicbox, 1.0)
bass(0.5, DUR - 0.2, 38)

mus = hp(mus, 35)
mus = mus + 0.22 * convolve_st(mus, make_ir(1.5, 7))
sfx_wet = sfx + 0.10 * convolve_st(sfx, make_ir(0.9, 9))
quiet = np.ones(N)
for t0, t1, db in HOLDS:
    quiet[ns(t0):ns(t1)] = dbg(db)
quiet = ndimage.uniform_filter1d(quiet, ns(0.5))


# ================================================================ mix
def activity(x):
    e = np.sqrt(np.maximum(ndimage.uniform_filter1d((x ** 2).mean(0), ns(0.03)), 0))
    a = np.clip((20 * np.log10(e + 1e-9) + 45) / 12, 0, 1)
    a = ndimage.maximum_filter1d(a, ns(0.08))
    return ndimage.uniform_filter1d(a, ns(0.12))


act = activity(voice)
vL = integrated(voice)
mus *= dbg((vL - 9.5) - integrated(mus))
sfx_wet *= dbg((vL - 9.0) - integrated(sfx_wet))
mduck = dbg(-3.5 * act)
sduck = dbg(-2.0 * act)
mus_o = mus * mduck
sfx_o = sfx_wet * sduck
# beds sit about 9-10 LU under the voice as heard (user rule for Shorts: effects and music loud)
mus_o *= dbg((vL - 9.8) - integrated(mus_o)) * quiet
sfx_o *= dbg((vL - 9.4) - integrated(sfx_o)) * quiet


def band(x):
    return signal.sosfilt(signal.butter(2, [200, 5000], 'bandpass', fs=SR, output='sos'), x, axis=-1)


# keep every spoken word clear: pull both beds down where a word has less than 6 dB in the speech band
bv, bb = band(voice), band(mus_o + sfx_o)
ride = np.ones(N)
for wd in WORDS:
    i, j = ns(wd['s']), min(ns(max(wd['e'], wd['s'] + 0.12)), N)
    m = 10 * np.log10(((bv[:, i:j] ** 2).mean() + 1e-12) / ((bb[:, i:j] ** 2).mean() + 1e-12))
    if m < 7.0:
        ride[max(i - ns(0.03), 0):min(j + ns(0.03), N)] = np.minimum(ride[max(i - ns(0.03), 0):min(j + ns(0.03), N)], dbg(max(m - 7.0, -10.0)))
ride = ndimage.uniform_filter1d(ride, ns(0.05))
mus_o *= ride; sfx_o *= ride


def limiter(x, ceil_db=-1.6, look=0.003, rel=0.08):
    c = dbg(ceil_db); n = x.shape[1]
    up = np.abs(signal.resample_poly(x, 4, 1, axis=-1)).max(0)
    pk = np.pad(up, (0, max(0, 4 * n - len(up))))[:4 * n].reshape(n, 4).max(1)
    gr = np.minimum(1.0, c / np.maximum(pk, 1e-12)); La = max(1, ns(look))
    g1 = ndimage.minimum_filter1d(gr, 2 * La + 1, mode='nearest'); g = 1.0; kr = 1 - np.exp(-1 / (rel * SR))
    out = np.empty(n)
    for k in range(n):
        g = min(g1[k], g + (1 - g) * kr); out[k] = g
    return np.minimum(ndimage.uniform_filter1d(out, 2 * La + 1, mode='nearest'), 1.0)


raw_mix = voice + mus_o + sfx_o
gain = dbg(-14.0 - integrated(raw_mix))
for _ in range(3):
    gl = limiter(raw_mix * gain)
    mix = raw_mix * gain * gl[None, :]
    gain *= dbg(-14.0 - integrated(mix))
gl = limiter(raw_mix * gain); mix = raw_mix * gain * gl[None, :]
write_wav(HERE + '/mix.wav', mix)
for n_, x in (('voice', voice), ('music', mus_o), ('sfx', sfx_o)):
    write_wav(HERE + f'/stem_{n_}.wav', x * gain * gl[None, :])
bv, bm = band(voice), band(mus_o + sfx_o)
mg = []
for wd in WORDS:
    i, j = ns(wd['s']), min(ns(max(wd['e'], wd['s'] + 0.12)), N)
    mg.append((10 * np.log10(((bv[:, i:j] ** 2).mean() + 1e-12) / ((bm[:, i:j] ** 2).mean() + 1e-12)), wd['w'], wd['s']))
stats = dict(integrated=round(integrated(mix), 2), true_peak=round(true_peak(mix), 2), lra=round(lra(mix), 2),
             voice_over_music=round(integrated(voice) - integrated(mus_o), 1), voice_over_sfx=round(integrated(voice) - integrated(sfx_o), 1),
             word_margin_min=round(min(m[0] for m in mg), 1), word_margin_median=round(float(np.median([m[0] for m in mg])), 1),
             worst_words=[(w_, round(s_, 2), round(m_, 1)) for m_, w_, s_ in sorted(mg)[:5]],
             max_limiter_gr=round(float(-20 * np.log10(gl.min())), 1), seconds=round(mix.shape[1] / SR, 3), cues=len(CUES))
json.dump(stats, open(HERE + '/mix_stats.json', 'w'), indent=1)
print(json.dumps(stats))
