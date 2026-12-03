---
name: aakhri-train-film
description: "Long Hindi horror film 'आख़िरी ट्रेन', zackd Blender 3D, ElevenLabs 9.15 min; producer-supplied Sketchfab train (WAG-12 + Mark 3) and props; realistic DONE 2026-11-21 12/16, then user rejected the MPFB cast; ANIME cut DONE 13:36 2026-11-21 13/16 = the upload file"
metadata:
  type: project
---

User 2026-11-20: "Twinkle-Hindi-Angry doesn't sound good. dont use anime effect use our /zackd-3d-shorts skills to create the
long videos. keep the same story but long video." Answers: Blender host = hybrid (build/preview on Mac, long renders on
Colab L4); narrator pace 0.85 (Deepak 6c838cac, 0.8 on slow lines); Meera voice by audition reel (anger from delivery,
no separate angry clone).

Folder ~/aakhri-train-film: script.txt (7 scenes, 1,446 words, ~8.3 min with silent beats; first minute measured 78 s at
3.31 w/s), GATE.md (title, thumbnail, chapter table), voices/audition/meera_audition_reel.wav (A Twinkle, B/C Phaguniya,
D/E Munni = child-like, F Bus Maa A), voices/first_minute/voice.wav, voices/mohan_sample.wav (Bus Film Chaiwala A),
Ramesh = Bus Film Buzurg A 13d138cb. Cast: blender/chars.py (Lingaraj MPFB kit copied in), sheet cast_sheet_v1.jpg
(Meera yellow jacket = male_casualsuit05 redyed with zsplit; Arjun casualsuit01 + torus scarf; Ramesh cap fitted to hair,
middleage skin + old blend to avoid orange; Mohan gamcha still a flat red slab). Kalu dog = ~/irula-short dog.glb.
Plan: twist via Blender ray visibility (Arjun never in reflections). Next: user's voice pick + cast verdict, then platform set.
Related: [[stickman-long-skill]], [[voicestudio-tones-engine]], [[blender-host-question]], [[character-approval-gate]], [[voice-picks-by-ear]].
- Round 1 Meera voices REJECTED by user: "twinkle, phaguniya, mountain, bus_munni none of them sounds good" (F Bus Maa A
  not mentioned). Round 2 reel voices/audition2/meera_audition2_reel.wav: G Mama-Odia-Normal, H Pooja, I Maya (design
  profiles, unstable), J/K/L/N/O new English-designed voices cloned onto Hindi (174-224 Hz). Designer fails at most seeds
  (59 worked); refs must be ASR-checked.
- 2026-11-20 user picked Meera = O "new_husky" ("new_husky woman sounds good"): English design "female, young adult, very low
  pitch, indian accent" seed 101, locked as VoiceStudio profile 79ac8442 "Meera Husky Locked (HI)" (verified identical takes).
  Anger stays her own delivery (+position_temperature 8); bootstrapped angry refs stayed calm, a new design seed = new woman.
  voices/cast.json holds the film cast. Pending: cast sheet verdict, Ramesh (Buzurg A) and Mohan (Chaiwala A) voices.
- 2026-11-20 gate passed: cast approved with fixes (done: striped gamcha, slimmer scarf), Ramesh = Buzurg A, Mohan = Chaiwala A,
  script approved (+10 silent action beats). Full voice recording started (film_voice.py -> voice/), ~114 takes.
- Built: blender/platform_set.py (rainy night set: canopy, lamps, clock 10:58, station, stall, benches, FOB, tracks, hills + pines
  + town lights, fog volume, puddles, floor plane probe; storm_local.py = storm kit with a 3 m rain-free zone round the lens;
  darker sky x0.3, moon 0.55, haze colour = sky), train.py (narrow-gauge loco + 4 coaches, ctl props doors/interior/head),
  scene_test.py (cast in set). Stills: blender/out/set_stills/set_v4.jpg, cast_in_set_v2.jpg. EEVEE twist recipe verified.
  Open: coach look plastic + windows blown, puddle shot needs a lamp; next = shot plan from voice/timeline.json, animation, Colab.
- 2026-11-20 voice switched to ElevenLabs (user liked all auditions): voices/cast_eleven.json (Neel narrator+Arjun, Rida M Meera,
  Sanjay Ramesh, Pradeep Adwani Mohan) -> voice_el/ 115 takes, raw 10.81 min at 2.44 w/s; assembled with film_voice --tempo 1.2
  (no re-generation cost) -> 9.13 min, 2.93 w/s. PITCH flags on question/suspense lines persisted on new seeds = expressive,
  not drift (stopped re-rolling). Credits after: 3,688 of 36,048. voice_el_t100_backup = tempo 1.0 assembly.
- Shot engine: blender/film.py (assembles film.blend from platform.blend) + shots.py (127 shots on the voice timeline,
  orbit/ots/track/pov cameras, extra() props) + audit.py (no-render check: rays camera->heads, framing; 10 by-design flags
  left) + stills.py + render_range.py (resumable) + day.py (day shot s1_3, Mohan/Ramesh extras only, never a Meera
  look-alike by day). Sound: audio/mix.py (cue SFX on line ids; Pixabay horn Aman Kumar + train run Sandro Lima -> credit).
- Bugs found this way (lessons): wk.box puts the BASE at location z, platform_set passed centres -> slab top at 0.3 m,
  doors/board/stall floating, parapet 1.55 m; fixed in the box() wrapper. Actor keys only at shot starts drifted across
  the whole shot -> CONSTANT when the next key is past a cut. Camera Euler wrap spun cameras mid-shot -> compatible Euler.
  Blender 5 has no action.fcurves (clock hands swept) -> zc.fcurves. Lantern/watch not in the actor collection floated
  when he was hidden. Kalu's Mix-multiply recolour ignored in EEVEE -> plain near-black material. Canopy now ends at x=15.5
  (footbridge stairs pierced the roof); clock moved off pillar 05 to x=3. Coach body is solid blocks: window gap z 1.31-1.85.
- Next: user reviews out/prev 480p first minute (voice + mix); then full render (Colab L4 per hybrid), flashback grade,
  finish (captions?), YOUTUBE credits.
- 2026-11-20/21 night: producer rules (see [[film-checkpoints-before-render]]) + "do not ask me anything... film ready tomorrow".
  Producer supplied Sketchfab GLBs (assets/incoming, CREDITS.txt): WAG-12 loco + Mark 3 coaches (train_bk.py: instanced
  sources, coach doors cut out of the body into hinged leaves driven by root["doors"]), Old Lantern, Diwali Diya, pine,
  chai glasses, kerosene stove (+kettle), Classic Park Bench, an Indian station house (west end). props_bk.py swaps them in.
  NC-licensed kettle/smartphone/watch NOT used. Track regauged to standard (y 4.72, rail top -0.76 = high platform),
  canopy edge pulled back to y 2.45, coach floor measured 0.49 above platform, TRAIN_STOP -57.675 (coach 1 door at x 1.6).
- Lessons: BVHTree.FromObject is LOCAL space (contact checks must build world-space BVHs); coplanar caps (clock rim vs
  dial) z-fight as 16 px blocks that look like denoise noise; glTF meshes are shared between objects (never transform mesh
  data per object - use instancing); the motion gate script assumes portrait 180x320 (use 320x180 for 16:9) and the
  long_metrics scorer is the right gate for films (picture changes/min); coverage split (shotlib.subcams) took it 12 -> 18+/min.
- 2026-11-21 05:30 DONE: ~/aakhri-train-film/aakhri_train_1080p.mp4 (9:09, 1080p, -14 LUFS) + aakhri_thumbnail.jpg +
  aakhri_train_hi.srt + YOUTUBE.md (chapters, credits, made-for-kids No; confirm licences of station house + stove).
  Render: 3 machines overnight (2 Colab L4 + Mac), ~6 VM losses survived via placeholders/keepalive/final_sweep.
  Final reviewer FIX items re-rendered (watch dial on wrist, shoe mask, s1_7 single angle, phone-ear pose, phone hidden).
  long_metrics misses: saturation 0.349 (night), detail 24.6 (fog), first-30 s cuts 9/12. Known: Kalu never lies down.
  Scene-boundary gaps (2-5 frames) were held in the edit; shotlib.cuts now extends a scene's last shot.

**Anime cut (2026-11-21, after the user rejected the realistic cast):** ~/aakhri-train-film/aakhri_train_anime_1080p.mp4
(9:09, 1080p, 16,475 frames, long_metrics 13/16: misses only 240p detail 25.6 (flat anime shading) and first-30 s cuts 9 (edit
unchanged)). Same story, sets, train, voices and edit; cast from [[anime-vrm-cast]]. Thumbnail aakhri_thumbnail.jpg = anime frame 94
(realistic kept as *_realistic.jpg); YOUTUBE.md points at the anime file. Render 09:05-13:32 on 2 Colab L4 (3 jobs each) + Mac, with
anime_balance.py moving the tails of the slowest jobs to idle machines. User verdict 2026-11-21: "I like it" (anime cast approved).
