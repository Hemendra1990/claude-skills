# SOUND DESIGN: Simulia hooch film

Sound designer: helper D, 9 December 2026. Cue sheet source of truth: `tools/sound/cues.py` (applies `amb`, `music`, `sfx` to `docs/story.json` through `tools/sp.py`). Everything is keyed to SCENE ids and scene-relative seconds (`name@seconds:dB`; a negative second is a lead-in before the scene). Re-time after a restage by editing `cues.py` and running `tools/sound/rebuild.sh`.

## How it is built

- **Beds** (`amb`): one location- and time-correct bed under every non-song scene, switched at scene starts, looped by the mixer with a 2 s crossfade. Beds are 18-22 s ElevenLabs sound-effect generations (loop mode) and local composites; level set per scene with the `:+dB` suffix so each bed sits 13-16 dB under the voice while it speaks (about 12 dB in pauses, where the mixer lets it rise 4 dB).
  - `village_morning` (koel, crows, sparrows, hens, far cow bell), `field_day` (cicadas + paddy rustle), `village_dusk` (crickets starting, crows roosting, far dog), `dusk_blur` (the same dusk seen through the father's blurred sight: softened plus a low airy layer, for S206-S207), `village_night` (crickets + frogs), `village_afternoon`, `forest_night` (wind in leaves + insects + owl), `ward_ecg` (ventilation hum, far murmur and footsteps + ECG monitor beep at 65 bpm + IV drip, loop aligned so the beep never doubles at the seam), `ward_corridor` (same room tone without monitor), `office_room` (fan, wall clock, pen, paper, far traffic), `map_drone` (low drone for the maps).
  - Where a scene changes place between shots (the mixer only switches beds at scene starts) a 5-6.5 s insert of the other place's bed is laid over it (`ins_field_day`, `ins_office`, `ins_village_night`, `ins_blur`).

- **Music**: continuous from frame 0 to the song, cross-faded (about 2.5 s) at each change, voice-over-music margin 13.6-14.2 LU. Shape: hook = synthesized `tense_pulse` (100 bpm sub pulse on a low drone) then library `crisis_theme` for the record; village backstory = synthesized `tanpura_warm` (tanpura on C with a soft Sa-Pa pad); S204-S207 `dread_heartbeat` (56 bpm lub-dub, drone, faint high tone); S208-S211 `crisis_theme` again (urgency); ward S212-S217 and S406 `ward_drone` (almost nothing: a breathing low pad and a soft bell every 11 s); S108 `stone_epigraphy`; act 3 `march_theme` (123 bpm, started past its quiet intro, restarted at S306 so it does not grow too loud), S400-S406 `legacy_theme`; S408 `tense_pulse` returns; act 4 from S500 synthesized `steady_pulse` (84 bpm, warm pad Am-F-C-G, soft kalimba arpeggio, 48 s crescendo = hope arriving) into `puri_dawn` at S507 ("And that father?") through S513; the song (S800) handles itself exactly as before; `puri_dawn` returns at S900.

- **Stings**: every card (S300, S400, S500) = `riser_card` ending on the card start (lead-in of 1.6 s into the previous scene) + `impact_low`; the turn S003 = `impact_low`; S001 shot 2 time jump = `swell_down` + `heartbeat_thump`; S507 = a single heartbeat; S402 Simulia cluster = lamp pings + a soft impact.

- **Foley**: spot clips are ElevenLabs sound effects trimmed to the first sound (originals kept in `voice/sfx/raw/`), small deterministic sounds are synthesized (pin ticks, lamp ping, glass clink, torch click, helpline DTMF, tape rip, bulb buzz, accelerating clock, far phone ring, can clank, lamp switch, plate flips, sheet lay, paper tap, cloth, drip). The mixer peak-normalises every spot clip, so `cues.py` adds an automatic trim per clip from its own RMS-to-peak ratio (footsteps would otherwise sit 15 dB under an engine); the dB values in this table are the values written into story.json after that trim.

## Cue sheet (scene -> bed, music, hits)

| Scene | Start | Place / time | Bed | Music | Hits (name@s:dB as in story.json) |
|---|---|---|---|---|---|
| S001 | 0.0 | dawn yard, father leaves; shot 2 jumps to dusk blur | village_morning:+8 | tense_pulse (-9.5 dB) | rooster@0.05:-8.5, gate_creak@0.7:-6.5, swell_down@1.9:-6.0, heartbeat_thump@2.3:-4.0, koel_c1700@3.0:-14.9 |
| S002 | 4.4 | dusk yard, father cannot see | village_dusk:+7 |  | dog_far@1.0:-10.1, cloth_swish@0.5:-7.5 |
| S003 | 7.7 | the record: map at night, ward steps, lamps, sealed folder | village_night:+8.5 | crisis_theme (-8.5 dB) | impact_low@0.0:1.0, pin_tick_a@0.7:-1.7, pin_tick_b@1.1:-1.1, pin_tick_c@1.5:-0.5, pin_tick_a@1.9:-1.7, pin_tick_b@2.7:-5.1, pin_tick_a@3.2:-5.7, pin_tick_c@3.7:-4.5, pin_tick_b@4.2:-5.1, pin_tick_a@4.7:-5.7, slippers@4.9:1.5, cart_short@6.0:-7.7, clay_lamps@7.4:-2.6, tape_rip@9.8:-5.6, paper_rustle@10.3:-0.9 |
| S004 | 19.7 | dawn pouch / desk measure | village_morning:+8 |  | pouch_crinkle@0.3:3.4, glass_clink@2.6:-3.5 |
| S005 | 24.6 | night phone call, 108 arrives | village_night:+8.5 |  | keypad_108@0.5:-8.0, siren_arrive@0.1:-6.0, cloth_swish_c2850@5.2:-7.5 |
| S006 | 32.4 | dawn gate, 'I am fine' | village_morning:+8 | tense_pulse (-9.5 dB) | koel@0.2:-10.9, cloth_swish_c1650@0.9:-5.5 |
| S007 | 34.8 | dawn lane to paddy | village_morning:+8 |  | steps_walk_dirt_c4700@0.1:-2.9, bicycle_bell@1.2:-3.3, cow_far@2.4:-15.3, sickle_short_c1700@3.1:-0.1 |
| S103 | 39.3 | dusk lane then night shed | village_dusk:+7 | tanpura_warm (-9 dB) | crows@0.0:-12.1, dog_far@0.8:-12.1, steps_group@0.2:-0.8, bicycle_bell@1.8:-5.3, bulb_buzz_c3400@3.1:-6.7, tea_glass@3.5:0.8, pouch_crinkle_c1500@5.0:3.4 |
| S104 | 45.6 | night yard, he comes home | village_night:+8.5 |  | gate_creak@0.4:-6.5, steps_slow_yard_c3950@0.6:-2.5, pouch_crinkle@1.7:1.4, water_bucket_c2150@2.4:-1.1 |
| S105 | 49.9 | night yard, notebook | village_night:+8.5 |  | page_turn@0.3:-0.8 |
| S106 | 52.7 | night yard, promise | village_night:+8.5 |  | dog_far_c2100@0.5:-14.1 |
| S201 | 55.0 | misty morning yard | village_morning:+8 |  | hens@0.1:-9.3, pouch_crinkle@0.7:1.4, fire_crackle@0.2:-13.5, koel@2.4:-12.9 |
| S202 | 59.3 | yard, field, shadows (hours pass) | village_morning:+8 |  | pouch_crinkle@0.2:1.4, broom_sweep@2.2:-4.6, ins_field_day@2.7:-15.0, sickle_short@3.2:-3.1, sickle_short@5.5:-3.1, clock_hours@7.2:-3.1, hens_c2400@8.0:-11.3, broom_sweep_c2100@8.3:-6.6 |
| S203 | 69.4 | midday field, vomits | field_day:+7 |  | groan@1.0:-7.7, retch@3.0:-3.4, steps_run_dirt_c1650@4.0:-5.9 |
| S204 | 74.8 | afternoon yard, cot | village_afternoon:+8 | dread_heartbeat (-10.5 dB) | glass_clink@1.2:-7.5, groan_c1950@2.0:-11.7 |
| S205 | 78.5 | dusk, breathing, match, blur shot | village_dusk:+7 |  | wood_creak@0.2:-10.0, breath_heavy_c6350@0.0:-1.1, hand_fan@0.3:-9.8, match_strike@1.4:4.6, ins_blur_c3350@3.0:-15.0, heartbeat_thump@3.0:-6.0 |
| S206 | 84.6 | dusk, blurred sight | dusk_blur:+8 |  | fire_crackle_c3750@0.3:-11.5, breath_heavy_c3750@0.3:-8.1 |
| S207 | 88.4 | dusk, blurred sight | dusk_blur:+8 |  | breath_heavy_c3700@0.2:-8.1, cloth_rustle@0.9:-5.3 |
| S208 | 92.1 | dusk lane, she runs | village_dusk:+7 | crisis_theme (-8 dB) | steps_run_dirt_c3200@0.0:2.1, can_clank@1.9:-0.6, bicycle_bell@1.2:-11.3 |
| S209 | 95.0 | dusk yard, neighbour dials | village_dusk:+7 |  | keypad_108@2.4:-10.0 |
| S210 | 99.2 | night lane, ambulance arrives | village_night:+8.5 |  | siren_arrive@-3.4:-4.0, ambulance_idle_c4600@1.8:-8.0, door_slam_c800@2.55:-6.7 |
| S211 | 102.2 | night yard, carried out | village_night:+8.5 |  | steps_slow_yard_c2000@1.4:-0.5, door_slam_c550@2.95:-6.7 |
| S212 | 105.4 | ward (cut from the doors) | ward_ecg:+7.5 | ward_drone (-9 dB) | steps_ward_c4550@0.2:0.8 |
| S213 | 109.9 | ward | ward_ecg:+7.5 |  | cloth_rustle@1.8:-7.3 |
| S214 | 116.1 | ward | ward_ecg:+7.5 |  | gasp@3.0:-7.0 |
| S215 | 121.4 | ward, torch and chart | ward_ecg:+7.5 |  | torch_click@0.3:0.3, pen_scratch_c2200@2.3:-3.3 |
| S216 | 125.7 | ward | ward_ecg:+7.5 |  | cloth_rustle@0.3:-5.3 |
| S217 | 128.7 | ward, end of act 2 | ward_ecg:+7.5 |  | cloth_rustle@0.5:-7.3, heartbeat_thump@6.3:-6.0 |
| S108 | 136.1 | night lamps, then register desk | village_night:+8.5 | stone_epigraphy (-7.5 dB) | bell_temple@0.3:-14.0, match_strike@0.8:3.6, clay_lamps@2.0:-0.6, ins_office_c6300@5.1:-15.0, page_turn@5.9:1.2 |
| S300 | 147.2 | CARD forest dusk | forest_night:+7.5 | march_theme (-8 dB, from 9 s) | riser_card@-1.6:-7.0, impact_low@0.05:0.0, owl_c2200@1.4:-13.2 |
| S301 | 150.2 | ward bench, night | ward_corridor:+7 |  | tea_glass_c1550@1.9:-1.2 |
| S302 | 153.4 | inquiry table: map, pins, files | office_room:+10 |  | paper_rustle@0.3:1.1, pin_tick_a@1.8:-3.7, pin_tick_b@2.7:-3.1, pin_tick_c@3.6:-2.5, file_thud@5.5:-1.2 |
| S303 | 160.4 | forest track, truck drives away | forest_night:+7.5 |  | truck_a@0.1:-3.0, truck_far_c3800@5.0:-13.0, owl@4.0:-15.2 |
| S304 | 168.7 | forest edge, then folders | forest_night:+7.5 |  | ins_office@4.2:-15.0, file_thud@5.6:-3.2, tape_rip@8.3:-5.6 |
| S305 | 179.5 | ward bench | ward_corridor:+7 |  | tea_glass_c2550@1.5:-5.2, cloth_rustle@2.6:-7.3 |
| S306 | 183.3 | office desks, order sheets, stamp | office_room:+10 | march_theme (-8 dB, from 27 s) | phone_ring_far@2.5:-15.4, plate_flip_a@0.5:-3.5, plate_flip_b@0.85:-4.4, plate_flip_a@1.2:-3.5, plate_flip_b@1.55:-4.4, plate_flip_a@1.9:-3.5, plate_flip_b@2.25:-4.4, plate_flip_a@2.6:-3.5, sheet_lay@4.5:-4.3, sheet_lay@4.8:-4.3, sheet_lay@5.1:-4.3, sheet_lay@5.4:-4.3, sheet_lay@5.7:-4.3, sheet_lay@6.0:-4.3, sheet_lay@6.3:-4.3, sheet_lay@6.6:-4.3, sheet_lay@6.9:-4.3, sheet_lay@7.2:-4.3, sheet_lay@7.5:-4.3, stamp@7.6:3.5 |
| S307 | 191.6 | forest fork, torch | forest_night:+7.5 |  | torch_click@0.2:-1.7, owl@2.8:-11.2 |
| S308 | 196.9 | hearing room, calendar | office_room:+10 |  | file_thud@0.6:-3.2, file_thud@1.4:-3.2, file_thud2@2.0:-1.9, calendar_flip@3.2:2.1, file_thud_c1150@5.2:-3.2 |
| S309 | 203.0 | ward bench | ward_corridor:+7 |  | paper_rustle@0.4:-4.9, newspaper_tap@1.8:-5.3 |
| S400 | 207.2 | CARD record shelf | office_room:+10 | legacy_theme (-7.5 dB) | riser_card@-1.6:-7.0, impact_low@0.05:0.0, paper_b@1.5:-8.9 |
| S401 | 210.2 | reply sheet, then 231 lamps | office_room:+10 |  | paper_rustle@0.3:-0.9, calendar_flip@2.2:0.1, file_thud@3.3:-5.2, ins_village_night_c6250@4.2:-15.0, match_strike@4.9:1.6, clay_lamps@6.2:-2.6 |
| S402 | 220.4 | map of the coast, lamp icons | map_drone:+7.5 |  | lamp_ping@0.8:-7.3, lamp_ping@1.0:-9.3, lamp_ping@1.25:-9.3, lamp_ping@1.5:-11.3, pin_tick_a@3.0:-5.7, pin_tick_b@3.6:-5.1, pin_tick_c@4.2:-4.5, pin_tick_a@4.8:-5.7, pin_tick_b@5.4:-5.1, lamp_ping@6.2:-7.3, pin_tick_b@8.4:-5.1, pin_tick_c@9.0:-4.5, pin_tick_a@9.6:-5.7, pin_tick_b@10.2:-5.1, lamp_ping@11.2:-5.3, lamp_ping@11.4:-7.3, lamp_ping@11.6:-7.3, lamp_ping@11.85:-9.3, impact_low@11.2:-12.0 |
| S403 | 233.9 | daytime lane corner | village_afternoon:+8 |  | crowd_short@0.0:-3.7, newspaper_tap@0.5:-9.3, crows_c2800@1.5:-16.1 |
| S407 | 238.0 | record shelf, hearing room | office_room:+10 |  | file_thud@1.4:-5.2, file_thud@5.0:-5.2, paper_b@5.2:-10.9 |
| S406 | 245.2 | ward by day | ward_ecg:+7.5 | ward_drone (-9 dB) | drip_plink@0.8:-5.5, drip_plink@2.9:-5.5, drip_plink@4.5:-5.5, sigh@1.5:-11.5 |
| S408 | 250.3 | calendar, night lane | village_night:+8.5 | tense_pulse (-9.5 dB) | paper_b@0.4:-8.9, steps_walk_dirt_c3850@3.0:1.1, pouch_crinkle@3.2:-2.6, dog_far@4.0:-12.1, door_creak_c2250@4.6:-4.1 |
| S500 | 256.9 | CARD night yard | village_night:+8.5 | steady_pulse (-9 dB) | riser_card@-1.6:-7.0, impact_low@0.05:0.0, match_strike_c2050@1.2:-0.4 |
| S501 | 259.9 | night yard, symptoms acted | village_night:+8.5 |  | groan@0.6:-7.7, cloth_rustle@2.0:-7.3, gasp@2.6:-9.0, breath_heavy_c4850@4.6:-2.1, steps_run_dirt_c1750@7.7:-1.9, keypad_108@8.7:-10.0 |
| S502 | 269.1 | the morning replayed | village_morning:+8 |  | rooster@0.1:-8.5, cloth_swish@0.5:-3.5, koel@1.5:-12.9, can_clank@2.4:-8.6, keypad_108@5.0:-8.0, gate_creak_c2250@5.9:-4.5 |
| S503 | 276.7 | yard, 108 call | village_morning:+8 |  | hens@0.2:-11.3, can_clank@1.9:-4.6 |
| S504 | 281.2 | ward, drip and machine | ward_ecg:+7.5 |  | cart_short@0.1:-3.7, torch_click@2.6:-3.7, sheet_rustle@3.8:-5.0, drip_plink@5.6:-5.5 |
| S506 | 288.5 | dusk lane, helpline call | village_dusk:+7 |  | crows@0.0:-14.1, bicycle_bell@0.5:-9.3, dtmf_helpline@3.8:-10.3, lamp_on@9.6:-5.8 |
| S507 | 301.0 | ward door, morning | ward_corridor:+7 | puri_dawn (-10 dB) | heartbeat_thump@0.0:-6.0, door_ward@0.3:0.8, koel@0.6:-12.9 |
| S508 | 303.1 | ward, he lives | ward_ecg:+7.5 |  | sigh@2.1:-5.5, sheet_rustle_c2200@3.6:-3.0 |
| S509 | 308.7 | dawn veranda, notebook | village_morning:+8 |  | rooster@0.0:-10.5, page_turn@0.4:1.2, hand_pump_c2650@1.0:-5.0, koel_c1450@2.2:-12.9 |
| S510 | 312.1 | dawn veranda | village_morning:+8 |  | page_turn2@1.0:-7.1, cow_moo@2.0:-9.9 |
| S511 | 317.7 | dawn yard, then lamps in mist | village_morning:+8 |  | hens@0.3:-11.3, cloth_rustle@1.0:-7.3, rooster@3.4:-12.5, crows@6.0:-16.1 |
| S512 | 327.4 | dawn, ending image | village_morning:+8 |  | steps_slow_yard@0.3:-2.5, match_strike@1.8:3.6, siren_far_pass_c6800@2.5:-9.0, page_turn2@5.0:-3.1 |
| S513 | 335.2 | dawn, villagers arrive | village_morning:+8 |  | steps_group_c3800@0.2:1.2, cloth_rustle@2.2:-7.3 |
| S800 | 339.0 | the owner's song | none (stops) | none (stops) | untouched: its own two bells from the previous work |
| S900 | 425.9 | CARD dawn lane, sources | village_morning:+7 | puri_dawn (-8 dB) | koel@1.2:-12.9, rooster@3.2:-12.5, bicycle_bell@6.0:-7.3, cow_far@8.0:-13.3 |
| S901 | 435.9 | CARD dawn lane, sources | village_morning:+7 |  | hand_pump@1.2:-5.0, hens@4.0:-11.3, cow_moo@6.5:-10.9, koel@8.5:-14.9, bicycle_bell_c1650@10.0:-11.3 |

Shot-added hits from the picture helpers (`hits` on shots, e.g. `wood_creak`, `bell_temple`) are not in this table; they stay as the helpers set them.

## Measured (verify, do not trust this paragraph: run `tools/sound/measure.py`)

```
mix: I -14.4 LUFS, TP -1.8 dBTP, LRA 4.6 LU, length 449.3 s
VO -16.1 | music under VO -30.0 | music in gaps -29.6 | amb -30.2 | sfx -30.3 LUFS (pre-master)
VO over music while speaking: 14.0 LU (target 12-15)
```

## Files
- New sounds and generation log: `voice/sfx/` (`gen_log.jsonl` lists every ElevenLabs sound-effect prompt, duration and credit estimate).
- Scripts: `tools/sound/` (`gen_sfx.py`, `gen_batch.py`, `prep_sfx.py`, `synth.py`, `compose.py`, `register.py`, `cues.py`, `rebuild.sh`, `measure.py`).
- Library copies for later films: `Library/doc3d/sound/{amb,music,sfx}/simulia_*.mp3`, registered in `Library/doc3d/sound/sound.json`; credits in `Library/doc3d/ASSET_CREDITS.md`.
- ElevenLabs was used for sound effects only; no ElevenLabs music, voice or transcription service, and the song and the voice files were not touched.
