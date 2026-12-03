---
name: trident-short
description: "Navy Day / Operation Trident myth-buster short (started 2026-11-25), Katoon Original, zackd Blender, VoiceStudio ca2b8a4d 0.76, Colab L4; folder ~/trident-short"
metadata:
  node_type: memory
  type: project
  originSessionId: 7b4186b3-c48b-4459-97b7-da35166422f6
  modified: 2026-11-25T17:11:54.457Z
---

User 2026-11-25: "choose one and proceed using /zackd-3d-shorts". I picked it from [[trend-study-2026-11-25]]: Operation Trident got 760K views in 2 days on a 1.2K-sub channel, and Navy Day is 4 Dec.
Answers: Katoon Original, myth-buster format, VoiceStudio house narrator ca2b8a4d at 0.76, Blender on a Colab L4.
Title: "Why India's Navy Day Isn't the Navy's Birthday".

Folder `~/trident-short`:
- `research/RESEARCH.md`: sourced facts, with conflicts and a drop list. Highlights:
  - Kemari oil fire on 4 Dec = an IAF air raid, NOT Trident; the oil farm burned in Python, 8/9 Dec.
  - The Commons photos named Nirghat/Veer/Nipat show the 1980s namesakes, not the 1971 boats.
  - The myth is only thinly evidenced: a foreign chief's "Happy 49th Navy Day" greeting, a "turns 54" headline.
- `research/FACTCHECK.md`: independent check.
- `voice/voice.txt`: 13 lines, lint OK.
- `shots.md`.
- `BRIEF_common/cast/sea/shore.md`: briefs for the agents.
- `blender/ships/osa.py`: the free Sketchfab Osa repainted naval grey, with pennants K82/K86/K89 and the 1971 Indian ensign.
- `tools/pf.py`.

Story beats: cake "HAPPY 55th BIRTHDAY NAVY" -> 1612 -> 4 Dec 1971 -> 200-ton boats hauled up the coast -> plan (150 mi, sunset, dark, dawn) -> Khaibar's crew thought the missile was an aircraft -> Muhafiz broke apart before a distress call -> not one Indian ship hit -> Navy Day 1944, celebrated in Karachi in 1945 -> moved in 1972. Mor appears in frame 0, at Okha around 40 %, and fans his train on "back".

Voice LOCKED: `voice/voice.wav`, 61.0 s, 2.67 words a second, plus `voice/tag.wav` ("True story.").
- First take (51.4 s, 3.15 w/s) was squeezed against the Kedarnath natural-pause rule. Rebuilt with `make_voice.py --gap 0.24` and JOINS env (0.42 s, longer after the key lines). Old take kept in `voice/v1_fast/`.
- Fact-check rewordings applied to lines 5, 7, 9 and 13.

Shots and timing:
- `blender/shared/timing.py`: 15 shots, set from words_cap.json.
- T4a is one Okha-jetty shot: the chart plus Mor's reaction on "Karachi" at frame 742 (40 %).

Sets (phase 1 DONE; rebuild with `sea.py` / `shore.py` after any re-time):
- `blender/sets/sea.py` gives `out/sea.blend`; `shore.py` gives `out/shore.blend`. Both read the frames from timing.
- `osa.py`: pennants shrinkwrapped onto the hull. They poked out past the bow and showed mirrored "98K".

Sound DONE: `audio/mix.wav`, -14 LUFS, voice 10.4 LU over the SFX, no music.

Cast round 1: the user rejected the grips (see [[cast-prop-grip-check]]). Round 2 is running.

**2026-11-25 ~23:50 the user went to sleep:** "generate the video... dont ask question or wait for my confirmation", then make a 2nd short with the same config. **CAST APPROVED by the user 2026-11-26 01:50 ("cast looks good")**, after round 2: per-lead sheets sheet_mother/boy/commander.jpg plus the grip grids. Plan: `~/trident-short/OVERNIGHT.md`.

**How to apply:** if resumed, read shots.md and the agents' *.md reports first. Write `blender/shared/timing.py` after the voice. Related: [[katoon-original-pipeline]], [[zackd-3d-shorts-skill]], [[polyfork-polypizza-sources]], [[facts-primary-sources]].

**DELIVERED 2026-11-26 ~06:45:**
- Files: `~/trident-short/Why_Indias_Navy_Day_Isnt_the_Navys_Birthday_{2K,phone,share}.mp4`, 65.0 s. The share copy was sent to the user.
- Scores: `score_short --bands katoon` 15/24 (v1 10/24). motion_check mean 4.88 (FAIL, minimum 5). Mute look_ratio 1.88 PASS, but the blind reviewer still called it "Zack D style".
- Post fixes, no re-render: `render/post_motion.py` (push, drift, sway), whips and dissolves, night `grade_ranges`, sat 1.5, SFX at 9.5 LU, 3 opening fireworks pops.
- Lessons: the Colab marker-camera trap (see [[colab-watchdog]]), the pennant decal. Craft misses left: picture change, ART detail and colour on night sea and sky.
- `REPORT.md` and `YOUTUBE.md` (AI disclosure YES) are in the folder.
