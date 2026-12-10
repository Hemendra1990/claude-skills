#!/usr/bin/env python3
"""register.py [--library]: add the new sounds to docs/sound.json (absolute paths into voice/sfx) and, with --library, copy the
keepers to Library/doc3d/sound/{amb,music,sfx} as mp3 and register them there (relative paths)."""
import json, os, subprocess, sys
P = "/Volumes/Learning/KevitChannel2DAnimation/Projects/simulia-hooch"
D = os.path.join(P, "voice", "sfx")
LIBR = "/Volumes/Learning/KevitChannel2DAnimation/Library/doc3d/sound"
amb = {k: f"bed_{k}.wav" for k in ["village_morning", "field_day", "village_dusk", "dusk_blur", "village_night", "village_afternoon",
                                    "forest_night", "ward_ecg", "ward_corridor", "office_room", "map_drone"]}
music = {k: f"music_{k}.wav" for k in ["tense_pulse", "tanpura_warm", "dread_heartbeat", "ward_drone", "steady_pulse"]}
spots = ["rooster", "cow_far", "cow_moo", "dog_far", "koel", "hand_pump", "sickle_cuts", "sickle_short", "bicycle_bell", "retch", "groan",
         "breath_heavy", "steps_run_dirt", "steps_walk_dirt", "steps_group", "steps_ward", "truck_away", "paper_rustle", "paper_b",
         "calendar_flip", "page_turn", "page_turn2", "pen_scratch", "pen_scratch2", "stamp", "file_thud", "file_thud2", "match_strike",
         "clay_lamps", "slippers", "cart_wheels", "cart_short", "truck_a", "truck_b", "truck_far", "tea_glass", "door_ward", "crowd_murmur", "crowd_short", "door_slam",
         "ambulance_idle", "gate_creak", "pouch_crinkle", "cloth_swish", "hand_fan", "water_bucket", "door_creak", "steps_slow_yard",
         "siren_approach", "sigh", "gasp", "sheet_rustle", "hens", "crows", "owl"]
sfx = {k: f"sfx_{k}.wav" for k in spots}
sfx.update({"impact_low": "sting_impact_low.wav", "riser_card": "sting_riser_card.wav", "heartbeat_thump": "sting_heartbeat.wav",
            "swell_down": "sting_swell_down.wav", "pin_tick_a": "pin_tick_a.wav", "pin_tick_b": "pin_tick_b.wav", "pin_tick_c": "pin_tick_c.wav",
            "lamp_ping": "lamp_ping.wav", "glass_clink": "glass_clink.wav", "torch_click": "torch_click.wav", "dtmf_helpline": "dtmf_helpline.wav",
            "tape_rip": "tape_rip.wav", "bulb_buzz": "bulb_buzz.wav", "clock_hours": "clock_hours.wav", "phone_ring_far": "phone_ring_far.wav",
            "can_clank": "can_clank.wav", "lamp_on": "lamp_on.wav", "plate_flip_a": "plate_flip_a.wav", "plate_flip_b": "plate_flip_b.wav",
            "sheet_lay": "sheet_lay.wav", "newspaper_tap": "newspaper_tap.wav", "cloth_rustle": "cloth_rustle.wav", "drip_plink": "drip_plink.wav",
            "siren_arrive": "sfx_siren_arrive.wav", "siren_far_pass": "sfx_siren_far_pass.wav", "ins_field_day": "ins_field_day.wav",
            "ins_office": "ins_office.wav", "ins_village_night": "ins_village_night.wav", "ins_forest_night": "ins_forest_night.wav",
            "ins_blur": "ins_blur.wav"})
for grp in (amb, music, sfx):
    for k, f in grp.items():
        assert os.path.exists(os.path.join(D, f)), f
path = os.path.join(P, "docs", "sound.json")
S = json.load(open(path))
for key, grp in (("amb", amb), ("music", music), ("sfx", sfx)):
    for k, f in grp.items(): S[key][k] = os.path.join(D, f)
tmp = path + ".tmp"; json.dump(S, open(tmp, "w"), indent=1, ensure_ascii=False); os.replace(tmp, path)
print("project sound.json:", {k: len(v) for k, v in S.items()})
if "--library" in sys.argv:
    lp = os.path.join(LIBR, "sound.json"); L = json.load(open(lp))
    for key, grp, sub in (("amb", amb, "amb"), ("music", music, "music"), ("sfx", sfx, "sfx")):
        for k, f in grp.items():
            if key == "sfx" and k.startswith("ins_"): continue          # inserts are cut from beds, not stand-alone sounds
            name = f"simulia_{k}" if key != "sfx" else f"simulia_{k}"
            dst = os.path.join(LIBR, sub, name + ".mp3")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(D, f), "-ar", "48000", "-c:a", "libmp3lame", "-b:a", "256k", dst], check=True)
            L[key][name] = f"{sub}/{name}.mp3"
    tmp = lp + ".tmp"; json.dump(L, open(tmp, "w"), indent=1, ensure_ascii=False); os.replace(tmp, lp)
    print("library sound.json:", {k: len(v) for k, v in L.items()})
