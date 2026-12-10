#!/usr/bin/env python3
"""design_md.py: writes docs/SOUND_DESIGN.md from the cue sheet (cues.py), the timeline and the measured mix."""
import json, os, sys
P = "/Volumes/Learning/KevitChannel2DAnimation/Projects/simulia-hooch"
sys.path.insert(0, os.path.join(P, "tools", "sound"))
import cues
T = json.load(open(os.path.join(P, "web", "public", "timeline.json")))
st = json.load(open(os.path.join(P, "docs", "story.json")))
start = {}
for s in T["shots"]:
    sid = s["id"].rsplit("_", 1)[0]; start.setdefault(sid, s["t0"])
WHERE = {
 "S001": "dawn yard, father leaves; shot 2 jumps to dusk blur", "S002": "dusk yard, father cannot see", "S003": "the record: map at night, ward steps, lamps, sealed folder",
 "S004": "dawn pouch / desk measure", "S005": "night phone call, 108 arrives", "S006": "dawn gate, 'I am fine'", "S007": "dawn lane to paddy",
 "S103": "dusk lane then night shed", "S104": "night yard, he comes home", "S105": "night yard, notebook", "S106": "night yard, promise",
 "S201": "misty morning yard", "S202": "yard, field, shadows (hours pass)", "S203": "midday field, vomits", "S204": "afternoon yard, cot",
 "S205": "dusk, breathing, match, blur shot", "S206": "dusk, blurred sight", "S207": "dusk, blurred sight", "S208": "dusk lane, she runs",
 "S209": "dusk yard, neighbour dials", "S210": "night lane, ambulance arrives", "S211": "night yard, carried out", "S212": "ward (cut from the doors)",
 "S213": "ward", "S214": "ward", "S215": "ward, torch and chart", "S216": "ward", "S217": "ward, end of act 2", "S108": "night lamps, then register desk",
 "S300": "CARD forest dusk", "S301": "ward bench, night", "S302": "inquiry table: map, pins, files", "S303": "forest track, truck drives away",
 "S304": "forest edge, then folders", "S305": "ward bench", "S306": "office desks, order sheets, stamp", "S307": "forest fork, torch",
 "S308": "hearing room, calendar", "S309": "ward bench", "S400": "CARD record shelf", "S401": "reply sheet, then 231 lamps",
 "S402": "map of the coast, lamp icons", "S403": "daytime lane corner", "S407": "record shelf, hearing room", "S406": "ward by day",
 "S408": "calendar, night lane", "S500": "CARD night yard", "S501": "night yard, symptoms acted", "S502": "the morning replayed",
 "S503": "yard, 108 call", "S504": "ward, drip and machine", "S506": "dusk lane, helpline call", "S507": "ward door, morning",
 "S508": "ward, he lives", "S509": "dawn veranda, notebook", "S510": "dawn veranda", "S511": "dawn yard, then lamps in mist", "S512": "dawn, ending image",
 "S513": "dawn, villagers arrive", "S900": "CARD dawn lane, sources", "S901": "CARD dawn lane, sources",
}
L = []
L.append("# SOUND DESIGN: Simulia hooch film\n")
L.append("Sound designer: helper D, 9 December 2026. Cue sheet source of truth: `tools/sound/cues.py` (applies `amb`, `music`, `sfx` to `docs/story.json` through `tools/sp.py`). "
         "Everything is keyed to SCENE ids and scene-relative seconds (`name@seconds:dB`; a negative second is a lead-in before the scene). Re-time after a restage by editing `cues.py` and running `tools/sound/rebuild.sh`.\n")
L.append("## How it is built\n")
L.append("- **Beds** (`amb`): one location- and time-correct bed under every non-song scene, switched at scene starts, looped by the mixer with a 2 s crossfade. "
         "Beds are 18-22 s ElevenLabs sound-effect generations (loop mode) and local composites; level set per scene with the `:+dB` suffix so each bed sits 13-16 dB under the voice while it speaks (about 12 dB in pauses, where the mixer lets it rise 4 dB).\n"
         "  - `village_morning` (koel, crows, sparrows, hens, far cow bell), `field_day` (cicadas + paddy rustle), `village_dusk` (crickets starting, crows roosting, far dog), `dusk_blur` (the same dusk seen through the father's blurred sight: softened plus a low airy layer, for S206-S207), "
         "`village_night` (crickets + frogs), `village_afternoon`, `forest_night` (wind in leaves + insects + owl), `ward_ecg` (ventilation hum, far murmur and footsteps + ECG monitor beep at 65 bpm + IV drip, loop aligned so the beep never doubles at the seam), `ward_corridor` (same room tone without monitor), `office_room` (fan, wall clock, pen, paper, far traffic), `map_drone` (low drone for the maps).\n"
         "  - Where a scene changes place between shots (the mixer only switches beds at scene starts) a 5-6.5 s insert of the other place's bed is laid over it (`ins_field_day`, `ins_office`, `ins_village_night`, `ins_blur`).\n")
L.append("- **Music**: continuous from frame 0 to the song, cross-faded (about 2.5 s) at each change, voice-over-music margin 13.6-14.2 LU. Shape: hook = synthesized `tense_pulse` (100 bpm sub pulse on a low drone) then library `crisis_theme` for the record; village backstory = synthesized `tanpura_warm` (tanpura on C with a soft Sa-Pa pad); "
         "S204-S207 `dread_heartbeat` (56 bpm lub-dub, drone, faint high tone); S208-S211 `crisis_theme` again (urgency); ward S212-S217 and S406 `ward_drone` (almost nothing: a breathing low pad and a soft bell every 11 s); S108 `stone_epigraphy`; act 3 `march_theme` (123 bpm, started past its quiet intro, restarted at S306 so it does not grow too loud), S400-S406 `legacy_theme`; "
         "S408 `tense_pulse` returns; act 4 from S500 synthesized `steady_pulse` (84 bpm, warm pad Am-F-C-G, soft kalimba arpeggio, 48 s crescendo = hope arriving) into `puri_dawn` at S507 (\"And that father?\") through S513; the song (S800) handles itself exactly as before; `puri_dawn` returns at S900.\n")
L.append("- **Stings**: every card (S300, S400, S500) = `riser_card` ending on the card start (lead-in of 1.6 s into the previous scene) + `impact_low`; the turn S003 = `impact_low`; S001 shot 2 time jump = `swell_down` + `heartbeat_thump`; S507 = a single heartbeat; S402 Simulia cluster = lamp pings + a soft impact.\n")
L.append("- **Foley**: spot clips are ElevenLabs sound effects trimmed to the first sound (originals kept in `voice/sfx/raw/`), small deterministic sounds are synthesized (pin ticks, lamp ping, glass clink, torch click, helpline DTMF, tape rip, bulb buzz, accelerating clock, far phone ring, can clank, lamp switch, plate flips, sheet lay, paper tap, cloth, drip). "
         "The mixer peak-normalises every spot clip, so `cues.py` adds an automatic trim per clip from its own RMS-to-peak ratio (footsteps would otherwise sit 15 dB under an engine); the dB values in this table are the values written into story.json after that trim.\n")
L.append("## Cue sheet (scene -> bed, music, hits)\n")
L.append("| Scene | Start | Place / time | Bed | Music | Hits (name@s:dB as in story.json) |\n|---|---|---|---|---|---|")
by = {s["id"]: s for s in st["scenes"]}
for sc in st["scenes"]:
    sid = sc["id"]
    if sid == "S800":
        L.append(f"| S800 | {start[sid]:.1f} | the owner's song | none (stops) | none (stops) | untouched: its own two bells from the previous work |"); continue
    m = sc.get("music")
    mus = "" if not m else (m if isinstance(m, str) else f"{m['cue']} ({m['gain']:+g} dB" + (f", from {m['start']:g} s" if m.get('start') else "") + ")")
    hits = ", ".join(sc.get("sfx", []) or [])
    L.append(f"| {sid} | {start[sid]:.1f} | {WHERE.get(sid, '')} | {sc.get('amb')} | {mus} | {hits} |")
L.append("\nShot-added hits from the picture helpers (`hits` on shots, e.g. `wood_creak`, `bell_temple`) are not in this table; they stay as the helpers set them.\n")
L.append("## Measured (verify, do not trust this paragraph: run `tools/sound/measure.py`)\n")
rp = "/Volumes/Learning/KevitChannel2DAnimation/Videos/Long/2026-12-09/simulia-hooch/drafts/mix/mix_report.txt"
L.append("```\n" + open(rp).read().strip() + "\n```\n")
L.append("## Files\n- New sounds and generation log: `voice/sfx/` (`gen_log.jsonl` lists every ElevenLabs sound-effect prompt, duration and credit estimate).\n- Scripts: `tools/sound/` (`gen_sfx.py`, `gen_batch.py`, `prep_sfx.py`, `synth.py`, `compose.py`, `register.py`, `cues.py`, `rebuild.sh`, `measure.py`).\n- Library copies for later films: `Library/doc3d/sound/{amb,music,sfx}/simulia_*.mp3`, registered in `Library/doc3d/sound/sound.json`; credits in `Library/doc3d/ASSET_CREDITS.md`.\n- ElevenLabs was used for sound effects only; no ElevenLabs music, voice or transcription service, and the song and the voice files were not touched.\n")
open(os.path.join(P, "docs", "SOUND_DESIGN.md"), "w").write("\n".join(L))
print("written", len(L), "lines")
