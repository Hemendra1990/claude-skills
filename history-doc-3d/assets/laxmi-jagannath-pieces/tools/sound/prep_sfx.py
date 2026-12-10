#!/usr/bin/env python3
"""prep_sfx.py: generated spot clips -> trimmed hit-ready files. Originals are kept in voice/sfx/raw/ (credits were spent on them).
Leading silence is cut so the first sound lands on the cue time; tails get a short fade; a few multi-event clips are sliced."""
import os, shutil
import numpy as np, soundfile as sf
D = "/Volumes/Learning/KevitChannel2DAnimation/Projects/laxmi-jagannath-untold/voice/sfx"
RAW = os.path.join(D, "raw"); os.makedirs(RAW, exist_ok=True)
# name: (start, end) of the clip to keep (seconds in the generated file); None end = to the last audible sound + 0.3
CUT = {
 "rooster": (0.15, None), "cow_far": (0.3, None), "cow_moo": (0.0, None), "dog_far": (0.0, 2.3), "koel": (0.35, None),
 "hand_pump": (0.0, None), "sickle_cuts": (0.0, None), "sickle_short": ("sickle_cuts", 0.0, 2.8), "bicycle_bell": (0.0, None),
 "retch": (0.0, 2.7), "groan": (0.0, None), "breath_heavy": (0.2, None),
 "steps_run_dirt": (0.0, None), "steps_walk_dirt": (0.0, None), "steps_group": (0.0, None), "steps_ward": (0.0, None),
 "truck_away": (0.0, None),
 "paper_rustle": (0.65, 2.3), "paper_b": ("paper_rustle", 2.35, 3.95), "calendar_flip": (0.25, None), "page_turn": (0.35, 1.7),
 "page_turn2": ("page_turn", 1.7, 3.0), "pen_scratch": (0.0, 2.6), "pen_scratch2": ("pen_scratch", 1.85, 2.4),
 "stamp": (1.15, 1.9), "file_thud": (0.0, 1.3), "file_thud2": ("file_thud", 2.4, 4.0),
 "match_strike": (0.0, None), "clay_lamps": (0.62, None), "slippers": (0.0, None), "cart_wheels": (0.2, None),
 "tea_glass": (0.0, 2.6), "door_ward": (1.5, None), "crowd_murmur": (0.0, None), "door_slam": (0.0, 1.5),
 "ambulance_idle": (0.0, None), "gate_creak": (0.0, 3.6), "pouch_crinkle": (0.0, 2.9), "cloth_swish": (0.0, None),
 "hand_fan": (0.45, None), "water_bucket": (0.0, None), "door_creak": (0.0, None), "steps_slow_yard": (0.0, None),
 "siren_approach": (0.65, None), "sigh": (0.0, None), "gasp": (0.35, None), "sheet_rustle": (0.0, None),
 "truck_a": ("truck_away", 0.0, 3.7), "truck_far": (0.0, 5.2), "truck_b": ("truck_away", 4.0, 7.9), "crowd_short": ("crowd_murmur", 0.0, 4.2), "cart_short": ("cart_wheels", 0.2, 2.8),
 "hens": (0.0, None), "crows": (0.0, None), "owl": (0.58, None),
}
def fade_out(y, t):
    n = int(t * 48000); n = min(n, y.shape[0])
    y = y.copy(); y[-n:] *= np.linspace(1, 0, n)[:, None]; return y
for name, spec in CUT.items():
    srcname = name
    if isinstance(spec[0], str): srcname, a, b = spec
    else: a, b = spec
    src = os.path.join(D, "sfx_" + srcname + ".wav"); raw = os.path.join(RAW, "sfx_" + srcname + ".wav")
    if os.path.exists(src) and not os.path.exists(raw): shutil.copy(src, raw)
    if not os.path.exists(raw): print("missing", srcname); continue
    y, sr = sf.read(raw, always_2d=True)
    if b is None:
        m = y.mean(1); hop = 480; n = len(m) // hop
        e = 20 * np.log10(np.sqrt(np.mean(m[:n * hop].reshape(n, hop) ** 2, axis=1)) + 1e-9)
        aud = np.where(e > e.max() - 40)[0]
        b = min(len(m) / sr, (aud[-1] + 1) * hop / sr + 0.3)
    z = y[int(a * sr): int(b * sr)]
    z = fade_out(z, 0.08)
    z[: int(0.004 * sr)] *= np.linspace(0, 1, int(0.004 * sr))[:, None]
    sf.write(os.path.join(D, "sfx_" + name + ".wav") if not isinstance(spec[0], str) else os.path.join(D, "sfx_" + name + ".wav"), z, sr, subtype="PCM_24")
    print(f"{name}: {len(z) / sr:.2f}s")
