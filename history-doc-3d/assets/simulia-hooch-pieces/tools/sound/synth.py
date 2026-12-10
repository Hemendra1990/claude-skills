#!/usr/bin/env python3
"""synth.py: deterministic local sound for the Simulia film (numpy/scipy only, history-doc-long dsp kit).
Music cues (tense_pulse, tanpura_warm, dread_heartbeat, ward_drone, steady_pulse), card/turn stings (impact_low, riser_card,
heartbeat_thump), small foley (pin ticks, lamp ping, glass clink, torch click, dtmf, tape rip, bulb buzz, clock ticks,
ward ECG bed) and siren Doppler passes made from the project's own siren wav. Writes to voice/sfx/. No network, no key.
usage: synth.py [name ...]   (no args = all)"""
import os, sys
import numpy as np
from scipy import signal
sys.path.insert(0, os.path.expanduser("~/.claude/skills/history-doc-long/scripts"))
import dsp
from dsp import SR, ns, tt, rng, lp, hp, bp, st

P = "/Volumes/Learning/KevitChannel2DAnimation/Projects/simulia-hooch"
OUT = os.path.join(P, "voice", "sfx")
OUTS = {}


def save(name, x, peak=0.89):
    x = st(x)
    pk = np.abs(x).max() + 1e-12
    x = x * min(1.0, peak / pk) if pk > peak else x
    dsp.write_wav(os.path.join(OUT, name + ".wav"), x, 24)
    print(f"  {name}: {x.shape[1] / SR:.1f}s peak {20 * np.log10(np.abs(x).max()):.1f} dB")


def reverb(x, rt60, mix=0.25, seed=3, hf=1.2):
    ir = dsp.make_ir(rt60, seed, hf=hf)
    wet = dsp.convolve_st(x if x.ndim == 1 else x, ir)
    return st(x) * (1 - mix) + wet * mix


def fm(f, n):  # constant freq phase
    return np.sin(dsp.TAU * f * np.arange(n) / SR)


# ------------------------------------------------------------------ building blocks
def thump(f0=95.0, f1=42.0, dur=0.32, tau=0.09, click=0.25, r=None):
    n = ns(dur)
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t / 0.035)
    y = np.sin(dsp.phase(f)) * np.exp(-t / tau)
    if click:
        nz = (r or rng(1)).standard_normal(n) * np.exp(-t / 0.006)
        y += click * lp(nz, 500, 2)
    return dsp.fades(y, 0.002, 0.03)


def soft_saw(f, n, harm=10, detune=(1.0, 1.004)):
    t = np.arange(n) / SR
    y = np.zeros(n)
    for d in detune:
        for k in range(1, harm + 1):
            y += np.sin(dsp.TAU * f * d * k * t + k) / k
    return y / len(detune)


def ks_string(f, dur, decay=0.996, r=None):
    """Karplus-Strong plucked string as an IIR comb (works for any f); returns mono"""
    N = int(round(SR / f))
    n = ns(dur)
    r = r or rng(5)
    exc = np.zeros(n)
    exc[:N] = r.uniform(-1, 1, N)
    exc[:N] = lp(exc[:N], 4500, 1)
    a = np.zeros(N + 2)
    a[0] = 1.0
    a[N] -= decay * 0.5
    a[N + 1] -= decay * 0.5
    return signal.lfilter([1.0], a, exc)


def place_mono(buf, x, t, g=1.0):
    i = ns(t)
    a, b = max(0, i), min(len(buf), i + len(x))
    if b > a:
        buf[a:b] += g * x[a - i: b - i]


# ------------------------------------------------------------------ MUSIC
def music_tense_pulse():
    """hook: low drone + 100 bpm sub pulse + ticks + sparse metallic ping. Loop length aligned to the beat (2 s crossfade)."""
    r = rng(11)
    beat = 0.6
    nb = 48
    L = 2.0 + nb * beat
    n = ns(L)
    t = np.arange(n) / SR
    # drone D2 + minor-second colour that drifts in slowly
    drone = soft_saw(73.4, n, 8) * 0.55
    drone = lp(drone, 260 + 120 * (0.5 + 0.5 * np.sin(dsp.TAU * t / 13)), 2) if False else lp(drone, 320, 2)
    col = fm(77.8, n) * (0.22 + 0.2 * np.sin(dsp.TAU * t / 17) ** 2) + fm(110.0, n) * 0.18
    pad = drone + col
    # mid-range body so the cue survives laptop / phone speakers: a dark D3-A3 saw pad that breathes with every beat
    beat_env = 0.55 + 0.45 * np.exp(-((t % beat) / 0.22))
    mid = lp(soft_saw(146.8, n, 7) + 0.6 * soft_saw(220.0, n, 6), 1100, 2) * beat_env
    pad = pad + mid * 0.5
    pul = np.zeros(n)
    tk = np.zeros(n)
    th = thump(100, 44, 0.34, 0.1, 0.2, r)
    for b in range(nb + 4):
        tb = b * beat
        place_mono(pul, th, tb, 1.0 if b % 4 else 1.25)
        # tick on the off-beat 8th: very soft filtered noise
        nz = hp(r.standard_normal(ns(0.03)), 5000, 2) * np.exp(-np.arange(ns(0.03)) / SR / 0.006)
        place_mono(tk, nz, tb + beat * 0.5, 0.16)
        if b % 2 == 0:
            place_mono(tk, nz, tb + beat * 0.75, 0.05)
    ping = np.zeros(n)
    pg = dsp.modal(2.2, [(1245, 0.5, 0.9), (1860, 0.22, 0.5), (3010, 0.12, 0.3), (460, 0.4, 1.2)], r)
    for b in range(2, nb, 8):
        place_mono(ping, pg, b * beat, 0.07)
    x = reverb(st(pad * 0.5 + ping), 2.2, 0.35)
    x += st(pul * 0.9 + tk)
    x = dsp.widen(x[0], r, 9, 0.5) * 0.5 + x * 0.5
    x *= 0.55
    save("music_tense_pulse", x)


def music_tanpura_warm():
    """village backstory: tanpura cycle (Pa Sa Sa Sa-low) on C, a soft Sa-Pa pad, gentle reverb. 4.2 s cycle x 8."""
    r = rng(21)
    cyc = 4.2
    nc = 8
    L = 2.0 + nc * cyc
    n = ns(L)
    t = np.arange(n) / SR
    Sa = 130.81
    strings = [Sa * 0.75, Sa * 2, Sa * 2, Sa]   # Pa(low), Sa', Sa', Sa
    gaps = [0.0, 0.95, 1.9, 2.85]
    buf = np.zeros(n)
    for c in range(nc + 1):
        for k, (f, g) in enumerate(zip(strings, gaps)):
            s = ks_string(f * (1 + 0.0004 * ((c + k) % 3 - 1)), 6.5, 0.9978, r)
            s = s / (np.abs(s).max() + 1e-9)
            # jivari-ish brightness: a touch of 3rd/5th-harmonic emphasis via soft clip
            s = np.tanh(2.2 * s) * 0.6
            place_mono(buf, s, c * cyc + g, 0.8 if k else 1.0)
    buf = lp(buf, 3600, 1)
    pad = (fm(Sa, n) * 0.5 + fm(Sa * 1.5, n) * 0.32 + fm(Sa * 2, n) * 0.26 + fm(Sa * 3, n) * 0.07)
    pad *= 0.55 + 0.45 * np.sin(dsp.TAU * t / 9.0 + 1.0) ** 2
    pad = lp(pad, 900, 2)
    x = reverb(buf, 2.0, 0.28) * 1.0 + st(pad) * 0.28
    x = dsp.widen(x[0], r, 12, 0.5) * 0.4 + x * 0.6
    save("music_tanpura_warm", x * 0.8)


def music_dread_heartbeat():
    """S205: slow heartbeat (lub-dub every 1.0714 s = 56 bpm), low drone, faint high tone that swells."""
    r = rng(31)
    per = 60.0 / 56.0
    nb = 28
    L = 2.0 + nb * per
    n = ns(L)
    t = np.arange(n) / SR
    drone = lp(soft_saw(49.0, n, 8), 200, 2) * 0.7 + fm(51.9, n) * 0.18 * (0.4 + 0.6 * np.sin(dsp.TAU * t / 11) ** 2)
    hb = np.zeros(n)
    lub = thump(78, 38, 0.30, 0.085, 0.18, r)
    dub = thump(70, 36, 0.26, 0.07, 0.12, r)
    for b in range(nb + 3):
        place_mono(hb, lub, b * per, 1.0)
        place_mono(hb, dub, b * per + 0.27, 0.62)
    mid = lp(soft_saw(146.8, n, 6) + 0.8 * soft_saw(174.6, n, 6), 800, 2) * (0.35 + 0.65 * np.sin(dsp.TAU * t / 9.0) ** 2)
    drone = drone + mid * 0.45
    hi = fm(3150, n) * 0.012 * (0.2 + 0.8 * np.sin(dsp.TAU * t / 8.5 + 0.5) ** 2)
    hi += fm(3190, n) * 0.008 * (0.2 + 0.8 * np.sin(dsp.TAU * t / 6.1) ** 2)
    x = reverb(st(drone * 0.6 + hi), 2.4, 0.3, 7) + st(hb * 0.95)
    x = dsp.widen(x[0], r, 8, 0.4) * 0.4 + x * 0.6
    save("music_dread_heartbeat", x * 0.6)


def music_ward_drone():
    """ward: almost nothing: very low A pad that breathes, a low soft bell tone every ~11 s"""
    r = rng(41)
    L = 32.0
    n = ns(L)
    t = np.arange(n) / SR
    env = 0.35 + 0.65 * np.sin(dsp.TAU * t / 10.0 - 1.2) ** 2
    pad = (fm(55.0, n) * 0.6 + fm(110.0, n) * 0.25 + fm(82.4, n) * 0.35 + fm(164.8, n) * 0.08) * env
    chord = (fm(220.0, n) + 0.7 * fm(261.6, n) + 0.8 * fm(329.6, n) + 0.25 * fm(440.0, n)) * (0.2 + 0.8 * np.sin(dsp.TAU * t / 13.0 + 0.4) ** 2)
    pad = pad + chord * 0.22
    bell = np.zeros(n)
    bt = dsp.modal(6.0, [(220.0, 0.5, 2.2), (440.0, 0.12, 1.4), (661.0, 0.06, 0.9)], r)
    for k in range(1, 3):
        place_mono(bell, bt, k * 11.0 + 2.0, 0.28)
    x = reverb(st(pad * 0.55 + bell), 3.0, 0.4, 9)
    save("music_ward_drone", x * 0.6)


def music_steady_pulse():
    """act 4 build: warm pad Am-F-C-G, soft arpeggio plucks, sub pulse at 84 bpm, crescendo over 48 s (hope arriving)"""
    r = rng(51)
    bpm = 84.0
    beat = 60.0 / bpm
    L = 48.0
    n = ns(L)
    t = np.arange(n) / SR
    chords = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (261.6, 329.6, 392.0), (196.0, 246.9, 293.7)]
    bar = 4 * beat
    pad = np.zeros(n)
    arp = np.zeros(n)
    pl = None
    nbar = int(L / bar) + 1
    for b in range(nbar):
        ch = chords[b % 4]
        t0 = b * bar
        i0 = ns(t0)
        seg = ns(bar + 0.8)
        tt_ = np.arange(seg) / SR
        env = np.minimum(1, tt_ / 0.6) * np.minimum(1, (bar + 0.8 - tt_) / 0.8)
        y = np.zeros(seg)
        for f in ch:
            y += (np.sin(dsp.TAU * f * tt_) + 0.35 * np.sin(dsp.TAU * f * 2 * 1.002 * tt_) + 0.12 * np.sin(dsp.TAU * f * 3 * tt_))
        y *= env
        a_, b_ = i0, min(n, i0 + seg)
        pad[a_:b_] += y[: b_ - a_] * 0.18
        for k in range(8):                       # 8th-note arpeggio, kalimba-like plucks
            f = ch[[0, 1, 2, 1, 2, 1, 0, 1][k]] * 2
            pl = dsp.modal(1.2, [(f, 0.5, 0.45), (f * 2.76, 0.12, 0.18), (f * 5.4, 0.05, 0.08)], r)
            place_mono(arp, pl, t0 + k * beat * 0.5, 0.35 if k % 2 == 0 else 0.22)
    sub = np.zeros(n)
    th = thump(90, 46, 0.3, 0.09, 0.1, r)
    for b in range(int(L / beat) + 1):
        place_mono(sub, th, b * beat, 0.55 if b % 4 == 0 else 0.4)
    ramp = np.interp(t, [0, 6, 30, 48], [0.35, 0.5, 0.9, 1.0])
    x = reverb(st(pad + arp * 0.9), 1.8, 0.3, 4) * ramp + st(sub) * ramp * 0.7
    x = lp(x, 6500, 1)
    save("music_steady_pulse", x * 0.55)


# ------------------------------------------------------------------ STINGS
def sfx_impact_low():
    r = rng(61)
    n = ns(3.2)
    t = np.arange(n) / SR
    f = 34 + 55 * np.exp(-t / 0.12)
    boom = np.sin(dsp.phase(f)) * np.exp(-t / 0.9)
    body = lp(r.standard_normal(n), 220, 2) * np.exp(-t / 0.28) * 0.5
    crack = hp(r.standard_normal(n), 1800, 2) * np.exp(-t / 0.02) * 0.25
    y = boom + body + crack
    y = reverb(y, 2.4, 0.35, 12)
    y = dsp.fades(y, 0.001, 0.5)
    save("sting_impact_low", y)


def sfx_riser(dur=1.6, name="sting_riser_card"):
    r = rng(62)
    n = ns(dur)
    t = np.arange(n) / SR
    nz = r.standard_normal(n)
    def gain(T, F):
        fc = 250 * (5500 / 250) ** np.clip(T / dur, 0, 1)
        z = np.log(np.maximum(F[:, None], 20) / fc[None, :]) / 0.45
        return np.exp(-0.5 * z ** 2)
    out = dsp.shape(nz, gain, 1024, 256)
    out = out / (np.std(out) + 1e-9)
    g = (t / dur) ** 2.2
    sw = np.sin(dsp.phase(110 * (900 / 110) ** (t / dur))) * 0.35
    y = (out * 0.6 + sw) * g
    y = dsp.fades(y, 0.02, 0.03)
    save(name, y)


def sfx_heartbeat_thump():
    r = rng(63)
    n = ns(1.0)
    y = np.zeros(n)
    place_mono(y, thump(80, 38, 0.3, 0.09, 0.15, r), 0.0, 1.0)
    place_mono(y, thump(72, 36, 0.28, 0.08, 0.1, r), 0.3, 0.65)
    save("sting_heartbeat", reverb(y, 1.2, 0.2, 14))


def sfx_swell_down(dur=2.2, name="sting_swell_down"):
    """low noise swell that falls away: used on time jumps (S001 shot 2, blur)"""
    r = rng(64)
    n = ns(dur)
    t = np.arange(n) / SR
    nz = lp(r.standard_normal(n), 700, 2)
    env = np.sin(np.pi * np.minimum(1, t / dur * 1.0)) ** 2 * np.exp(-t / dur * 1.2)
    y = nz * env * 0.8 + np.sin(dsp.phase(90 * np.exp(-t / dur * 0.8))) * env * 0.5
    save(name, dsp.fades(y, 0.05, 0.4))


# ------------------------------------------------------------------ FOLEY
def sfx_pin_ticks():
    r = rng(71)
    for tag, f in (("a", 2300), ("b", 2750), ("c", 1900)):
        y = dsp.modal(0.18, [(f, 0.7, 0.012), (f * 1.62, 0.3, 0.008), (f * 2.4, 0.12, 0.005)], r)
        y += 0.35 * hp(r.standard_normal(ns(0.18)), 3000, 2) * np.exp(-tt(0.18) / 0.002)
        y += 0.5 * np.sin(dsp.TAU * 180 * tt(0.18)) * np.exp(-tt(0.18) / 0.015)
        save("pin_tick_" + tag, dsp.fades(y, 0.0005, 0.02))


def sfx_lamp_ping():
    r = rng(72)
    f = 1568.0
    y = dsp.modal(1.4, [(f, 0.6, 0.45), (f * 2.0, 0.25, 0.3), (f * 3.01, 0.1, 0.2), (f * 0.5, 0.15, 0.6)], r)
    save("lamp_ping", reverb(dsp.fades(y, 0.002, 0.2), 1.3, 0.3, 5))


def sfx_glass_clink():
    r = rng(73)
    y = dsp.modal(0.9, [(3480, 0.5, 0.11), (5310, 0.3, 0.07), (7020, 0.18, 0.05), (2450, 0.18, 0.09)], r)
    y += 0.2 * hp(r.standard_normal(ns(0.9)), 4000, 2) * np.exp(-tt(0.9) / 0.003)
    save("glass_clink", dsp.fades(y, 0.0005, 0.05))


def sfx_torch_click():
    r = rng(74)
    n = ns(0.12)
    y = bp(r.standard_normal(n), 1800, 4500, 2) * np.exp(-tt(0.12) / 0.006) + 0.5 * np.sin(dsp.TAU * 160 * tt(0.12)) * np.exp(-tt(0.12) / 0.012)
    z = np.zeros(ns(0.4))
    z[: n] = y
    place_mono(z, y * 0.6, 0.11)
    save("torch_click", z)


def sfx_ecg_beep(name="ecg_beep"):
    n = ns(0.12)
    t = np.arange(n) / SR
    y = np.sin(dsp.TAU * 1000 * t) * np.minimum(1, t / 0.004) * np.minimum(1, (0.12 - t) / 0.02)
    save(name, y)


def sfx_dtmf():
    """1800-345-6713, thumb keying: ~0.12 s tones with uneven 0.1-0.24 s gaps"""
    tones = {"1": (697, 1209), "2": (697, 1336), "3": (697, 1477), "4": (770, 1209), "5": (770, 1336), "6": (770, 1477),
             "7": (852, 1209), "8": (852, 1336), "9": (852, 1477), "0": (941, 1336)}
    r = rng(75)
    digits = "18003456713"
    buf = np.zeros(ns(0.4 * len(digits) + 0.6))
    t0 = 0.05
    for d in digits:
        lo, hi = tones[d]
        n = ns(0.12)
        t = np.arange(n) / SR
        y = (np.sin(dsp.TAU * lo * t) + np.sin(dsp.TAU * hi * t)) * 0.5 * np.minimum(1, t / 0.003) * np.minimum(1, (0.12 - t) / 0.01)
        place_mono(buf, y, t0)
        t0 += 0.12 + r.uniform(0.12, 0.26)
    buf = buf[: ns(t0 + 0.3)]
    save("dtmf_helpline", lp(buf, 3800, 1) * 0.8)


def sfx_tape_rip():
    r = rng(76)
    n = ns(0.5)
    t = np.arange(n) / SR
    nz = hp(r.standard_normal(n), 900, 2)
    am = 0.55 + 0.45 * np.sign(np.sin(dsp.TAU * 70 * t + 6 * np.sin(dsp.TAU * 9 * t)))
    y = nz * am * np.minimum(1, t / 0.03) * np.minimum(1, (0.5 - t) / 0.08)
    save("tape_rip", y * 0.8)


def sfx_bulb_buzz():
    r = rng(77)
    n = ns(4.0)
    t = np.arange(n) / SR
    y = fm(100, n) * 0.5 + fm(200, n) * 0.18 + fm(300, n) * 0.12 + fm(500, n) * 0.04
    y += 0.05 * hp(r.standard_normal(n), 3000, 2) * (r.random(n) > 0.9993) * 8
    y *= 0.8 + 0.2 * np.sin(dsp.TAU * 0.7 * t)
    save("bulb_buzz", dsp.fades(y, 0.6, 0.8) * 0.5)


def sfx_clock_hours():
    """ticks accelerate: 'hours pass' on the shadow shot"""
    r = rng(78)
    dur = 2.6
    buf = np.zeros(ns(dur + 0.2))
    t0 = 0.0
    k = 0
    tick = dsp.modal(0.1, [(1500, 0.6, 0.01), (2900, 0.3, 0.006), (700, 0.3, 0.012)], r)
    while t0 < dur:
        place_mono(buf, tick, t0, 0.7 + 0.3 * (k % 2))
        t0 += 0.5 * (0.30 ** (t0 / dur)) + 0.06
        k += 1
    save("clock_hours", dsp.fades(buf, 0.002, 0.2))


def sfx_phone_ring_far():
    r = rng(79)
    n = ns(4.2)
    t = np.arange(n) / SR
    ring = (fm(440, n) + fm(480, n)) * 0.5 * (0.6 + 0.4 * np.sign(np.sin(dsp.TAU * 25 * t)))
    g = ((t % 2.0) < 0.9).astype(float)
    g = dsp.fades(g, 0.0, 0.0) if False else g
    y = ring * signal.sosfilt(signal.butter(2, 30, fs=SR, output="sos"), g)
    y = lp(y, 1600, 2)
    y = reverb(y, 1.1, 0.5, 6)
    save("phone_ring_far", y * 0.6)


def sfx_can_clank():
    r = rng(80)
    y = dsp.modal(0.7, [(820, 0.5, 0.12), (1730, 0.35, 0.08), (2790, 0.2, 0.05), (410, 0.25, 0.15)], r)
    y += 0.4 * hp(r.standard_normal(ns(0.7)), 1500, 2) * np.exp(-tt(0.7) / 0.004)
    save("can_clank", dsp.fades(y, 0.0005, 0.05))


def sfx_lamp_on():
    r = rng(81)
    n = ns(1.6)
    t = np.arange(n) / SR
    hum = (fm(100, n) * 0.4 + fm(200, n) * 0.1) * np.minimum(1, t / 0.15) * np.exp(-t / 1.2)
    flick = (r.random(n) > 0.9996) * hp(r.standard_normal(n), 2000, 2) * 3
    click = np.zeros(n)
    c = bp(r.standard_normal(ns(0.04)), 1500, 4500, 2) * np.exp(-tt(0.04) / 0.005)
    click[: len(c)] = c * 0.6
    save("lamp_on", dsp.fades(hum * 0.5 + flick * 0.05 + click, 0.0, 0.3))


def sfx_plate_flip():
    r = rng(82)
    for tag, f in (("a", 900), ("b", 1100)):
        y = dsp.modal(0.15, [(f, 0.6, 0.015), (f * 1.9, 0.3, 0.01), (f * 3.1, 0.12, 0.006)], r)
        y += 0.4 * bp(r.standard_normal(ns(0.15)), 1500, 5000, 2) * np.exp(-tt(0.15) / 0.004)
        save("plate_flip_" + tag, dsp.fades(y, 0.0005, 0.02))


def sfx_sheet_lay():
    r = rng(83)
    n = ns(0.3)
    t = np.arange(n) / SR
    y = bp(r.standard_normal(n), 1200, 6000, 1) * np.exp(-t / 0.05) * np.minimum(1, t / 0.004)
    y += 0.4 * lp(r.standard_normal(n), 300, 2) * np.exp(-t / 0.02)
    save("sheet_lay", y)


def sfx_newspaper_tap():
    r = rng(84)
    n = ns(0.3)
    t = np.arange(n) / SR
    y = bp(r.standard_normal(n), 400, 3500, 2) * np.exp(-t / 0.03) + 0.6 * np.sin(dsp.TAU * 140 * t) * np.exp(-t / 0.03)
    save("newspaper_tap", y)


def sfx_cloth_rustle():
    r = rng(85)
    n = ns(1.4)
    t = np.arange(n) / SR
    nz = bp(r.standard_normal(n), 600, 6000, 1)
    am = np.abs(dsp.smooth_noise(n, r, 9, 100)) ** 1.2
    y = nz * am * np.minimum(1, t / 0.08) * np.minimum(1, (1.4 - t) / 0.3)
    save("cloth_rustle", y)


def sfx_drip():
    r = rng(86)
    n = ns(0.5)
    t = np.arange(n) / SR
    f = 900 + 1500 * (1 - np.exp(-t / 0.012))
    y = np.sin(dsp.phase(f)) * np.exp(-t / 0.05) * np.minimum(1, t / 0.001)
    save("drip_plink", reverb(y, 0.8, 0.25, 8) * 0.6)


def sfx_steps_dust():
    """soft footstep on dirt (single), used by the doctor/ward steps if needed"""
    pass


# ------------------------------------------------------------------ BEDS built from generated material
def load_gen(name):
    y, sr = dsp.read_wav(os.path.join(OUT, name + ".wav")) if False else (None, None)
    import soundfile as sf
    y, sr = sf.read(os.path.join(OUT, name + ".wav"), always_2d=True)
    return y.T


def bed_ward_ecg():
    """generated ward room tone + ECG monitor beeps (65 bpm, loop-aligned) + IV drip + faint monitor hum. 20.4 s = 2 + 20 beats."""
    base = load_gen("amb_ward")
    per = 0.92
    L = 2.0 + 20 * per
    n = ns(L)
    base = base[:, :n]
    if base.shape[1] < n:
        base = np.pad(base, ((0, 0), (0, n - base.shape[1])))
    base = base / (np.sqrt(np.mean(base ** 2)) + 1e-9)       # unit RMS
    beep = np.sin(dsp.TAU * 980 * tt(0.11)) * np.minimum(1, tt(0.11) / 0.004) * np.minimum(1, (0.11 - tt(0.11)) / 0.03)
    beeps = np.zeros(n)
    for k in range(-1, 24):
        place_mono(beeps, beep, 0.35 + k * per, 1.0)
    drip = np.sin(dsp.phase(900 + 1500 * (1 - np.exp(-tt(0.5) / 0.012)))) * np.exp(-tt(0.5) / 0.05)
    drips = np.zeros(n)
    for k in range(-1, 10):
        place_mono(drips, drip, 0.9 + k * per * 2.5, 1.0)
    drips = reverb(drips, 0.7, 0.3, 8)[0]
    hum = fm(120, n) * 0.04 + fm(240, n) * 0.015
    x = base * 1.0 + st(beeps * 3.4 + drips * 1.8 + hum)
    save("amb_ward_ecg", x * 0.2)


def trim_fade(src, dst, t0, dur, fin=0.5, fout=0.6, gain=1.0):
    y = load_gen(src)
    a = ns(t0)
    z = y[:, a:a + ns(dur)] * gain
    z = dsp.fades(z, fin, fout)
    save(dst, z)


def ins_beds():
    trim_fade("amb_field_day", "ins_field_day", 4.0, 5.0)
    trim_fade("amb_office", "ins_office", 3.0, 6.5)
    trim_fade("amb_village_night", "ins_village_night", 5.0, 6.5)
    trim_fade("amb_village_morning", "ins_village_morning", 5.0, 6.0)
    trim_fade("amb_forest_night", "ins_forest_night", 6.0, 6.0)
    # blurred-vision bed: dusk bed low-passed and gently chorused, with a faint sub swell
    y = load_gen("amb_village_dusk")[:, ns(3.0): ns(6.4)]
    r = rng(90)
    yl = lp(y, 1300, 3)
    d1 = np.roll(yl, ns(0.021), axis=1)
    d2 = np.roll(yl, ns(0.037), axis=1)
    yb = (yl + 0.6 * d1 + 0.5 * d2) / 2.0
    n = yb.shape[1]
    t = np.arange(n) / SR
    yb = yb / (np.abs(yb).max() + 1e-9) * 0.8 + st(fm(60, n) * 0.08 * np.sin(np.pi * t / t[-1]))
    save("ins_blur", dsp.fades(yb, 0.5, 0.7))


def amb_blur_bed():
    """whole dusk bed seen through blurred sight (S206-S207): the dusk bed softened (lp 2.6 kHz) + a low airy layer from the
    wind stem, chorused so it smears, with slow breathing in level. A plain low-pass of the crickets would leave nothing."""
    d = load_gen("amb_village_dusk")
    w = load_gen("amb_wind_leaves")
    n = d.shape[1]
    w = w[:, :n] if w.shape[1] >= n else np.pad(w, ((0, 0), (0, n - w.shape[1])))
    rm = lambda y: np.sqrt(np.mean(y ** 2)) + 1e-9
    dl = lp(d, 2600, 3)
    wl = lp(w, 650, 3)
    y = dl / rm(dl) * 0.8 + wl / rm(wl) * 1.0
    y = (y + 0.6 * np.roll(y, ns(0.021), axis=1) + 0.5 * np.roll(y, ns(0.037), axis=1)) / 2.0
    t = np.arange(n) / SR
    y = y * (0.8 + 0.2 * np.sin(dsp.TAU * t / 5.5))
    save("amb_dusk_blur", y / (np.abs(y).max() + 1e-9) * 0.5)


# ------------------------------------------------------------------ SIREN (Doppler) from the project's own siren wav
def siren_source(n_total):
    x, sr = dsp.read_wav(os.path.join(OUT, "ambulance_siren.wav"))
    m = x.mean(0)
    f = ns(0.25)
    out = np.zeros(n_total + len(m))
    pos = 0
    first = True
    while pos < n_total + 10:
        seg = m.copy()
        if not first:
            seg[:f] *= np.linspace(0, 1, f)
        seg[-f:] *= np.linspace(1, 0, f)
        out[pos:pos + len(seg)] += seg
        pos += len(seg) - f
        first = False
    return out[:n_total]


def doppler(dur, speed, d0, stop=None, name="sfx_siren_arrive", lp0=1100, lp1=7000, tail=0.0, passby=False):
    """approach (speed m/s) from d0 metres; stop at t=stop (decelerating over the last 1.5 s) or pass by at the closest point"""
    C = 343.0
    n = ns(dur)
    t = np.arange(n) / SR
    src = siren_source(int(n * 1.3) + SR)
    if passby:
        # constant speed, closest approach 8 m at t = dur/2
        x = speed * (t - dur / 2)
        d = np.sqrt(x ** 2 + 8.0 ** 2)
        vr = (-x / d) * speed   # >0 while approaching
    else:
        v = np.where(t < stop - 1.5, speed, np.maximum(0, speed * (stop - t) / 1.5))
        v = np.where(t > stop, 0, v)
        dist = d0 - np.cumsum(v) / SR
        d = np.maximum(dist, 6.0)
        vr = v
    rate = 1.0 / (1.0 - vr / C)
    ph = np.cumsum(rate) / SR * SR               # source sample index
    idx = np.clip(ph, 0, len(src) - 2)
    i0 = idx.astype(int)
    y = src[i0] * (1 - (idx - i0)) + src[i0 + 1] * (idx - i0)
    g = (6.0 / d) ** 1.0
    g = g / g.max()
    # air absorption: low-pass cutoff opens as it comes closer (blockwise filters)
    out = np.zeros(n)
    blocks = int(dur * 20)
    bl = n // blocks
    for i in range(blocks):
        c = lp0 + (lp1 - lp0) * g[min(n - 1, i * bl)] ** 0.5
        a = max(0, i * bl - 1500)
        seg = lp(y[a:(i + 1) * bl], c, 2)
        seg = seg[-(min(len(seg), bl)):]
        out[i * bl:i * bl + len(seg)] = seg
    out *= g
    if stop is not None:
        k = ns(stop)
        out[k:] *= np.exp(-(np.arange(n - k)) / SR / 0.12)       # siren cut at the gate
    out = dsp.fades(out, 0.05, 0.1)
    st2 = dsp.widen(out, rng(5), 10, 0.4)
    save(name, st2)


def sirens():
    doppler(6.2, 13.0, 140.0, stop=5.6, name="sfx_siren_arrive")
    doppler(7.0, 14.0, 0.0, name="sfx_siren_far_pass", passby=True, lp0=700, lp1=2200)


def bed_map_drone():
    """S402 map: low drone with slow beating + faint airy shimmer, 22 s, loops with the mixer's 2 s crossfade"""
    r = rng(95)
    L = 22.0
    n = ns(L)
    t = np.arange(n) / SR
    y = fm(55.0, n) * 0.5 + fm(55.35, n) * 0.4 + fm(110.0, n) * 0.22 * (0.5 + 0.5 * np.sin(dsp.TAU * t / 7)) + fm(82.5, n) * 0.18 * (0.5 + 0.5 * np.sin(dsp.TAU * t / 11 + 1))
    air = bp(r.standard_normal(n), 500, 2500, 1) * 0.05 * (0.6 + 0.4 * np.sin(dsp.TAU * t / 5.3))
    x = reverb(st(y * 0.5 + air), 2.2, 0.3, 17)
    x = dsp.widen(x[0], r, 10, 0.4) * 0.5 + x * 0.5
    save("amb_map_drone", x)


ALL = {
    "music_tense_pulse": music_tense_pulse, "music_tanpura_warm": music_tanpura_warm, "music_dread_heartbeat": music_dread_heartbeat,
    "music_ward_drone": music_ward_drone, "music_steady_pulse": music_steady_pulse,
    "sting_impact_low": sfx_impact_low, "sting_riser_card": sfx_riser, "sting_heartbeat": sfx_heartbeat_thump, "sting_swell_down": sfx_swell_down,
    "pin_ticks": sfx_pin_ticks, "lamp_ping": sfx_lamp_ping, "glass_clink": sfx_glass_clink, "torch_click": sfx_torch_click,
    "dtmf": sfx_dtmf, "tape_rip": sfx_tape_rip, "bulb_buzz": sfx_bulb_buzz, "clock_hours": sfx_clock_hours, "phone_ring_far": sfx_phone_ring_far,
    "can_clank": sfx_can_clank, "lamp_on": sfx_lamp_on, "plate_flip": sfx_plate_flip, "sheet_lay": sfx_sheet_lay, "newspaper_tap": sfx_newspaper_tap,
    "cloth_rustle": sfx_cloth_rustle, "drip": sfx_drip,
    "amb_ward_ecg": bed_ward_ecg, "map_drone": bed_map_drone, "ins_beds": ins_beds, "amb_blur": amb_blur_bed, "sirens": sirens,
}

if __name__ == "__main__":
    names = sys.argv[1:] or list(ALL)
    for nm in names:
        print(nm)
        ALL[nm]()
