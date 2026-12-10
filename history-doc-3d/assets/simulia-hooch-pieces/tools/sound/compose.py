#!/usr/bin/env python3
"""compose.py: final bed files for docs/sound.json (voice/sfx/bed_*.wav), built from generated stems + synth.
Each bed is levelled to -23 LUFS integrated (the mixer re-levels per scene anyway; this only keeps quiet generations
away from the gate/-inf problem) and kept under -2 dBFS."""
import os, sys
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.expanduser("~/.claude/skills/history-doc-long/scripts"))
import dsp
from dsp import SR, ns, lp, hp, st
OUT = "/Volumes/Learning/KevitChannel2DAnimation/Projects/simulia-hooch/voice/sfx"
LIB = "/Volumes/Learning/KevitChannel2DAnimation/Library/doc3d/sound"


def rd(name):
    import subprocess, tempfile
    p = os.path.join(OUT, name + ".wav") if not os.path.isabs(name) else name
    y, sr = sf.read(p, always_2d=True)
    y = y.T
    if y.shape[0] == 1: y = np.vstack([y, y])
    assert sr == SR, (name, sr)
    return y[:2]


def fit(y, n):
    if y.shape[1] >= n: return y[:, :n]
    return np.pad(y, ((0, 0), (0, n - y.shape[1])))


def rms(y): return np.sqrt(np.mean(y ** 2)) + 1e-12


def out(name, y):
    L = dsp.integrated(y)
    g = 10 ** ((-23.0 - L) / 20) if np.isfinite(L) else 1.0
    y = y * g
    pk = np.abs(y).max()
    if pk > 0.79: y = y * 0.79 / pk
    sf.write(os.path.join(OUT, "bed_" + name + ".wav"), y.T, SR, subtype="PCM_24")
    print(f"  bed_{name}: {y.shape[1] / SR:.1f}s I {dsp.integrated(y):.1f} LUFS pk {20 * np.log10(np.abs(y).max()):.1f} dB (gain {20 * np.log10(g):+.1f})")


beds = {}
# morning: generated bed as it is
beds["village_morning"] = rd("amb_village_morning")
# field day (cicadas, softened) + paddy rustle from the wind stem
fd = lp(rd("amb_field_day"), 5800, 2)
wl = rd("amb_wind_leaves")
n = ns(22)
beds["field_day"] = fit(fd, n) / rms(fit(fd, n)) * 1.0 + fit(lp(wl, 1400, 2), n) / rms(fit(lp(wl, 1400, 2), n)) * 0.55
beds["village_dusk"] = rd("amb_village_dusk")
beds["dusk_blur"] = rd("amb_dusk_blur")
# night village: crickets (softened) + frogs
cr = lp(rd("amb_village_night"), 6200, 2)
fr = rd("amb_frogs")
n = ns(18)
beds["village_night"] = fit(cr, n) / rms(fit(cr, n)) * 0.45 + fit(fr, n) / rms(fit(fr, n)) * 1.0
# afternoon: bird events + a continuous insect / breeze layer so there are no dead gaps
af = rd("amb_village_afternoon")
n = ns(18)
base = fit(lp(rd("amb_field_day"), 4500, 2), n) / rms(fit(lp(rd("amb_field_day"), 4500, 2), n)) * 0.30 + fit(lp(wl, 900, 2), n) / rms(fit(lp(wl, 900, 2), n)) * 0.35
ev = fit(af, n)
ev = ev / (np.percentile(np.abs(ev), 99.5) + 1e-9) * 3.0       # events normalised by peak, not by their gap noise
beds["village_afternoon"] = ev * 0.55 + base
# forest night: wind in leaves + soft insects + one owl hoot inside the loop (not in the crossfade zones)
n = ns(22)
ins = lp(rd("amb_forest_night"), 5200, 2)
fo = fit(wl, n) / rms(fit(wl, n)) * 1.0 + fit(ins, n) / rms(fit(ins, n)) * 0.45
owl = rd("sfx_owl")
owl = owl / (np.abs(owl).max() + 1e-9) * 0.25 * rms(fo)
i = ns(9.0)
fo[:, i:i + owl.shape[1]] += owl[:, :fo.shape[1] - i]
beds["forest_night"] = fo
# ward
beds["ward_ecg"] = rd("amb_ward_ecg")
wd = rd("amb_ward")
beds["ward_corridor"] = wd
beds["office_room"] = rd("amb_office")
beds["map_drone"] = rd("amb_map_drone")
for k, v in beds.items():
    out(k, v)


def ins(name, bed, t0, dur, fin=0.5, fout=0.6):
    y = beds[bed]
    z = y[:, ns(t0): ns(t0 + dur)].copy()
    z = dsp.fades(z, fin, fout)
    sf.write(os.path.join(OUT, name + ".wav"), z.T, SR, subtype="PCM_24")
    print(f"  {name}: {z.shape[1] / SR:.1f}s")


# short inserts of a bed, for the second shot of a scene whose place changes (the mixer only switches beds at scene starts)
ins("ins_field_day", "field_day", 3.0, 5.0)
ins("ins_office", "office_room", 3.0, 6.5)
ins("ins_village_night", "village_night", 4.0, 6.5)
ins("ins_forest_night", "forest_night", 5.0, 6.0)
