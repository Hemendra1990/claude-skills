#!/usr/bin/env python3
"""Soundtrack for "Gaon ki bus ka anokha safar": original score (bansuri-like fife, plucks, soft drums, drone) in five moods,
a sound for every action of the directing script, laughs and gasps from our own audio library, engine and weather beds, and a mix
that keeps every spoken phrase clear. Everything is keyed to voice/timeline.json item ids, so a new voice take re-times the sound.
usage: python bus_audio.py   -> mix.wav (48 kHz stereo, exact film length), stem_music.wav, stem_sfx.wav, cues.md"""
import os, sys, json
import numpy as np
from scipy import ndimage, signal
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(1, os.path.expanduser("~/kolkata-places-short/audio"))
from dsp import (SR, ns, rng, dbg, lp, hp, bp, fades, pan, st, place, make_ir, convolve_st, integrated, momentary_max, true_peak, lra, read_wav, write_wav)
import instruments as I
import sfx_gen as G
import kolkata_audio as KA     # our earlier short's sound generators (yip, bleat, moo, bell, thud ...); nothing is rendered on import

TL = json.load(open(os.path.join(ROOT, "voice", "timeline.json"), encoding="utf8")); CAPS = json.load(open(os.path.join(ROOT, "voice", "captions.json"), encoding="utf8"))
FPS = TL["fps"]; TOTAL = TL["frames"]; DUR = TOTAL / FPS; N = ns(DUR)
IT = {i["id"]: i for i in TL["items"]}; SC = {s["n"]: s for s in TL["scenes"]}
T = lambda id, k=0.0: IT[id]["start"] + (IT[id]["end"] - IT[id]["start"]) * k
E = lambda id: IT[id]["end"]
SCT = lambda n: SC[n]["f0"] / FPS
TARGET_LUFS, CEIL_DBTP, SFX_DB = -14.0, -1.0, -8.0
R = rng(1110)
def rr(): return rng(int(R.integers(1 << 30)))
LIB = "/Volumes/Learning/KevitChannel2DAnimation/cartoon/projects"
def lib(p, speed=1.0):
    x, sr = read_wav(f"{LIB}/{p}"); x = x if x.ndim == 2 else x[None, :]
    if sr != SR or speed != 1.0: x = signal.resample_poly(x, int(SR / speed), sr, axis=1)
    return x if x.shape[0] == 2 else st(x[0])
def loop(x, dur):
    n = ns(dur); reps = int(np.ceil(n / x.shape[1])) + 1; y = np.tile(x, (1, reps))[:, :n]; f = ns(0.4); y[:, :f] *= np.linspace(0, 1, f); y[:, -f:] *= np.linspace(1, 0, f); return y

# ---------------- generators special to this film ----------------
def bark(r, a=1.0, f0=560):
    """a small dog's bark: a short pitched yelp with a noisy edge"""
    n = ns(0.16); t = np.arange(n) / SR; f = f0 * (1 + 0.5 * np.exp(-t * 30)) * (1 - 0.25 * t / 0.16)
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 + np.sin(2 * np.pi * np.cumsum(f * 2.02) / SR) * 0.3; x = bp(x + r.normal(0, 0.35, n), 400, 3800)
    return fades(x * np.exp(-t * 14) * a, 0.004, 0.03)
def whine(r, a=1.0, dur=0.45, f0=1250):
    n = ns(dur); t = np.arange(n) / SR; f = f0 * (1 + 0.12 * np.sin(np.pi * t / dur)) * (1 - 0.18 * t / dur) * (1 + 0.01 * np.sin(2 * np.pi * 9 * t))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(2 * np.pi * np.cumsum(2 * f) / SR); return fades(lp(x, 4200) * np.sin(np.pi * t / dur) ** 0.6 * a * 0.5, 0.02, 0.06)
def horn(r, a=1.0, dur=0.42, far=False):
    """an old bus horn: two reedy notes a third apart"""
    n = ns(dur); t = np.arange(n) / SR; x = np.zeros(n)
    for f in (392.0, 494.0):
        ph = 2 * np.pi * f * t * (1 + 0.002 * np.sin(2 * np.pi * 6 * t)); x += np.sign(np.sin(ph)) * 0.25 + np.sin(ph) * 0.4 + np.sin(2 * ph) * 0.2
    x = bp(x, 300, 1800 if far else 3600); return fades(x * a * 0.5, 0.012, 0.06)
def engine(dur, r, a=1.0, idle=False):
    """diesel rattle: low pulse train + body rumble + loose-panel rattle"""
    n = ns(dur); t = np.arange(n) / SR; f = (13 if idle else 21) * (1 + 0.04 * np.sin(2 * np.pi * 0.23 * t) + 0.02 * np.sin(2 * np.pi * 1.7 * t))
    ph = np.cumsum(f) / SR; pulse = (np.mod(ph, 1.0) < 0.22).astype(float) - 0.22
    x = lp(pulse, 240) * 1.2 + lp(r.normal(0, 1, n), 120) * 0.9 + bp(r.normal(0, 1, n), 900, 2600) * 0.05 * (1 + np.sin(2 * np.pi * f * t))
    return st(fades(x * a * 0.4, 0.3, 0.5))
def quack(r, a=1.0):
    n = ns(0.14); t = np.arange(n) / SR; f = 520 * (1 - 0.3 * t / 0.14); x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)); return fades(bp(x, 700, 2600) * np.exp(-t * 12) * a * 0.5, 0.004, 0.03)
def scratch(r, a=1.0):
    n = ns(0.22); t = np.arange(n) / SR; x = bp(r.normal(0, 1, n), 1500, 5000) * (np.sin(2 * np.pi * 34 * t) > 0.2) * np.sin(np.pi * t / 0.22); return x * a * 0.5
def steps(k, r, gap=0.3, a=1.0):
    out = np.zeros(ns(k * gap + 0.3))
    for i in range(k):
        x = G.stroll_step(r, 0.4) * a; x = x if x.ndim == 1 else x[0]; i0 = ns(i * gap + r.uniform(-0.02, 0.02) + 0.03); out[i0:i0 + len(x)] += x[: max(0, len(out) - i0)]
    return out

# ---------------- score ----------------
BQ = 60 / 100.0
MN = lambda name: {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11, "Bb": 10, "Eb": 3, "F#": 6, "C#": 1, "D#": 3, "G#": 8}[name]
def mid(s): return 12 * (int(s[-1]) + 1) + MN(s[:-1])
F_ = I.m2f
MEL = [("D5", 1), ("B4", 0.5), ("D5", 0.5), ("E5", 1), ("D5", 1), ("B4", 0.5), ("A4", 0.5), ("G4", 1), ("A4", 1), ("B4", 1), ("G4", 0.5), ("A4", 0.5), ("B4", 0.5), ("D5", 0.5), ("E5", 1), ("G5", 1), ("E5", 0.5), ("D5", 0.5), ("B4", 1), ("A4", 0.5), ("B4", 0.5), ("G4", 2)]
_G, _C, _Em, _D = ["G2", "D3", "G3", "B3"], ["C3", "G3", "C4", "E4"], ["E2", "B2", "E3", "G3"], ["D3", "A3", "D4", "F#4"]
_Am, _B7 = ["A2", "E3", "A3", "C4"], ["B2", "F#3", "A3", "D#4"]
STY = {  # chords, melody, melody instrument, drums, drone, sparse
    "safar": dict(ch=[_G, _G, _C, _G, _Em, _C, _D, _G], mel=MEL, inst="fife", drum=True, sparse=False),
    "comic": dict(ch=[_G, _C, _G, _D], mel=[("G4", 0.5), ("B4", 0.5), ("D5", 0.5), ("B4", 0.5), ("C5", 0.5), ("E5", 0.5), ("C5", 0.5), (None, 0.5), ("B4", 0.5), ("D5", 0.5), ("G5", 0.5), ("D5", 0.5), ("A4", 0.5), ("F#4", 0.5), ("D4", 1)], inst="pluck", drum=True, sparse=False),
    "mystery": dict(ch=[_Em, _Am, _Em, _B7], mel=[("E4", 2), ("G4", 1), ("F#4", 1), ("E4", 1.5), ("D#4", 0.5), ("E4", 2), (None, 1), ("B3", 1), ("E4", 2)], inst="vibes", drum=False, sparse=True),
    "tender": dict(ch=[_G, _Em, _C, _D], mel=[("B4", 2), ("A4", 1), ("G4", 1), ("E4", 2), ("G4", 1), ("A4", 1), ("B4", 3), (None, 1)], inst="box", drum=False, sparse=True),
    "team": dict(ch=[_G, _D, _Em, _C, _G, _D, _C, _G], mel=MEL, inst="horn", drum=True, sparse=False),
}
def build_bgm(sections):
    out = np.zeros((2, N)); notes = []
    def put(x, at, g=1.0, p=0.0):
        if 0 <= at < DUR - 0.05: place(out, pan(x, p) if x.ndim == 1 else x, at, g)
    for t0, t1, name, vel in sections:
        S = STY[name]; q = BQ * (2 if S["sparse"] else 1); k, at = 0, t0
        while at < t1 - 0.05:
            ch = S["ch"][(k // 4) % len(S["ch"])]; beat = k % 4
            if beat == 0: put(I.pad([F_(mid(ch[0]) + 12), F_(mid(ch[1]) + 12)], q * 4.1, 0.36 * vel, rr(), 0.3, 0.5, 700), at, 0.9, 0)
            if S["drum"] and beat in (0, 2): put(I.timpani(F_(mid(ch[0]) + 12), 0.42 * vel, rr(), 0.7), at, 0.9, -0.1)
            if S["drum"]: put(I.brush((0.34 if beat in (1, 3) else 0.18) * vel, rr(), 0.16), at + (0 if beat in (1, 3) else q / 2), 0.6, 0.25)
            if beat in (1, 3) or S["sparse"]:
                for j, nm in enumerate(ch[1:]): put(I.pluck(F_(mid(nm) + 12), 0.36 * vel, rr(), 0.6, 0.45), at + j * (0.12 if S["sparse"] else 0.03), 0.5, (j - 1) * 0.3)
            k += 1; at += q
        at, i = t0, 0
        while at < t1 - 0.15:
            nm, d = S["mel"][i % len(S["mel"])]; i += 1
            if nm:
                f = F_(mid(nm)); ins = S["inst"]
                x = I.fife(f, d * q * 0.9, 0.46 * vel, rr()) if ins == "fife" else I.pluck(f, 0.6 * vel, rr(), 0.7, 0.6) if ins == "pluck" else I.vibes(f, 0.5 * vel, rr(), 1.6) if ins == "vibes" else I.musicbox(f * 2, 0.5 * vel, rr(), 1.5) if ins == "box" else I.brass(f, d * q * 0.85, 0.5 * vel, rr(), "horn")
                put(x, at, 0.8, 0.15)
            at += d * q
        notes.append((t0, f"{name} to {t1:.1f} s"))
    return out, notes
def sections():
    s = [(0.0, T("bark1"), "comic", 0.7), (T("bark1", 0.6), T("title"), "mystery", 0.9), (T("title"), SCT(3), "safar", 0.9), (SCT(3), T("stop_arrive"), "safar", 0.75), (T("stop_arrive"), SCT(4), "comic", 0.85),
         (SCT(4), T("in_notice"), "comic", 0.7), (T("in_notice"), SCT(5), "tender", 0.9), (SCT(5), T("go_scratch"), "safar", 0.9), (T("go_scratch"), T("go_pass"), "mystery", 0.8), (T("go_pass"), SCT(6), "safar", 0.8),
         (SCT(6), T("dh_whine"), "comic", 0.75), (T("dh_whine"), SCT(7), "mystery", 0.9), (SCT(7), T("br_goats"), "safar", 0.75), (T("br_goats"), T("br_bark"), "comic", 0.85), (T("br_bark"), T("rv_bump", 0.4), "mystery", 1.0),
         (T("rv_gasp"), T("s8_5"), "comic", 0.7), (T("s8_5"), SCT(9), "safar", 1.0), (SCT(9), SCT(10), "tender", 0.9), (SCT(10), T("rn_down"), "mystery", 0.7), (T("rn_down"), T("s10_7"), "team", 1.0), (T("s10_7"), SCT(11), "tender", 0.8),
         (SCT(11), SCT(12), "safar", 0.9), (SCT(12), T("st_down"), "comic", 0.75), (T("st_down"), T("s12_7"), "tender", 0.85), (T("s12_7"), DUR - 0.4, "safar", 1.0)]
    return [(a + 0.02, b - 0.25, n, v) for a, b, n, v in s if b - a > 1.2]

# ---------------- cues: (time s, name, sound, LU against the voice, pan) ----------------
def cues():
    C = []; add = lambda t, name, x, lu=-8, p=0.0: C.append((t, name, x, lu, p))
    crowd_laugh = lib("ramu_jungle/audio/sfx/crowd_laugh.wav"); kids = lib("ramu_jungle/audio/sfx/kids_giggle_v1.wav"); gasp = lib("ramu_jungle/audio/sfx/crowd_gasp_v1.wav"); cheer = lib("ramu_monkey_doctor/audio/sfx/crowd_cheer_big.wav")
    cut = lambda x, d: fades(x[:, : ns(d)].copy(), 0.01, 0.25) if x.shape[1] > ns(d) else x
    for i in IT.values():
        if i["type"] == "action" and "laugh" in i["id"]: add(i["start"] + 0.05, "laugh " + i["id"], cut(kids if i["id"] in ("vill_laugh", "st_laugh2") else crowd_laugh, i["end"] - i["start"] + 0.5), -9, 0)
    add(T("bark1", 0.45), "gasp", cut(gasp, 1.2), -9); add(T("rv_gasp"), "gasp", cut(gasp, 1.2), -8); add(T("rn_clear", 0.1), "cheer", cut(cheer, 2.4), -8); add(T("rv_hug", 0.1), "kids cheer", cut(kids, 1.6), -11)
    # the puppy
    for k in range(3): add(T("bark1") + 0.12 + k * 0.3, "BARK", bark(rr(), 1.0, 560 + k * 30), -2, 0.3)
    for k in range(2): add(T("bark2") + 0.15 + k * 0.55, "whine", whine(rr(), 0.9), -7, 0.3)
    add(T("bark2") + 1.35, "bark", bark(rr(), 0.9), -4, 0.3)
    for k in range(2): add(T("dh_whine") + 0.2 + k * 0.6, "whine", whine(rr(), 0.8), -8, -0.2)
    for k in range(2): add(T("br_bark") + 0.1 + k * 0.5, "whine", whine(rr(), 1.0), -6, 0.2)
    for k in range(2): add(T("br_bark") + 1.2 + k * 0.28, "BARK", bark(rr(), 1.0), -2, 0.2)
    add(T("rv_out") + 0.1, "yelp", whine(rr(), 1.0, 0.3, 1500), -5); add(T("rv_out") + 0.5, "scramble", steps(5, rr(), 0.12, 0.7), -10); add(T("rv_out") + 1.5, "little bark", bark(rr(), 0.8, 640), -5)
    for k in range(3): add(T("rv_run") + 0.2 + k * 0.42, "happy bark", bark(rr(), 0.9, 640 + k * 40), -4)
    add(T("rv_walk") + 0.2, "paws", steps(6, rr(), 0.2, 0.5), -12); add(T("rv_hug") + 0.4, "happy bark", bark(rr(), 0.8, 680), -6); add(T("how_pet") + 0.4, "happy bark", bark(rr(), 0.8, 700), -6)
    for k in range(2): add(T("tw_play") + 0.2 + k * 0.4, "happy bark", bark(rr(), 0.8, 680), -6, -0.2)
    for k in range(2): add(T("st_leave") + 1.4 + k * 0.35, "goodbye bark", bark(rr(), 0.9, 660), -5, 0.2)
    add(T("go_scratch") + 0.15, "scratch", np.concatenate([scratch(rr()), np.zeros(ns(0.12)), scratch(rr())]), -7, 0.3)
    add(T("dh_prints") + 0.3, "clue", I.glock(F_(mid("E6")), 0.5, rr(), 0.8), -9); add(T("in_collar") + 0.2, "collar tag", KA.ding(rr(), 0.7, 1760), -9)
    # the bus
    for k in range(3): add(T("stop_horn") + 0.2 + k * 0.5, "horn far", horn(rr(), 0.7, 0.34, far=True), -12, 0.5)
    add(T("stop_arrive") + 1.6, "horn", horn(rr(), 1.0), -5, 0.2); add(T("stop_arrive") + 2.5, "brakes", G.whoosh(0.6, rr(), 0.3, 1200, 5000), -11)
    add(T("stop_door") + 0.1, "door", KA.lock_clunk(rr(), 0.9), -8); add(T("stop_board") + 0.2, "boarding", steps(9, rr(), 0.26, 0.8), -11); add(T("in_wide") + 0.3, "ticket punch", KA.tick(rr(), 0.8), -10)
    add(T("go_start"), "starter", np.concatenate([KA.sputter(rr(), 1.0) if np.ndim(KA.sputter(rr(), 1.0)) == 1 else KA.sputter(rr(), 1.0)[0], np.zeros(ns(0.2))]), -5)
    add(T("go_start") + 1.0, "engine catches", KA.rumble(1.4, rr(), 1.0, 46), -6)
    add(T("s5_3") - 0.25, "horn", horn(rr(), 1.0, 0.3), -6); add(T("dh_arrive") + 2.0, "brakes", G.whoosh(0.6, rr(), 0.3, 1200, 5000), -11); add(T("dh_off"), "door", KA.lock_clunk(rr(), 0.9), -9); add(T("dh_off") + 0.3, "feet", steps(7, rr(), 0.24, 0.7), -12)
    for k in range(2): add(T("dh_horn") + 0.1 + k * 0.45, "horn", horn(rr(), 1.0, 0.36), -4)
    add(T("dh_board") + 0.1, "feet", steps(7, rr(), 0.22, 0.7), -12); add(T("br_goats") + 0.9, "brake squeal", KA.tape_screech(rr(), 0.9, 0.7), -5); add(T("br_goats") + 0.3, "horn", horn(rr(), 1.0, 0.5), -5)
    add(T("rv_bump", 0.42), "DHADAAM", KA.thud(rr(), 1.0, 50, 0.8), -1); add(T("rv_bump", 0.44), "rattle", G.rattle(0.8, rr(), 40, heavy=True), -6); add(T("rv_bump", 0.46), "clang", KA.clang(rr(), 0.8), -7)
    for k in range(2): add(T("rn_horn") + 0.1 + k * 0.42, "horn", horn(rr(), 1.0, 0.34), -4)
    add(T("rn_down"), "door", KA.lock_clunk(rr(), 0.9), -9); add(T("rn_down") + 0.4, "wet feet", steps(8, rr(), 0.25, 0.8), -11); add(T("st_stop") + 0.6, "brakes", G.whoosh(0.9, rr(), 0.35, 1000, 5000), -9); add(T("st_down") + 0.2, "feet", steps(6, rr(), 0.3, 0.7), -12)
    for k in range(3): add(T("st_leave") + 0.15 + k * 0.5, "horn", horn(rr(), 1.0, 0.4), -4, -0.2)
    # the countryside
    add(T("vill_wide") + 0.3, "moo", KA.moo(rr(), 0.8, 1.0), -10, 0.4); add(T("vill_wide") + 1.6, "well pulley", G.creak(0.7, rr()), -13, -0.4); add(T("vill_pack") + 0.3, "bag", KA.rustle(rr(), 0.7, 0.6), -11)
    add(T("title") + 0.05, "title chime", KA.shimmer(rr(), 0.8), -8)
    for k, nm in enumerate(["G5", "B5", "D6", "G6"]): add(T("title") + 0.25 + k * 0.1, "title", I.glock(F_(mid(nm)), 0.5, rr(), 0.9), -9)
    add(T("stop_wide") + 0.5, "tea glasses", G.clink(rr()), -12, -0.4); add(T("stop_wide") + 1.4, "tea glasses", G.clink(rr()), -13, -0.3)
    for k in range(4): add(T("go_fields") + 1.2 + k * 0.32 + (k % 2) * 0.08, "quack", quack(rr(), 0.9), -8, 0.4)
    for k in range(3): add(T("s5_1") + 0.6 + k * 0.5, "quack", quack(rr(), 0.7), -13, 0.5)
    for k in range(5): add(T("go_cart") + 0.2 + k * 0.45, "bullock bell", KA.bell(rr(), 0.6, 1320), -11, -0.3)
    add(T("go_cart") + 0.4, "cart creak", G.creak(1.2, rr()), -12, -0.3); add(T("dh_arrive") + 0.6, "stove", KA.sizzle(2.0, rr(), 0.7), -13, 0.4); add(T("dh_smile"), "tea glasses", G.clink(rr()), -11, 0.3)
    add(T("dh_search") + 0.2, "search steps", steps(6, rr(), 0.32, 0.8), -11)
    for k in range(4): add(T("br_goats") + 0.2 + k * 0.5, "bleat", KA.bleat(rr(), 0.9, 400 + (k % 2) * 60, 0.6), -7, -0.3 + k * 0.2)
    for k in range(3): add(T("br_herd") + 0.2 + k * 0.4, "bleat", KA.bleat(rr(), 0.8, 440, 0.5), -9, 0.2)
    add(T("br_herd") + 0.1, "running", steps(7, rr(), 0.16, 0.8), -11, 0.4); add(T("rn_work") + 0.3, "dragging", KA.rustle(rr(), 0.9, 1.6), -8); add(T("rn_work") + 1.8, "dragging", KA.rustle(rr(), 0.9, 1.2), -9, 0.3)
    add(T("rn_heave") + 0.3, "heave", G.creak(1.6, rr(), 60, 110), -6); add(T("rn_heave") + 1.9, "branch slides", G.timber_tear(rr(), 0.8), -6); add(T("rn_heave") + 0.2, "hup", G.oof(rr(), "oof"), -9)
    for k in range(3): add(T("tw_pass") + 0.4 + k * 0.85, "temple bell", KA.bell(rr(), 0.8, 660), -9, -0.4)
    for k in range(2): add(T("tw_pass") + 0.9 + k * 0.6, "cycle bell", KA.ding(rr(), 0.6, 2100), -12, 0.5)
    for sid in [2, 3, 5, 7, 8, 11, 12]: add(max(0, SCT(sid) - 0.15), "whoosh", G.whoosh(0.5, rr(), 0.25, 400, 2600), -12)
    return C
def beds():
    Bd = []; birds = lambda d, den=0.5: st(G.bird_chirps(d, rr(), den)) if np.ndim(G.bird_chirps(0.5, rr(), den)) == 1 else G.bird_chirps(d, rr(), den)
    def seg(a, b, name, x, lu): Bd.append((a, name, x[:, : ns(b - a)], lu))
    mv = [("open_bus", "title", False), ("stop_arrive", "stop_arrive", False), ("go_start", "go_start", True), ("go_move", "go_pass", False), ("dh_arrive", "dh_arrive", False), ("s6_12", "s6_12", False), ("br_clouds", "br_goats", False),
          ("s7_3", "br_munni", True), ("rv_go", "how_smile", False), ("rn_rain", "rn_rain", False), ("rn_horn", "s10_3", True), ("s10_7", "rn_smile", True), ("tw_sun", "tw_town", False), ("st_enter", "st_stop", False), ("s12_1", "st_laugh", True), ("st_leave", "st_leave", False)]
    for a, b, idle in mv:
        t0, t1 = T(a), (T(b) if a != b and b == "title" else E(b)); seg(t0, t1, "engine idle" if idle else "engine", engine(t1 - t0, rr(), 1.0, idle), -19 if idle else -15)
    seg(T("title"), SCT(4), "morning birds", loop(lib("ramu_monkey_doctor/audio/sfx/morning_birds.wav"), SCT(4) - T("title")), -18)
    seg(SCT(5), SCT(7), "field birds", birds(SCT(7) - SCT(5), 0.4), -22); seg(SCT(10), T("tw_sun", 0.6), "rain", loop(lib("ramu_monkey_doctor/audio/sfx/rain_soft.wav"), T("tw_sun", 0.6) - SCT(10)), -13)
    seg(T("tw_pass"), DUR - 0.3, "market and bus stand", loop(lib("ramu_jungle/audio/sfx/crowd_murmur_v1.wav"), DUR - 0.3 - T("tw_pass")), -19)
    seg(T("dh_arrive"), T("dh_board"), "dhaba chatter", loop(lib("ramu_jungle/audio/sfx/crowd_murmur_v2.wav"), T("dh_board") - T("dh_arrive")), -22)
    return Bd

def limiter(x, ceil_db, look=0.004, rel=0.08):
    up = signal.resample_poly(x, 4, 1, axis=1); pk = np.max(np.abs(up), axis=0).reshape(-1, 4).max(axis=1)[: x.shape[1]]
    g = np.minimum(1.0, dbg(ceil_db) / np.maximum(pk, 1e-9)); Lk = ns(look); g = ndimage.minimum_filter1d(g, 2 * Lk + 1)
    a = np.exp(-1 / (rel * SR)); sm = np.empty_like(g); v = 1.0
    for i in range(len(g)):
        v = g[i] if g[i] < v else a * v + (1 - a) * g[i]; sm[i] = v
    return x * sm[None, :], sm

def main():
    v, sr = read_wav(os.path.join(ROOT, "voice", "voice.wav")); assert sr == SR, sr
    voice = np.zeros((2, N)); vv = st(v[0] if v.ndim == 2 and v.shape[0] == 1 else v) if (v.ndim == 1 or v.shape[0] == 1) else v; voice[:, : min(N, vv.shape[1])] = vv[:, :N]
    vI = integrated(voice); print(f"voice {vI:.2f} LUFS, film {DUR:.1f} s")
    phr = [(c["f"] / FPS, c["e"] / FPS) for c in CAPS]
    mus, notes = build_bgm(sections())
    # each music section sits 12 LU under the voice, then ducks 2 dB more while someone speaks
    gain = np.full(N, np.nan)
    for t0, t1, name, vel in sections():
        i0, i1 = ns(t0), min(N, ns(t1 + 0.25)); cur = integrated(mus[:, i0:i1])
        if np.isfinite(cur): gain[i0:i1] = dbg(vI - 12.0 - cur + (vel - 0.85) * 4)
    # between sections (note tails ring on) keep the gain of the section before; a gap left at 1.0 was 10 dB too loud
    idx = np.where(~np.isnan(gain), np.arange(N), 0); np.maximum.accumulate(idx, out=idx); gain = gain[idx]; gain[np.isnan(gain)] = np.nanmedian(gain)
    duck = np.zeros(N)
    for a, b in phr: duck[ns(max(0, a - 0.06)): ns(b + 0.12)] = 1
    duck = ndimage.uniform_filter1d(duck, ns(0.14))
    mus = mus * (ndimage.uniform_filter1d(gain, ns(0.3)) * dbg(-2.0 * duck))[None, :]; mus = convolve_st(mus, make_ir(1.1, 7, hf=0.8)) * 0.18 + mus
    sfx = np.zeros((2, N)); log = []; ir = make_ir(0.8, 11, hf=0.7)
    for (t, name, x, lu, p) in cues():
        x = np.asarray(x, float); xs = pan(x, p) if x.ndim == 1 else x; cur = momentary_max(xs) if xs.shape[1] > ns(0.45) else 20 * np.log10(np.sqrt(np.mean(xs ** 2)) + 1e-9) + 3
        if not np.isfinite(cur) or t < 0 or t > DUR - 0.05: continue
        xs = xs * dbg(vI + lu + SFX_DB - cur + 6); xs = xs + convolve_st(xs, ir)[:, : xs.shape[1]] * 0.12; place(sfx, xs, t); log.append((t, name, lu, p))
    for (t, name, x, lu) in beds():
        cur = integrated(x)
        if np.isfinite(cur): place(sfx, x * dbg(vI + lu - cur), t); log.append((t, "BED " + name, lu, 0.0))
    sfx = sfx * dbg(-2.5 * duck)[None, :]
    # per-phrase adaptive duck: every spoken phrase stays at least 11 dB above the music and the effects
    rms = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
    for _ in range(4):
        em, es = np.zeros(N), np.zeros(N)
        for a, b in phr:
            i0, i1 = ns(max(0, a - 0.03)), ns(b + 0.03); vr = rms(voice[:, i0:i1])
            em[i0:i1] = np.minimum(em[i0:i1], min(0.0, vr - rms(mus[:, i0:i1]) - 11.5)); es[i0:i1] = np.minimum(es[i0:i1], min(0.0, vr - rms(sfx[:, i0:i1]) - 11.5))
        em = ndimage.uniform_filter1d(ndimage.minimum_filter1d(em, ns(0.08)), ns(0.08)); es = ndimage.uniform_filter1d(ndimage.minimum_filter1d(es, ns(0.08)), ns(0.08))
        mus, sfx = mus * dbg(em)[None, :], sfx * dbg(es)[None, :]
    mix0 = voice + mus + sfx; G0 = TARGET_LUFS - integrated(mix0)
    for _ in range(6):
        y, gr = limiter(mix0 * dbg(G0), CEIL_DBTP); Lm = integrated(y)
        if abs(Lm - TARGET_LUFS) < 0.03: break
        G0 += TARGET_LUFS - Lm
    fo = ns(1.2); y[:, -fo:] *= np.linspace(1, 0, fo) ** 1.5       # the picture fades to black: so does the sound
    write_wav(os.path.join(HERE, "mix.wav"), y)
    for nm, s in [("music", mus), ("sfx", sfx)]: write_wav(os.path.join(HERE, f"stem_{nm}.wav"), s * dbg(G0))
    gv, gb = voice * dbg(G0), (mus + sfx) * dbg(G0); mg = np.array([rms(gv[:, ns(a): ns(b)]) - rms(gb[:, ns(a): ns(b)]) for a, b in phr])
    with open(os.path.join(HERE, "cues.md"), "w") as f:
        f.write(f"# Gaon ki bus: soundtrack cue sheet\n\nmix.wav {DUR:.2f} s, {integrated(y):.1f} LUFS, true peak {true_peak(y):.2f} dBTP, LRA {lra(y):.1f}\n\nvoice vs bed per phrase: median {np.median(mg):.1f} dB, 10th pct {np.percentile(mg, 10):.1f}, min {mg.min():.1f}\n\n## Music\n")
        for t, s in notes: f.write(f"- {t:7.2f} s  {s}\n")
        f.write("\n## Effects and beds\n\n| time s | cue | LU vs voice | pan |\n|---|---|---|---|\n")
        for t, name, lu, p in sorted(log): f.write(f"| {t:.2f} | {name} | {lu:+.0f} | {p:+.1f} |\n")
    print(f"mix {integrated(y):.2f} LUFS, TP {true_peak(y):.2f}, music {integrated(mus * dbg(G0)):.1f}, sfx {integrated(sfx * dbg(G0)):.1f}, {len(log)} cues; phrase margin median {np.median(mg):.1f} dB, p10 {np.percentile(mg, 10):.1f}, min {mg.min():.1f}")

if __name__ == "__main__":
    main()
