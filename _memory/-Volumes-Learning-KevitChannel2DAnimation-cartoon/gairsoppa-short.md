---
name: gairsoppa-short
description: "SS Gairsoppa short (Calcutta silver sunk by U-101, Odyssey 2011 salvage): zackd, VoiceStudio 0.76, Mac + Colab, started 2026-11-22; 4 builder agents"
metadata:
  type: project
---

User 2026-11-22: "/zackd-3d-shorts same historical and in the water" (like Trincomalee). Picked Gairsoppa over Komagata Maru / SS Tilawa.
Answers: VoiceStudio (ca2b8a4d), Blender Mac + Colab, 1999 pace.

- Folder `~/gairsoppa-short`: SCRIPT.md, research/RESEARCH.md (14 facts, W/O/NG), voice_vs (65.2 s, 210 words, lint + voice_check pass),
  shots.md (5 sets: deep, cal, sea, corn, salv), blender/shared/timing.py (24 shots), BRIEF_common/cast/ships/water/land.md.
- Meshy balance 1 credit, BlenderKit free has no 1919 steamer/U-boat -> ships procedural (Trincomalee shiplib).
- Phase 1 agents (effort high) launched: cast (MPFB from Trincomalee kit), ships, water sets, land sets. Cast gate owed to user.
- Facts guard: "came from India" = loaded at Calcutta (metal origin unsourced); death toll inconsistent, only "one survivor"; no Nazi symbols on U-boat.

Related: [[trincomalee-short]], [[zackd-3d-shorts-skill]], [[katoon-video-playbook]], [[colab-blender-workspace]].

**2026-11-22 progress:** independent fact-check found "84 lascars" wrong (uboat.net crew list: 70 Indian of 86) + 4 overstatements ->
script v2, voice re-recorded (70.5 s, words.json rebuilt with --skip-gen after the 1500 s timeout killed the ASR step; v1 in voice_vs/v1).
Sound DONE (audio/mix.wav 74.3 s, -14.0 LUFS, TP -1.3, credits in CREDITS.md). Ships DONE (8 vessels, ships_io.load). Phase 1 sets done
(cal, salv, deep, sea, corn); CAST APPROVED by user "Yes, with your 4 fixes" (Ayres/Serang chest, Chittagong lascar shirt, Goa face,
Cornish headscarf). Phase 2 (BRIEF_phase2.md) sent to land + water agents; deep set got must-fixes (mail sack blob, D1 hoard context,
D1b cutaway diagram look). Renders: coordinator, Mac + Colab L4. Mac swap 15-20 GB all day (Antigravity Ice House renders too).

**PAUSED 2026-11-22 ~11:00 at user request** ("pause our render and let Antigravity complete its"). Land + water agents stopped
mid phase 2 (TaskStop; resume with SendMessage to keep context, or new agents reading BRIEF_phase2.md + each set's .md). Our Blender jobs
and a leftover loop (scratchpad run_c4.sh) killed; Antigravity's Ice House calcutta render left running. Cast fixes DONE (Cornish villager
now green felt hat). Ready: finish.json (last_render 2109, total 2229, 13 whips, labels, proof card with verified uboat.net/shipwreck.net
quotes, CC BY-SA 4.0 Odyssey silver photo), voice_vs/words_fin.json, YOUTUBE.md. Deep set still owes: mail-sack blob, D1 hoard context,
D1b cutaway look. Same day: disk cleanup (user approved only "safe leftovers"): 6,710 files / 29.75 GB (Colab packed + push copies,
.blend1, draft/check videos, remotion-tmp tmp bundles) from finished projects; frames, Remotion builds and finals untouched.

**RESUMED 2026-11-22 14:02** (user "continue"): Antigravity Ice House Blender render finished (only its final ffmpeg encode left),
land + water agents resumed via SendMessage (abd7457f2359499f6, ac3d1f3fc90cc1de7) on BRIEF_phase2.md + deep must-fixes.

**DELIVERED 2026-11-22 17:20** cut 5 `Why_a_Ship_Full_of_Indian_Silver_Spent_70_Years_Deeper_Than_the_Titanic_*` 74.3 s: score 12/24, motion FAIL
(55 %, 3.23) — below floor, reported honestly (REPORT.md). Lessons: finish whips register as hard cuts at their end; frozen-end
dissolves cut motion; a hidden DRIVER on hide_render (G_Smoke, jellies) overrides keys/static sets (clear drivers); sea.blend near
cast garbled at close range (cause unknown, not clip/shadow/bump/compositor); deep/night content caps brightness/colour scores.

**FINAL 2026-11-22 19:20 (user: "I can go with 21 for this")**: cut 15, 58.5 s, 21/24, motion FAIL 44 %/3.82. Re-voiced ca2b8a4d speed 1.1,
renders re-timed per shot (no re-render), SFX-only mix. Score levers that worked: voice pace (duration), cards inside last line (tail),
whoosh+thud+bam hits at -2..+1 LU vs voice (bed transients via demucs onsets), SFX -1.6 dB (voice over bed 20.3), comp ratio 2.6 (LRA 2.0),
grade sat 1.85/clarity 0.75/post_unsharp (flat areas), 6-frame dissolves (cuts 4, move %), drift A32. Did NOT work: split toning
(palette drops), whips (count as cuts, not as moves), bigger drift (crop adds flat areas).
