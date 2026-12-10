#!/usr/bin/env python3
"""synth2.py: every FREE sound on gen_list.py (local numpy synthesis, derived clips, composite beds, bed cuts) for Lakshmi and Jagannath.
Uses the helpers of synth.py (history-doc-long dsp kit). Writes 24-bit 48 kHz stereo wavs to voice/sfx/. No network.
usage: synth2.py [group|name ...]   groups: prep (trim the ElevenLabs clips) music foley derive beds ins   (no args = all, in dependency order)"""
import os, sys, subprocess, tempfile
import numpy as np, soundfile as sf
from scipy import signal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import synth as S0
from synth import SR, ns, rng, lp, hp, bp, st, dsp, fm, ks_string, place_mono, reverb, thump, OUT
from synth import soft_saw
LIB = "/Volumes/Learning/KevitChannel2DAnimation/Library/doc3d/sound"

def save(name, x, peak=0.89): S0.save(name, x, peak)
def mono(x): return x if x.ndim == 1 else x.mean(0)
def rd(name):
    y, sr = sf.read(os.path.join(OUT, name + ".wav"), always_2d=True); assert sr == SR, (name, sr); return y.T
def rd_lib(rel):
    tmp = tempfile.mktemp(suffix=".wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(LIB, rel), "-ar", str(SR), "-ac", "2", tmp], check=True)
    y, _ = sf.read(tmp, always_2d=True); os.remove(tmp); return y.T
def rms(y): return np.sqrt(np.mean(y ** 2)) + 1e-12
def fit(y, n):
    return y[..., :n] if y.shape[-1] >= n else np.pad(y, [(0, 0)] * (y.ndim - 1) + [(0, n - y.shape[-1])])
def tile_loop(y, n, xf=1.5):
    """tile stereo y to n samples with linear crossfades"""
    k = int(xf * SR); L = y.shape[1]; out = np.zeros((y.shape[0], n)); pos = 0; w = np.linspace(0, 1, k)
    out[:, :min(n, L)] = y[:, :min(n, L)]; pos = L - k
    while pos < n:
        seg = y[:, :min(L, n - pos)]; m = min(k, seg.shape[1])
        out[:, pos:pos + m] = out[:, pos:pos + m] * (1 - w[:m]) + seg[:, :m] * w[:m]
        out[:, pos + m:pos + seg.shape[1]] = seg[:, m:]
        pos += L - k
    return out
def env_exp(n, tau): return np.exp(-np.arange(n) / SR / tau)
def burst(r, dur, f_lo, f_hi, tau):
    n = ns(dur); x = bp(r.standard_normal(n), f_lo, f_hi, 2) if f_hi else hp(r.standard_normal(n), f_lo, 2)
    return x * env_exp(n, tau)
def modal(freqs, decays, dur, amps=None, r=None, click=0.0):
    n = ns(dur); t = np.arange(n) / SR; y = np.zeros(n); amps = amps or [1.0] * len(freqs)
    for f, d, a in zip(freqs, decays, amps):
        y += a * np.sin(dsp.TAU * f * t + (r.uniform(0, 6.28) if r is not None else 0)) * np.exp(-t / d)
    if click: y += click * lp((r or rng(1)).standard_normal(n), 6000, 1) * np.exp(-t / 0.003)
    return y
def norm(y, peak=0.89): return y / (np.abs(y).max() + 1e-12) * peak

# ------------------------------------------------------------------------------------------------ THE THEME
C4, D4, E4, G4, A4, C5, D5, E5 = 261.63, 293.66, 329.63, 392.00, 440.00, 523.25, 587.33, 659.25
# Lakshmi's figure, Mohanam (C D E G A). (note, start in beats, length in beats). 8 notes, then the answer, resolving to C.
THEME = [(G4, 0, 1), (A4, 1, 1), (C5, 2, 1.5), (A4, 3.5, 0.5), (G4, 4, 1), (E4, 5, 1), (D4, 6, 1), (E4, 7, 0.5), (C4, 7.5, 3.0)]
def veena(notes, total, bpm=62, r=None, gain=1.0, decay=0.9988, octave=1.0, jitter=0.012):
    """plucked-string lead: Karplus-Strong with a slide into each note (gamaka) and a faint sympathetic ring of Sa"""
    r = r or rng(7); n = ns(total); buf = np.zeros(n); beat = 60.0 / bpm
    for f, b0, bl in notes:
        f = f * octave
        s = ks_string(f, min(total, bl * beat + 3.2), decay, r)
        s = s / (np.abs(s).max() + 1e-9); s = s + 2.2 * lp(s, f * 1.25, 2)       # KS alone is octave-heavy: restore the fundamental
        s = np.tanh(1.4 * s / (np.abs(s).max() + 1e-9)) * 0.7
        # gamaka: start a little flat and rise (resample the first 90 ms by 3 percent)
        k = int(0.09 * SR); head = s[:k]; idx = np.linspace(0, k - 1, k) * np.linspace(0.97, 1.0, k)
        s[:k] = np.interp(idx, np.arange(k), head)
        place_mono(buf, s, b0 * beat + r.uniform(-jitter, jitter) + 0.05, gain)
    sym = ks_string(C4 * octave / 2, total, 0.9993, r) * 0.06
    buf = buf + sym[:n]
    return hp(lp(buf, 5200, 1), 40, 2)
def tanpura(n_cyc, cyc=4.6, Sa=130.81, r=None):
    r = r or rng(31); n = ns(n_cyc * cyc + 3); buf = np.zeros(n)
    strings = [Sa * 0.75, Sa * 2, Sa * 2, Sa]; gaps = [0.0, 1.0, 2.0, 3.0]
    for c in range(n_cyc):
        for k, (f, g) in enumerate(zip(strings, gaps)):
            s = ks_string(f * (1 + 0.0004 * ((c + k) % 3 - 1)), 6.0, 0.998, r); s = np.tanh(2.0 * s / (np.abs(s).max() + 1e-9)) * 0.5
            place_mono(buf, s, c * cyc + g, 0.8 if k else 1.0)
    return lp(buf, 3400, 1)
def pad(chords, seg, total, r=None, gain=1.0):
    """slow cross-fading pad of soft saws; chords = list of frequency lists, each lasts `seg` s"""
    r = r or rng(41); n = ns(total); t = np.arange(n) / SR; y = np.zeros(n)
    for i, fr in enumerate(chords * 10):
        t0 = i * seg
        if t0 > total: break
        env = np.zeros(n)
        a, b = ns(t0), min(n, ns(t0 + seg * 1.6))
        if b <= a: continue
        L = b - a; w = np.sin(np.pi * np.arange(L) / L) ** 2
        env[a:b] = w
        for f in fr: y += env * (np.sin(dsp.TAU * f * t) * 0.5 + np.sin(dsp.TAU * f * 1.003 * t + 1) * 0.35 + np.sin(dsp.TAU * 2 * f * t) * 0.08)
    return lp(y, 1500, 2) * gain

def music_lakshmi_theme():
    r = rng(101); L = 60.0; n = ns(L)
    lead = np.zeros(n)
    for i, t0 in enumerate([2.0, 15.0, 28.0, 41.0, 53.0]):
        v = veena(THEME, 12.5, 62, r, 1.0 if i % 2 == 0 else 0.85, octave=1.0 if i != 3 else 2.0)
        place_mono(lead, v, t0)
    lead = lp(lead, 4800, 1)
    td = tanpura(14, 4.6, r=r)[:n]
    pd = pad([[65.4, 98.0, 164.8], [55.0, 110.0, 164.8], [65.4, 98.0, 196.0], [49.0, 98.0, 146.8]], 8.0, L, r, 0.18)
    x = reverb(lead, 2.0, 0.3) * 1.0 + reverb(td, 1.6, 0.22) * 0.42 + st(pd) * 0.35
    save("music_lakshmi_theme", x * 0.8)
def music_lakshmi_theme_solo():
    r = rng(102); L = 24.0; n = ns(L)
    lead = np.zeros(n)
    for t0 in (1.2, 12.5):
        place_mono(lead, veena(THEME, 11.0, 48, r, 1.0, decay=0.9991), t0)
    td = tanpura(5, 4.8, r=r)[:n] * 0.18
    x = reverb(lead, 2.6, 0.38) * 1.0 + reverb(td, 2.0, 0.3) * 0.4
    save("music_lakshmi_theme_solo", x * 0.8)
def music_lakshmi_theme_end():
    r = rng(103); L = 64.0; n = ns(L)
    lead = np.zeros(n)
    for i, t0 in enumerate([2.0, 16.0, 30.0, 46.0]):
        place_mono(lead, veena(THEME, 14.0, 56, r, 1.0, decay=0.9991, octave=1.0), t0)
    low = np.zeros(n)   # a second, lower voice answers each pass with the rising Sa-Pa-Sa
    for t0 in [8.0, 22.0, 38.0]:
        place_mono(low, veena([(C4 / 2, 0, 1), (G4 / 2, 1.5, 1), (C4, 3.0, 4)], 9.0, 56, r, 0.7), t0)
    td = tanpura(14, 4.8, r=r)[:n]
    pd = pad([[65.4, 98.0, 164.8, 261.6], [55.0, 110.0, 164.8, 220.0], [65.4, 98.0, 196.0, 329.6], [65.4, 130.8, 196.0, 261.6]], 9.0, L, r, 0.26)
    # a last long ring on the tonic with a soft tail; the pad swells then thins in the last 12 s
    last = ks_string(C4, 14.0, 0.9996, r); last = np.tanh(1.5 * last / np.abs(last).max()) * 0.6
    place_mono(lead, last, 50.0, 0.9)
    t = np.arange(n) / SR
    pd = pd * np.clip((L - t) / 12.0, 0, 1) ** 0.7
    x = reverb(lead + low, 2.4, 0.34) * 1.0 + reverb(td, 1.8, 0.22) * 0.4 + st(pd) * 0.5
    save("music_lakshmi_theme_end", x * 0.8)
def music_flood_drone():
    r = rng(104); L = 30.0; n = ns(L); t = np.arange(n) / SR
    y = fm(38, n) * 0.7 + fm(38.4, n) * 0.5 + fm(57, n) * 0.25 * (0.5 + 0.5 * np.sin(dsp.TAU * t / 9))
    rum = lp(r.standard_normal(n), 110, 2) * 3.0 * (0.6 + 0.4 * np.sin(dsp.TAU * t / 6.5 + 1))
    fig = np.zeros(n)
    for t0 in (3.0, 13.0, 23.0):
        for f, dt in ((98.0, 0.0), (82.4, 2.6)):
            s = ks_string(f, 7.0, 0.9993, r); s = np.tanh(1.3 * s / np.abs(s).max()) * 0.5
            place_mono(fig, lp(s, 900, 2), t0 + dt)
    x = reverb(st(y * 0.25 + rum * 0.5), 3.5, 0.35) + reverb(fig, 3.8, 0.5) * 0.7
    save("music_flood_drone", x * 0.8)
def music_sand_swell():
    r = rng(105); L = 19.0; n = ns(L); t = np.arange(n) / SR
    amp = np.clip(t / 11.0, 0, 1) ** 2.2
    amp[t > 12.2] = 0.0
    amp = np.where(t > 12.0, np.clip(1 - (t - 12.0) / 0.25, 0, 1) * amp.max(), amp)
    saw = soft_saw(55.0, n, 8) * 0.5 + soft_saw(82.4, n, 6) * 0.3 + soft_saw(110.0 * (1 + 0.02 * t / 12), n, 6) * 0.2
    cut = 300 + 3200 * np.clip(t / 11.0, 0, 1) ** 1.5
    # time-varying low-pass by blocks
    out = np.zeros(n); blk = 2048
    for i in range(0, n, blk):
        f = float(cut[min(n - 1, i + blk // 2)]); out[i:i + blk] = lp(saw[max(0, i - 512):i + blk], f, 2)[512 if i else 0:][:min(blk, n - i)]
    nz = bp(r.standard_normal(n), 400, 3500, 1) * 1.6
    x = (out * 0.8 + nz * 0.5 * np.clip(t / 11.0, 0, 1)) * amp
    sub = fm(41, n) * 0.5 * amp
    save("music_sand_swell", st(x * 0.7 + sub))
def music_vision_pad():
    r = rng(106); L = 16.0; n = ns(L); t = np.arange(n) / SR
    y = (fm(55, n) * 0.5 + fm(55.5, n) * 0.4 + fm(82.5, n) * 0.25 + fm(110.3, n) * 0.18 * (0.5 + 0.5 * np.sin(dsp.TAU * t / 4)))
    y *= 0.55 + 0.45 * np.sin(dsp.TAU * t / 2.0) ** 2           # slow sub throb, 30 per minute
    y += lp(r.standard_normal(n), 400, 2) * 0.4
    x = reverb(st(y * 0.4), 3.0, 0.35)
    x = dsp.widen(x[0], r, 10, 0.4) * 0.5 + x * 0.5
    save("music_vision_pad", x * 0.8)

# ------------------------------------------------------------------------------------------------ FOLEY (local)
def sfx_veena_theme_a():
    r = rng(111); n = ns(10.0); b = np.zeros(n)
    place_mono(b, veena(THEME, 6.0, 66, r, 1.0), 0.1); place_mono(b, veena(THEME[:7], 4.2, 72, r, 0.8), 5.8)
    save("veena_theme_a", reverb(b, 1.4, 0.22))
def sfx_veena_lull():
    r = rng(112); notes = [(G4, 0, 1), (E4, 1.7, 1), (A4, 3.3, 1), (G4, 5.2, 3)]
    b = veena(notes, 5.5, 50, r, 1.0, decay=0.9992)
    b = dsp.fades(b, 0.01, 0.5)
    save("veena_lull", reverb(b, 1.4, 0.2))
def sfx_veena_damp():
    r = rng(113); y = modal([150, 310, 640], [0.07, 0.05, 0.03], 0.8, [1, 0.5, 0.3], r, 0.3)
    y += bp(r.standard_normal(ns(0.8)), 350, 1100, 2) * env_exp(ns(0.8), 0.12) * 0.5
    save("veena_damp", y)
def sfx_yama_prostrate():
    r = rng(114); n = ns(1.4); y = np.zeros(n)
    place_mono(y, thump(70, 30, 0.7, 0.18, 0.4, r), 0.0, 1.0)
    sand = bp(r.standard_normal(n), 900, 4200, 2) * np.sin(np.pi * np.clip(np.arange(n) / SR / 1.2, 0, 1)) ** 1.5 * 0.35
    save("yama_prostrate", y + sand)
def sfx_staff_lay():
    r = rng(115); save("staff_lay", modal([230, 520], [0.05, 0.03], 0.5, [1, 0.4], r, 0.5))
def sfx_anklets_walk():
    r = rng(116); L = 6.0; n = ns(L); y = np.zeros(n); step = 0.52
    for i in range(int(L / step)):
        t0 = 0.1 + i * step + r.uniform(-0.012, 0.012)
        place_mono(y, thump(95, 55, 0.12, 0.04, 0.2, r), t0, 0.35)           # soft bare foot
        place_mono(y, burst(r, 0.06, 500, 2500, 0.015), t0, 0.25)
        for _ in range(r.integers(5, 9)):
            f = r.uniform(3000, 7200); d = r.uniform(0.06, 0.16)
            b = modal([f, f * 2.76, f * 5.4], [d, d * 0.6, d * 0.3], 0.5, [1, 0.4, 0.15], r)
            place_mono(y, b, t0 + r.uniform(0, 0.18), r.uniform(0.1, 0.35))
    save("anklets_walk", dsp.fades(y, 0.005, 0.2))
def sfx_copper_tap_hammer():
    r = rng(117); L = 7.0; n = ns(L); y = np.zeros(n)
    for i in range(int((L - 0.5) / 0.45)):
        t0 = 0.1 + i * 0.45 + r.uniform(-0.015, 0.015)
        g = r.uniform(0.7, 1.0)
        place_mono(y, burst(r, 0.02, 3000, None, 0.004), t0, 0.5 * g)                                    # chisel tick
        place_mono(y, modal([1850, 2970, 4400, 6100], [0.2, 0.14, 0.09, 0.05], 0.6, [1, 0.6, 0.35, 0.2], r), t0 + 0.012, 0.5 * g)
        if i % 2 == 0: place_mono(y, thump(160, 90, 0.08, 0.025, 0.3, r), t0 - 0.004, 0.3 * g)           # hammer face
    save("copper_tap_hammer", dsp.fades(y, 0.003, 0.25))
def sfx_copper_ring():
    r = rng(118); y = modal([620, 1450, 2310, 3720, 5200], [1.8, 1.2, 0.8, 0.45, 0.25], 3.0, [1, 0.6, 0.45, 0.3, 0.15], r, 0.5)
    y += modal([623, 1457, 2322], [1.5, 1.0, 0.6], 3.0, [0.6, 0.35, 0.25], r)       # detuned twin: beating
    place = np.zeros(ns(3.0)); place[:] = y
    save("copper_ring", dsp.fades(place, 0.001, 0.4))
def sfx_plate_slide():
    r = rng(119); n = ns(1.6); t = np.arange(n) / SR
    sc = bp(r.standard_normal(n), 2200, 6500, 2) * np.sin(np.pi * np.clip(t / 0.9, 0, 1)) * (0.6 + 0.4 * np.sin(dsp.TAU * 38 * t)) * 0.5
    y = sc.copy()
    for t0 in (0.35, 0.8, 1.15): place_mono(y, modal([2400, 3900, 5600], [0.06, 0.04, 0.03], 0.3, [1, 0.5, 0.3], r, 0.3), t0, 0.5)
    save("plate_slide", dsp.fades(y, 0.005, 0.1))
def sfx_ring_click():
    r = rng(120); y = modal([2600, 4100], [0.012, 0.008], 0.4, [1, 0.5], r, 0.6)
    place_mono(y, modal([1800, 3300], [0.02, 0.01], 0.3, [1, 0.4], r, 0.4), 0.09, 0.7); save("ring_click", y)
def sfx_tool_set_down():
    r = rng(121); y = modal([1900, 3100], [0.09, 0.05], 0.5, [1, 0.5], r, 0.5)
    place_mono(y, modal([240, 520], [0.04, 0.03], 0.3, [1, 0.4], r, 0.5), 0.07, 0.8); save("tool_set_down", y)
def sfx_finger_snap():
    r = rng(122); y = burst(r, 0.2, 1500, 4500, 0.01) + modal([2200, 3300], [0.02, 0.012], 0.2, [0.6, 0.3], r)
    save("finger_snap", dsp.fades(y, 0.0005, 0.02))
def sfx_brush_wood():
    r = rng(123); n = ns(4.5); t = np.arange(n) / SR; y = np.zeros(n)
    for t0, d in ((0.1, 1.5), (1.7, 1.4), (3.2, 1.2)):
        m = ns(d); tt = np.arange(m) / SR
        stroke = bp(r.standard_normal(m), 1800, 6000, 2) * np.sin(np.pi * tt / d) ** 1.4
        bristle = 0.55 + 0.45 * lp(r.standard_normal(m), 60, 1) / 0.12
        stroke = stroke * np.clip(bristle, 0.2, 1.5) + lp(r.standard_normal(m), 260, 2) * np.sin(np.pi * tt / d) * 0.5
        place_mono(y, stroke, t0, 0.5)
    save("brush_wood", dsp.fades(y, 0.02, 0.1))
def sfx_brush_drop():
    r = rng(124); y = np.zeros(ns(0.4))
    for t0, g in ((0.0, 1.0), (0.09, 0.6), (0.15, 0.35), (0.19, 0.2)): place_mono(y, modal([1250, 2500, 410], [0.02, 0.012, 0.04], 0.15, [1, 0.5, 0.6], r, 0.5), t0, g)
    save("brush_drop", y)
def sfx_palanquin_steps():
    r = rng(125); L = 7.0; n = ns(L); y = np.zeros(n); step = 0.62
    for i in range(int((L - 0.4) / step)):
        t0 = 0.15 + i * step
        for k in range(4):                                                   # four bearers, slightly apart
            tk = t0 + r.uniform(0, 0.05)
            place_mono(y, thump(80, 45, 0.14, 0.05, 0.1, r), tk, 0.22)
            place_mono(y, burst(r, 0.07, 300, 1500, 0.02), tk, 0.18)
            place_mono(y, burst(r, 0.05, 2000, 6000, 0.012), tk + 0.01, 0.06)      # splash
        cr = signal.lfilter(*signal.iirpeak(520 / (SR / 2), 8), r.standard_normal(ns(0.28))) * np.sin(np.pi * np.arange(ns(0.28)) / ns(0.28))
        place_mono(y, cr / (np.abs(cr).max() + 1e-9), t0 + 0.02, 0.18)
    save("palanquin_steps", dsp.fades(y, 0.01, 0.3))
def sfx_wet_steps():
    r = rng(126); L = 5.0; n = ns(L); y = np.zeros(n); t0 = 0.1
    while t0 < L - 0.3:
        place_mono(y, burst(r, 0.05, 400, 1800, 0.012), t0, 0.5); place_mono(y, burst(r, 0.04, 2500, 7000, 0.008), t0 + 0.012, 0.2)
        place_mono(y, thump(110, 70, 0.08, 0.03, 0.1, r), t0, 0.2); t0 += r.uniform(0.5, 0.62)
    save("wet_steps", dsp.fades(y, 0.005, 0.2))
def sfx_knock_polite():
    r = rng(127); y = np.zeros(ns(1.2))
    for t0 in (0.05, 0.38, 0.7): place_mono(y, modal([180, 430, 900], [0.09, 0.05, 0.03], 0.3, [1, 0.6, 0.3], r, 0.7), t0, 1.0)
    save("knock_polite", y)
def sfx_grain_pour():
    r = rng(128); n = ns(2.5); t = np.arange(n) / SR
    env = np.clip(t / 0.25, 0, 1) * np.clip((2.2 - t) / 0.5, 0, 1)
    ticks = np.zeros(n); idx = r.integers(0, n, 2200); ticks[idx] = r.uniform(0.2, 1.0, 2200)
    y = bp(signal.lfilter([1, -0.4], [1], ticks), 2500, 9000, 1) * 2 + bp(r.standard_normal(n), 4000, 9000, 1) * 0.15
    save("grain_pour", y * env)
def sfx_paste_dab():
    r = rng(129); y = thump(140, 90, 0.1, 0.03, 0.1, r) * 0.6; y = np.pad(y, (0, ns(0.4) - len(y)))
    y += np.pad(burst(r, 0.08, 300, 1600, 0.02), (0, ns(0.32))) * 0.4; save("paste_dab", y[:ns(0.4)])
def sfx_moth_flutter():
    r = rng(130); n = ns(2.5); y = np.zeros(n); t = np.arange(n) / SR
    for t0, d in ((0.1, 0.35), (0.7, 0.25), (1.1, 0.4), (1.7, 0.3)):
        m = ns(d); tt = np.arange(m) / SR
        w = bp(r.standard_normal(m), 90, 600, 2) * (0.5 + 0.5 * np.sin(dsp.TAU * 38 * tt)) * np.sin(np.pi * tt / d)
        place_mono(y, w, t0, 0.8)
    save("moth_flutter", y)
def sfx_light_shimmer():
    r = rng(131); n = ns(2.5); t = np.arange(n) / SR; y = np.zeros(n)
    for i, f in enumerate((1568, 2093, 2637, 3136, 3951, 4699)):
        a = 0.1 * i; env = np.clip((t - a) / 0.35, 0, 1) * np.exp(-np.clip(t - a - 0.35, 0, None) / 0.7)
        y += np.sin(dsp.TAU * f * t + 0.8 * np.sin(dsp.TAU * 5 * t)) * env * (0.5 / (1 + 0.3 * i))
    save("light_shimmer", reverb(y * 0.4, 1.5, 0.35))
def sfx_lamp_gutter():
    r = rng(132); n = ns(1.6); t = np.arange(n) / SR; y = lp(r.standard_normal(n), 2800, 2) * 0.25 * np.clip(1 - t / 1.4, 0, 1)
    k = r.random(n) < (0.004 * np.clip(1 - t / 1.4, 0, 1)); y += lp(k * r.uniform(0.3, 1.0, n), 4500, 1) * 3
    place_mono(y, burst(r, 0.1, 1500, None, 0.02), 1.3, 0.3); save("lamp_gutter", dsp.fades(y, 0.005, 0.1))
def sfx_lamp_puff_out():
    r = rng(133); n = ns(0.8); t = np.arange(n) / SR
    y = lp(r.standard_normal(n), 1400, 2) * np.sin(np.pi * np.clip(t / 0.18, 0, 1)) * np.exp(-t / 0.12) + bp(r.standard_normal(n), 3000, 8000, 1) * np.exp(-t / 0.25) * 0.15
    save("lamp_puff_out", dsp.fades(y, 0.003, 0.1))
def sfx_fire_whoosh():
    r = rng(134); n = ns(2.5); t = np.arange(n) / SR
    env = np.clip(t / 0.7, 0, 1) ** 1.5 * np.exp(-np.clip(t - 0.9, 0, None) / 0.8)
    y = bp(r.standard_normal(n), 180, 2200, 2) * env * 1.5
    k = r.random(n) < 0.006 * (0.3 + env); y += lp(k * r.uniform(0.3, 1, n), 5000, 1) * 2.5 * (0.4 + env)
    save("fire_whoosh", dsp.fades(y, 0.01, 0.4))
def sfx_wood_drop():
    r = rng(135); y = np.zeros(ns(0.8)); place_mono(y, thump(150, 70, 0.2, 0.06, 0.4, r), 0.0, 0.9)
    for t0 in (0.05, 0.12, 0.2): place_mono(y, modal([560, 940], [0.03, 0.02], 0.15, [1, 0.5], r, 0.6), t0, 0.5)
    save("wood_drop", y)
def sfx_clay_pot_set():
    r = rng(136); save("clay_pot_set", modal([280, 610, 1050], [0.12, 0.08, 0.05], 0.6, [1, 0.5, 0.25], r, 0.6))
def sfx_plate_set():
    r = rng(137); y = modal([900, 2150, 3300], [0.25, 0.15, 0.1], 0.5, [1, 0.6, 0.4], r, 0.5)
    place_mono(y, thump(120, 70, 0.08, 0.03, 0.3, r), 0.0, 0.4); save("plate_set", y)
def sfx_cowrie_clack():
    r = rng(138); y = np.zeros(ns(1.2))
    for t0 in sorted(r.uniform(0, 1.0, 9)): place_mono(y, modal([2600, 4100, 1300], [0.015, 0.01, 0.02], 0.1, [1, 0.5, 0.4], r, 0.8), t0, r.uniform(0.4, 1.0))
    save("cowrie_clack", y)
def sfx_jewellery_drop():
    r = rng(139); y = np.zeros(ns(1.8))
    for t0 in sorted(r.uniform(0, 0.55, 26)):
        f = r.uniform(1800, 6500); d = r.uniform(0.03, 0.12)
        place_mono(y, modal([f, f * 2.4], [d, d * 0.5], 0.3, [1, 0.4], r, 0.4), t0, r.uniform(0.2, 0.7))
    place_mono(y, modal([1700, 3350, 5100], [0.9, 0.5, 0.25], 1.2, [1, 0.5, 0.3], r), 0.7, 0.6); save("jewellery_drop", dsp.fades(y, 0.002, 0.3))
def sfx_leaf_scratch():
    r = rng(140); n = ns(1.5); t = np.arange(n) / SR
    k = np.zeros(n); k[r.integers(0, n, 70)] = r.uniform(0.2, 1, 70)
    y = bp(lp(k, 900, 1) * 0 + signal.lfilter([1], [1, -0.995], k), 1800, 6500, 1) * 2 * np.sin(np.pi * t / 1.5)
    save("leaf_scratch", dsp.fades(y, 0.02, 0.2))
def sfx_child_clap():
    r = rng(141); y = np.zeros(ns(1.2))
    for t0 in (0.1, 0.43, 0.62, 0.97): place_mono(y, burst(r, 0.05, 900, 4500, 0.012) + modal([900, 1700], [0.015, 0.01], 0.05, [0.5, 0.3], r), t0, 0.8)
    save("child_clap", y)
def sfx_palm_leaf_turn():
    r = rng(142); y = np.zeros(ns(1.3))
    for t0 in (0.05, 0.16): place_mono(y, modal([1500, 2800, 700], [0.02, 0.012, 0.03], 0.1, [1, 0.5, 0.4], r, 0.8), t0, 0.7)
    place_mono(y, bp(r.standard_normal(ns(0.6)), 2000, 7000, 2) * np.sin(np.pi * np.arange(ns(0.6)) / ns(0.6)) * 0.4, 0.2)
    save("palm_leaf_turn", dsp.fades(y, 0.002, 0.15))
def sfx_paddy_rustle():
    r = rng(143); n = ns(2.0); t = np.arange(n) / SR
    y = bp(r.standard_normal(n), 3000, 8500, 1) * (0.2 + 0.8 * dsp.smooth_noise(n, r, 4.0) ** 2) * np.sin(np.pi * t / 2.0)
    save("paddy_rustle", y)

# ------------------------------------------------------------------------------------------------ DERIVED
def speed(y, f):
    """resample (pitch and time together) by factor f"""
    idx = np.arange(0, y.shape[-1] - 1, f)
    return np.vstack([np.interp(idx, np.arange(y.shape[-1]), c) for c in y])
def derive_yama_steps():
    y = speed(rd_lib("sfx/simulia_steps_walk_dirt.mp3"), 2 ** (-7 / 12))
    y = lp(y, 1600, 2)
    m = mono(y); hop = int(0.01 * SR); e = np.array([np.abs(m[i:i + hop]).max() for i in range(0, len(m) - hop, hop)])
    pk = [i for i in range(2, len(e) - 2) if e[i] > 0.5 * e.max() and e[i] == e[i - 2:i + 3].max()]
    r = rng(150); thumps = np.zeros(y.shape[1])
    for i in pk: place_mono(thumps, thump(72, 34, 0.45, 0.12, 0.0, r), i * hop / SR, 0.8 * e[i] / e.max())
    sand = bp(r.standard_normal(y.shape[1]), 1200, 5000, 1) * 0.015
    out = norm(y, 0.6) + st(thumps)[:, :y.shape[1]] * 0.6 + sand
    save("yama_steps_sand", dsp.fades(out, 0.01, 0.3))
def derive_yama_sigh():
    y = speed(rd_lib("sfx/simulia_sigh.mp3"), 2 ** (-5 / 12)); save("yama_sigh", dsp.fades(lp(y, 2600, 2), 0.02, 0.3))
def derive_pots_muffled():
    y = rd("pots_smash_heap"); y = lp(y, 900, 2); save("pots_smash_muffled", reverb(y, 1.6, 0.45))

# ------------------------------------------------------------------------------------------------ BEDS (composites)
def crickets(L, seed, density=1.0):
    r = rng(seed); n = ns(L); out = np.zeros((2, n))
    for c in range(int(5 * density) + 1):
        f = r.uniform(3700, 4900); per = r.uniform(0.75, 1.25); t0 = r.uniform(0, per); pan = r.uniform(-0.8, 0.8)
        gain = r.uniform(0.5, 1.0); t = t0
        while t < L - 0.3:
            m = ns(0.16); tt = np.arange(m) / SR
            pulses = (np.sin(dsp.TAU * 30 * tt) > 0.2).astype(float)                         # 3-4 pulses per chirp
            chirp = np.sin(dsp.TAU * f * tt) * lp(pulses, 400, 1) * np.sin(np.pi * tt / 0.16) ** 0.6
            ch = np.zeros(n); place_mono(ch, chirp, t, gain)
            out += dsp.pan(ch, pan)
            t += per * r.uniform(0.9, 1.1) * (1.0 if r.random() > 0.12 else 2.2)
    return out
def far_surf(L, seed, depth=1.0):
    r = rng(seed); n = ns(L); t = np.arange(n) / SR
    sw = 0.55 + 0.45 * np.sin(dsp.TAU * t / 10.5 + r.uniform(0, 6))
    x = lp(r.standard_normal(n), 500, 2) * sw ** 2 + bp(r.standard_normal(n), 500, 2200, 1) * 0.25 * sw ** 3
    return st(x) * depth
def bed_puri_night():
    L = 22.0; n = ns(L)
    cr = crickets(L, 160, 1.2); cr = cr / rms(cr) * 1.0
    sf_ = far_surf(L, 161); sf_ = sf_ / rms(sf_) * 0.28
    air = st(lp(rng(162).standard_normal(n), 900, 2)); air = air / rms(air) * 0.05
    x = cr + sf_ + air
    save("bed_puri_night", x * (0.2 / rms(x)))
def bed_puri_dusk():
    d = rd_lib("amb/simulia_village_dusk.mp3"); n = d.shape[1]
    sf_ = far_surf(n / SR, 163); sf_ = sf_ / rms(sf_) * 0.16 * rms(d)
    x = d + sf_; save("bed_puri_dusk", x * (0.2 / rms(x)))
def bed_rath_street():
    r = rng(164); L = 20.0; n = ns(L)
    rain = rd("rain_light"); rain = fit(rain, n); rain = rain / rms(rain)
    cr = rd_lib("amb/temple_crowd.mp3"); cr = tile_loop(lp(cr, 1500, 2), n); cr = cr / rms(cr)
    x = rain * 0.6 + cr * 0.7
    save("bed_rath_street", x * (0.2 / rms(x)))
def bed_palace_hall():
    r = rng(165); L = 22.0; n = ns(L); t = np.arange(n) / SR
    air = bp(r.standard_normal(n), 180, 2600, 1) * (0.7 + 0.3 * np.sin(dsp.TAU * t / 7.3))
    hum = fm(110, n) * 0.04 + fm(165.3, n) * 0.02
    x = reverb(air * 0.25 + hum, 3.5, 0.6)
    ch = np.zeros(n)
    for t0, f in ((6.0, 1760.0), (15.5, 2349.3)):
        s = ks_string(f, 5.0, 0.9992, r); place_mono(ch, s / np.abs(s).max(), t0, 0.4)
    x = x / rms(x) + reverb(ch, 3.5, 0.7) * 0.25 / rms(reverb(ch, 3.5, 0.7))
    save("bed_palace_hall", x * (0.2 / rms(x)))

# ------------------------------------------------------------------------------------------------ INSERTS (cuts of beds)
def cut(src_arr, dst, t0, dur, fin=0.4, fout=0.5):
    z = src_arr[:, ns(t0): ns(t0 + dur)].copy(); z = dsp.fades(z, fin, fout); save(dst, z)
def ins_all():
    cut(rd("nila_surf"), "ins_nila_surf", 5.0, 3.5, 0.3, 0.3)
    cut(rd("milk_sea"), "ins_milk_sea", 4.0, 6.0)
    cut(rd("storm_flood"), "ins_storm_flood", 3.0, 5.5, 0.1, 0.3)
    cut(rd("bed_puri_night"), "ins_puri_night", 4.0, 4.0)
    cut(rd("courtyard_dawn"), "ins_courtyard_dawn", 5.0, 3.0)
    cut(rd("bed_palace_hall"), "ins_palace_hall", 4.0, 4.0)
    cut(rd_lib("amb/temple_wind.mp3"), "ins_lane_noon", 2.0, 3.4)
    cut(rd_lib("amb/simulia_village_afternoon.mp3"), "ins_village_afternoon", 2.0, 8.0)

# ------------------------------------------------------------------------------------------------ PREP of ElevenLabs clips (trim silence, de-clip)
EL_SPOTS = "thunder_roll thunder_crack surf_roll sandstorm_roar pots_smash_heap temple_door_boom hut_door_shut pigeons_lift pennant_flap clay_pots_clatter ladle_clay_stir steam_hiss_lid maids_column eating_leaf horse_whinny snore_deep baby_laugh giggle_maid".split()
EL_BEDS = "storm_flood nila_surf milk_sea temple_kitchen courtyard_dawn winter_dawn rain_light rain_heavy wet_dusk forest_day".split()
def prep_el():
    raw = os.path.join(OUT, "raw"); os.makedirs(raw, exist_ok=True)
    import shutil
    for nme in EL_SPOTS + EL_BEDS:
        src = os.path.join(OUT, nme + ".wav"); rp = os.path.join(raw, nme + ".wav")
        if os.path.exists(src) and not os.path.exists(rp): shutil.copy(src, rp)
        y, sr = sf.read(rp, always_2d=True); y = y.T
        pk = np.abs(y).max()
        if nme in EL_BEDS:
            y = y * (0.5 / pk) if pk > 0.5 else y            # headroom; the mixer re-levels beds to -34 LUFS
            sf.write(src, y.T, sr, subtype="PCM_24"); continue
        m = y.mean(0); hop = 480; k = len(m) // hop
        e = 20 * np.log10(np.sqrt(np.mean(m[:k * hop].reshape(k, hop) ** 2, axis=1)) + 1e-9)
        aud = np.where(e > e.max() - 40)[0]
        a = max(0, (aud[0] - 2) * hop); b = min(len(m), (aud[-1] + 8) * hop)
        y = y[:, a:b]; y = y / (np.abs(y).max() + 1e-9) * 0.89
        y = dsp.fades(y, 0.002, min(0.3, 0.3 * y.shape[1] / SR))
        sf.write(src, y.T, sr, subtype="PCM_24")
        print(f"  {nme}: {y.shape[1] / SR:.2f}s (cut {a / SR:.2f}s head)")

def trim_lead(names, keep=0.004):
    """cut leading silence of local one-shots so the first sound lands exactly on the cue time"""
    for nme in names:
        p = os.path.join(OUT, nme + ".wav"); y, sr = sf.read(p, always_2d=True); m = np.abs(y).max(1)
        i = int(np.argmax(m > 10 ** (-50 / 20) * m.max())); a = max(0, i - int(keep * sr))
        if a > 0: sf.write(p, y[a:], sr, subtype="PCM_24"); print(f"  {nme}: trimmed {a / sr * 1000:.0f} ms of lead")
def trim_all():
    trim_lead(["veena_theme_a", "anklets_walk", "copper_tap_hammer", "brush_wood", "palanquin_steps", "wet_steps", "moth_flutter", "knock_polite",
               "cowrie_clack", "child_clap", "palm_leaf_turn", "veena_lull", "plate_slide", "grain_pour"])

GROUPS = {
 "prep": [prep_el],
 "music": [music_lakshmi_theme, music_lakshmi_theme_solo, music_lakshmi_theme_end, music_flood_drone, music_sand_swell, music_vision_pad],
 "foley": [f for n, f in sorted(globals().items()) if n.startswith("sfx_")],
 "derive": [derive_yama_steps, derive_yama_sigh, derive_pots_muffled],
 "beds": [bed_puri_night, bed_puri_dusk, bed_rath_street, bed_palace_hall],
 "ins": [ins_all],
 "trim": [trim_all],
}
if __name__ == "__main__":
    args = sys.argv[1:] or list(GROUPS)
    for a in args:
        fns = GROUPS.get(a) or [globals()[a]]
        for f in fns:
            print(f.__name__); f()
