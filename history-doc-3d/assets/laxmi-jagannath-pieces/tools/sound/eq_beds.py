#!/usr/bin/env python3
"""eq_beds.py: EQ'd copies of three beds (sound-review fixes): nila_surf_hp70 (S101), simulia_village_afternoon_sh and rain_heavy_sh (S203, S516). Registers in docs/sound.json (project only)."""
import json, os, subprocess
P = "/Volumes/Learning/KevitChannel2DAnimation/Projects/laxmi-jagannath-untold"; D = P + "/voice/sfx"
sp = P + "/docs/sound.json"; S = json.load(open(sp))
J = {"nila_surf_hp70": ("nila_surf", "highpass=f=70:poles=2"),
     "simulia_village_afternoon_sh": ("simulia_village_afternoon", "highshelf=f=6000:g=-2"),
     "rain_heavy_sh": ("rain_heavy", "highshelf=f=6000:g=-2")}
for new, (src, flt) in J.items():
    out = f"{D}/{new}.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", S["amb"][src], "-af", flt, "-c:a", "pcm_s24le", out], check=True)
    S["amb"][new] = out; print(new, "<-", S["amb"][src].split("/")[-1], flt)
json.dump(S, open(sp + ".tmp", "w"), indent=1, ensure_ascii=False); os.replace(sp + ".tmp", sp)
