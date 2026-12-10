#!/usr/bin/env python3
"""cues.py: the sound cue sheet, keyed to SCENE ids (never shot ids or absolute time). Applies amb / music / sfx to story.json
through tools/sp.py (locked). sfx entries are "name@seconds-after-scene-start:dB" (negative seconds = lead-in before the scene).
Run: cues.py [--dry]"""
import json, os, sys
P = "/Volumes/Learning/KevitChannel2DAnimation/Projects/simulia-hooch"
sys.path.insert(0, os.path.join(P, "tools"))
from sp import edit, scene

# bed gains (dB over the mixer's -34 LUFS base), set so each bed sits 13-16 dB under the voice while it speaks
MO, FD, DU, DB, NI, AF, FO, WE, WC, OF, MD = ("village_morning:+8", "field_day:+7", "village_dusk:+7", "dusk_blur:+8", "village_night:+8.5",
                                             "village_afternoon:+8", "forest_night:+7.5", "ward_ecg:+7.5", "ward_corridor:+7", "office_room:+10", "map_drone:+7.5")
NI3 = NI
# Spot-effect trim. The mixer peak-normalises every clip to -14 dBFS, so a clip of footsteps (RMS 27 dB under its peak) would sit
# 15 dB quieter than a sustained engine at the same dB value. Each clip therefore gets an automatic trim from its own
# active-RMS-to-peak ratio (0.6 of the gap to -14 dB, limited to -6..+9 dB, +1.6 overall), plus the tuned extras below.
NOAUTO = {"impact_low", "riser_card", "siren_arrive", "siren_far_pass", "truck_a", "truck_b", "truck_far", "ambulance_idle",
          "keypad_108", "bell_temple", "wood_creak", "heartbeat_thump", "swell_down", "siren_approach", "ambulance_siren"}
EXTRA = {"door_slam": 0, "lamp_ping": -4, "dtmf_helpline": -2, "phone_ring_far": -2, "glass_clink": -2, "bulb_buzz": -2, "bicycle_bell": -2,
         "koel": -3, "owl": -2, "rooster": -3, "crows": -2, "hens": -2, "cow_far": -1, "cow_moo": -1, "dog_far": -1, "retch": 0}
INS = -15.0     # inserts (a few seconds of a bed layered over the scene bed) sit at bed level, not at hit level

def M(cue, gain, fade_in=2.0, **kw): return {"cue": cue, "gain": gain, "fade_in": fade_in, **kw}

CUES = {
 "S001": dict(amb=MO, music=M("tense_pulse", -9.5, 0.3), sfx=["rooster@0.05:-6", "gate_creak@0.7:-8", "swell_down@1.9:-6", "heartbeat_thump@2.3:-4", "koel@3.0:-12"]),
 "S002": dict(amb=DU, sfx=["dog_far@1.0:-10", "cloth_swish@0.5:-14"]),
 "S003": dict(amb=NI3, music=M("crisis_theme", -8.5, 1.5),
              sfx=["impact_low@0.0:+1", "pin_tick_a@0.7:-4", "pin_tick_b@1.1:-4", "pin_tick_c@1.5:-4", "pin_tick_a@1.9:-4",
                   "pin_tick_b@2.7:-8", "pin_tick_a@3.2:-8", "pin_tick_c@3.7:-8", "pin_tick_b@4.2:-8", "pin_tick_a@4.7:-8",
                   "slippers@4.9:-8", "cart_short@6.0:-10", "clay_lamps@7.4:-8", "tape_rip@9.8:-8", "paper_rustle@10.3:-8"]),
 "S004": dict(amb=MO, sfx=["pouch_crinkle@0.3:-6", "glass_clink@2.6:-4"]),
 "S005": dict(amb=NI3, sfx=["keypad_108@0.5:-8", "siren_arrive@0.1:-6", "cloth_swish@5.2:-14"]),
 "S006": dict(amb=MO, music=M("tense_pulse", -9.5, 1.0), sfx=["koel@0.2:-8", "cloth_swish@0.9:-12"]),
 "S007": dict(amb=MO, sfx=["steps_walk_dirt@0.1:-12", "bicycle_bell@1.2:-6", "cow_far@2.4:-12", "sickle_short@3.1:-6"]),
 "S103": dict(amb=DU, music=M("tanpura_warm", -9, 2.0),
              sfx=["crows@0.0:-10", "dog_far@0.8:-12", "steps_group@0.2:-10", "bicycle_bell@1.8:-8", "bulb_buzz@3.1:-6", "tea_glass@3.5:-8", "pouch_crinkle@5.0:-6"]),
 "S104": dict(amb=NI, sfx=["gate_creak@0.4:-8", "steps_slow_yard@0.6:-10", "pouch_crinkle@1.7:-8", "water_bucket@2.4:-8"]),
 "S105": dict(amb=NI, sfx=["page_turn@0.3:-10"]),
 "S106": dict(amb=NI, sfx=["dog_far@0.5:-14"]),
 "S201": dict(amb=MO, sfx=["hens@0.1:-10", "pouch_crinkle@0.7:-8", "fire_crackle@0.2:-22", "koel@2.4:-10"]),
 "S202": dict(amb=MO, sfx=["pouch_crinkle@0.2:-8", "broom_sweep@2.2:-10", "ins_field_day@2.7:-3", "sickle_short@3.2:-9", "sickle_short@5.5:-9",
                           "clock_hours@7.2:-8", "hens@8.0:-12", "broom_sweep@8.3:-12"]),
 "S203": dict(amb=FD, sfx=["groan@1.0:-8", "retch@3.0:-4", "steps_run_dirt@4.0:-12"]),
 "S204": dict(amb=AF, music=M("dread_heartbeat", -10.5, 2.5), sfx=["glass_clink@1.2:-8", "groan@2.0:-12"]),
 "S205": dict(amb=DU, sfx=["wood_creak@0.2:-10", "breath_heavy@0.0:-5", "hand_fan@0.3:-10", "match_strike@1.4:-5", "ins_blur@3.0:-4", "heartbeat_thump@3.0:-6"]),
 "S206": dict(amb=DB, sfx=["fire_crackle@0.3:-20", "breath_heavy@0.3:-12"]),
 "S207": dict(amb=DB, sfx=["breath_heavy@0.2:-12", "cloth_rustle@0.9:-12"]),
 "S208": dict(amb=DU, music=M("crisis_theme", -8, 1.0), sfx=["steps_run_dirt@0.0:-4", "can_clank@1.9:-4", "bicycle_bell@1.2:-14"]),
 "S209": dict(amb=DU, sfx=["keypad_108@2.4:-10"]),
 "S210": dict(amb=NI, sfx=["siren_arrive@-3.4:-4", "ambulance_idle@1.8:-8", "door_slam@2.55:-6"]),
 "S211": dict(amb=NI, sfx=["steps_slow_yard@1.4:-8", "door_slam@2.95:-6"]),
 "S212": dict(amb=WE, music=M("ward_drone", -9, 1.5), sfx=["steps_ward@0.2:-8"]),
 "S213": dict(amb=WE, sfx=["cloth_rustle@1.8:-14"]),
 "S214": dict(amb=WE, sfx=["gasp@3.0:-8"]),
 "S215": dict(amb=WE, sfx=["torch_click@0.3:-4", "pen_scratch@2.3:-8"]),
 "S216": dict(amb=WE, sfx=["cloth_rustle@0.3:-12"]),
 "S217": dict(amb=WE, sfx=["cloth_rustle@0.5:-14", "heartbeat_thump@6.3:-6"]),
 "S108": dict(amb=NI, music=M("stone_epigraphy", -7.5, 2.0),
              sfx=["bell_temple@0.3:-14", "match_strike@0.8:-6", "clay_lamps@2.0:-6", "ins_office@5.1:-5", "page_turn@5.9:-8"]),
 "S300": dict(amb=FO, music=M("march_theme", -8, 1.5, start=9.0), sfx=["riser_card@-1.6:-7", "impact_low@0.05:0", "owl@1.4:-12"]),
 "S301": dict(amb=WC, sfx=["tea_glass@1.9:-10"]),
 "S302": dict(amb=OF, sfx=["paper_rustle@0.3:-6", "pin_tick_a@1.8:-6", "pin_tick_b@2.7:-6", "pin_tick_c@3.6:-6", "file_thud@5.5:-6"]),
 "S303": dict(amb=FO, sfx=["truck_a@0.1:-3", "truck_far@5.0:-13", "owl@4.0:-14"]),
 "S304": dict(amb=FO, sfx=["ins_office@4.2:-6", "file_thud@5.6:-8", "tape_rip@8.3:-8"]),
 "S305": dict(amb=WC, sfx=["tea_glass@1.5:-14", "cloth_rustle@2.6:-14"]),
 "S306": dict(amb=OF, music=M("march_theme", -8, 2.0, start=27.0), sfx=["phone_ring_far@2.5:-16", "plate_flip_a@0.5:-6", "plate_flip_b@0.85:-6", "plate_flip_a@1.2:-6", "plate_flip_b@1.55:-6",
                           "plate_flip_a@1.9:-6", "plate_flip_b@2.25:-6", "plate_flip_a@2.6:-6"]
                    + [f"sheet_lay@{4.5 + 0.3 * i:.1f}:-8" for i in range(11)] + ["stamp@7.6:-4"]),
 "S307": dict(amb=FO, sfx=["torch_click@0.2:-6", "owl@2.8:-10"]),
 "S308": dict(amb=OF, sfx=["file_thud@0.6:-8", "file_thud@1.4:-8", "file_thud2@2.0:-8", "calendar_flip@3.2:-6", "file_thud@5.2:-8"]),
 "S309": dict(amb=WC, sfx=["paper_rustle@0.4:-12", "newspaper_tap@1.8:-8"]),
 "S400": dict(amb=OF, music=M("legacy_theme", -7.5, 2.0), sfx=["riser_card@-1.6:-7", "impact_low@0.05:0", "paper_b@1.5:-10"]),
 "S401": dict(amb=OF, sfx=["paper_rustle@0.3:-8", "calendar_flip@2.2:-8", "file_thud@3.3:-10", "ins_village_night@4.2:-4", "match_strike@4.9:-8", "clay_lamps@6.2:-8"]),
 "S402": dict(amb=MD, sfx=["lamp_ping@0.8:-4", "lamp_ping@1.0:-6", "lamp_ping@1.25:-6", "lamp_ping@1.5:-8"]
                    + [f"pin_tick_{'abc'[i % 3]}@{3.0 + 0.6 * i:.1f}:-8" for i in range(5)] + ["lamp_ping@6.2:-4"]
                    + [f"pin_tick_{'bca'[i % 3]}@{8.4 + 0.6 * i:.1f}:-8" for i in range(4)]
                    + ["lamp_ping@11.2:-2", "lamp_ping@11.4:-4", "lamp_ping@11.6:-4", "lamp_ping@11.85:-6", "impact_low@11.2:-12"]),
 "S403": dict(amb=AF, sfx=["crowd_short@0.0:-8", "newspaper_tap@0.5:-12", "crows@1.5:-14"]),
 "S407": dict(amb=OF, sfx=["file_thud@1.4:-10", "file_thud@5.0:-10", "paper_b@5.2:-12"]),
 "S406": dict(amb=WE, music=M("ward_drone", -9, 2.0), sfx=["drip_plink@0.8:-6", "drip_plink@2.9:-6", "drip_plink@4.5:-6", "sigh@1.5:-14"]),
 "S408": dict(amb=NI, music=M("tense_pulse", -9.5, 1.5), sfx=["paper_b@0.4:-10", "steps_walk_dirt@3.0:-8", "pouch_crinkle@3.2:-12", "dog_far@4.0:-12", "door_creak@4.6:-8"]),
 "S500": dict(amb=NI, music=M("steady_pulse", -9, 1.5), sfx=["riser_card@-1.6:-7", "impact_low@0.05:0", "match_strike@1.2:-10"]),
 "S501": dict(amb=NI, sfx=["groan@0.6:-8", "cloth_rustle@2.0:-14", "gasp@2.6:-10", "breath_heavy@4.6:-6", "steps_run_dirt@7.7:-8", "keypad_108@8.7:-10"]),
 "S502": dict(amb=MO, sfx=["rooster@0.1:-6", "cloth_swish@0.5:-10", "koel@1.5:-10", "can_clank@2.4:-12", "keypad_108@5.0:-8", "gate_creak@5.9:-6"]),
 "S503": dict(amb=MO, sfx=["hens@0.2:-12", "can_clank@1.9:-8"]),
 "S504": dict(amb=WE, sfx=["cart_short@0.1:-6", "torch_click@2.6:-8", "sheet_rustle@3.8:-12", "drip_plink@5.6:-6"]),
 "S506": dict(amb=DU, sfx=["crows@0.0:-12", "bicycle_bell@0.5:-12", "dtmf_helpline@3.8:-6", "lamp_on@9.6:-8"]),
 "S507": dict(amb=WC, music=M("puri_dawn", -10, 3.0), sfx=["heartbeat_thump@0.0:-6", "door_ward@0.3:-6", "koel@0.6:-10"]),
 "S508": dict(amb=WE, sfx=["sigh@2.1:-8", "sheet_rustle@3.6:-10"]),
 "S509": dict(amb=MO, sfx=["rooster@0.0:-8", "page_turn@0.4:-8", "hand_pump@1.0:-12", "koel@2.2:-10"]),
 "S510": dict(amb=MO, sfx=["page_turn2@1.0:-14", "cow_moo@2.0:-8"]),
 "S511": dict(amb=MO, sfx=["hens@0.3:-12", "cloth_rustle@1.0:-14", "rooster@3.4:-10", "crows@6.0:-14"]),
 "S512": dict(amb=MO, sfx=["steps_slow_yard@0.3:-10", "match_strike@1.8:-6", "siren_far_pass@2.5:-9", "page_turn2@5.0:-10"]),
 "S513": dict(amb=MO, sfx=["steps_group@0.2:-8", "cloth_rustle@2.2:-14"]),
 "S900": dict(amb="village_morning:+7", music=M("puri_dawn", -8, 1.0), sfx=["koel@1.2:-10", "rooster@3.2:-10", "bicycle_bell@6.0:-10", "cow_far@8.0:-10"]),
 "S901": dict(amb="village_morning:+7", sfx=["hand_pump@1.2:-12", "hens@4.0:-12", "cow_moo@6.5:-9", "koel@8.5:-12", "bicycle_bell@10.0:-14"]),
}

def check():
    T = json.load(open(os.path.join(P, "web", "public", "timeline.json")))
    dur = {}
    for s in T["shots"]:
        sid = s["id"].rsplit("_", 1)[0]; a = dur.setdefault(sid, [s["t0"], s["t1"]]); a[0] = min(a[0], s["t0"]); a[1] = max(a[1], s["t1"])
    bad = []
    for sid, c in CUES.items():
        d = dur[sid][1] - dur[sid][0]
        for e in c.get("sfx", []):
            at = float(e.partition("@")[2].partition(":")[0])
            if at > d - 0.15: bad.append(f"{sid}: {e} (scene {d:.1f}s)")
    return bad

_rel = {}
def rel(name):
    """active RMS relative to the clip's peak, dB (frames within 25 dB of the loudest 50 ms)"""
    if name not in _rel:
        import numpy as np, soundfile as sf
        path = json.load(open(os.path.join(P, "docs", "sound.json")))["sfx"][name]
        y, sr = sf.read(path, always_2d=True); m = y.mean(1); pk = np.abs(y).max()
        hop = int(0.05 * sr); n = len(m) // hop
        e = np.sqrt(np.mean(m[:n * hop].reshape(n, hop) ** 2, axis=1)) + 1e-9
        ed = 20 * np.log10(e / pk); act = e[ed > ed.max() - 25]
        _rel[name] = 20 * np.log10(np.sqrt(np.mean(act ** 2)) / pk)
    return _rel[name]

ALLOW = {"impact_low": 1.5, "siren_far_pass": 1.5, "truck_far": 0.6, "ambulance_idle": 3.4, "door_slam": 0.35, "owl": 0.6, "gate_creak": 0.6}
_dur = {}
def scene_dur(sid):
    if not _dur:
        T = json.load(open(os.path.join(P, "web", "public", "timeline.json")))
        for sh in T["shots"]:
            k = sh["id"].rsplit("_", 1)[0]; a = _dur.setdefault(k, [sh["t0"], sh["t1"]]); a[0] = min(a[0], sh["t0"]); a[1] = max(a[1], sh["t1"])
    return _dur[sid][1] - _dur[sid][0]

def ensure_cut(S, name, cap):
    """clip `name` cut to `cap` seconds with a short fade-out, so foley never runs on into the next scene; returns the registered name"""
    import numpy as np, soundfile as sf
    ms = int(round(cap * 20)) * 50                    # 50 ms grid keeps the number of derived files small
    cname = f"{name}_c{ms}"
    out = os.path.join(P, "voice", "sfx", "cut", cname + ".wav")
    if cname not in S["sfx"] or not os.path.exists(out):
        y, sr = sf.read(S["sfx"][name], always_2d=True)
        y = y[: int(ms / 1000 * sr)].copy()
        f = min(int(0.3 * sr), len(y) // 2)
        y[-f:] *= np.linspace(1, 0, f)[:, None]
        os.makedirs(os.path.dirname(out), exist_ok=True)
        sf.write(out, y, sr, subtype="PCM_24")
        S["sfx"][cname] = out
    return cname

def trimmed(e, sid=None, S=None):
    name, _, rest = e.partition("@")
    at, _, g = rest.partition(":")
    g = float(g or 0)
    if name.startswith("ins_"): g = INS
    elif name not in NOAUTO: g += max(-6.0, min(9.0, 0.6 * (-14.0 - rel(name)))) + 1.6 + EXTRA.get(name, 0)
    if sid and S is not None and float(at) >= 0:
        import soundfile as sf
        info = sf.info(S["sfx"][name]); L = info.frames / info.samplerate
        cap = scene_dur(sid) - float(at) + ALLOW.get(name, 0.25)
        if L > cap + 0.05 and cap > 0.4:
            name = ensure_cut(S, name, cap)
    return f"{name}@{at}:{g:.1f}"

def apply():
    # the last music cue before the owner's song ends just before it, so nothing of ours runs into the song
    T = json.load(open(os.path.join(P, "web", "public", "timeline.json")))
    song_t = next(a["t"] for a in T["audio"] if a["kind"] == "song")
    CUES["S507"]["music"] = {**CUES["S507"]["music"], "until": round(song_t - 0.05, 3), "fade_out": 0.7}
    sp = os.path.join(P, "docs", "sound.json")
    S = json.load(open(sp))
    def f(s):
        for sid, c in CUES.items():
            sc = scene(s, sid)
            for k in ("amb", "music"):
                if k in c: sc[k] = c[k]
            if "sfx" in c: sc["sfx"] = [trimmed(e, sid, S) for e in c["sfx"]]
            else: sc.pop("sfx", None)
    edit(f)
    tmp = sp + ".tmp"; json.dump(S, open(tmp, "w"), indent=1, ensure_ascii=False); os.replace(tmp, sp)

if __name__ == "__main__":
    bad = check()
    print("cues past the end of their scene:", bad or "none")
    if "--dry" not in sys.argv:
        apply(); print("applied", len(CUES), "scenes")
