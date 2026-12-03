---
name: saat-baje-train-song
description: "2:00 Hindi anime song video 'सात बजे की ट्रेन' (anime-3d-film skill), chai boy Kabir + sketching girl Tara on the Aakhri platform set; lyrics v1 sent 2026-11-21, waiting for the user's music mp3"
metadata:
  type: project
---

User 2026-11-21 (/anime-3d-film): "create a 2 minute song video ... think of a story and give me song lyrics I will give you music mp3."
First song video (no dialogue, no voice engine: vocals come from the user's mp3).

- Folder ~/saat-baje-train: lyrics.txt (Hindi, sections Intro/V1/Pre/Chorus/V2/Bridge female/Final duet/Outro + style prompt
  88 BPM acoustic, bansuri), story.md (shot plan by song section), music/ (mp3 goes here).
- Story built to reuse the Aakhri platform set (morning), producer GLBs (chai glasses, stove, bench, lantern, pines, station) and the train.
- Lip sync plan: only on-camera singing (Kabir chorus, Tara bridge) from a separated vocal stem; demucs NOT installed (ask before pip + model download).
- Open: user's mp3, Blender host answer, cast gate (two VRoid leads; AvatarSample_A/C were Aakhri's Meera/Arjun faces).
Related: [[anime-3d-film-skill]], [[aakhri-train-film]], [[blender-host-question]], [[character-approval-gate]].
- 2026-11-21 user answers: music video, environment DAY + COLOURFUL, render on this Mac only, Hindi; song = ~/saat-baje-train/music/song.mp3
  (2:00.7, 89 BPM). No vocals stem in Downloads ("Sorry, I can send vocals-only" read as can't) -> lip sync from Whisper turbo
  word timings on the mix (~/.cache/retention-short-venv). Sections from ASR: intro 0-10.3, V1 10.3-29, pre 29-35.7, chorus
  37.1-52.9, V2 52.9-73.4, bridge (her) 73.4-89.7, final chorus 89.7-106.4, hum 108.9-111.6, end 120.7. music/analysis.json.
- Cast: Vita = sci-fi bodysuit + horns (unusable). Sheet anime/out/cast_sheet_v1.jpg: Kabir = HairSample_Male teal hoodie (flat scarf
  dropped), Tara = AvatarSample_A pink cardigan (recommended; same face as Aakhri's Meera), TaraB = AvatarSample_B alternative.
  Day set delegated to a fork: blender/day_set.py -> out/day_set.blend (Aakhri layout, colourful day look).
- User picked TaraB (AvatarSample_B twin tails) but "change the outfit". Scripted try anime/outfit.py (kurti built from her
  skin + pleated skirt, out/chars_outfit.blend, sheet anime/out/cast_sheet_outfit_v1.jpg) looked rough: jagged neckline,
  choker is skin geometry (not Tops) so it stays, leggings got the print. User then asked to design Tara in VRoid Studio
  (installed) via computer use; computer-use tools are NOT available in the Claude Code CLI session -> user designs + exports VRM.
- User: "I can't design, you design taking the computer". This CLI session has no computer-use tools; Claude.app + VRoidStudio.app
  are installed. Brief for a desktop session (Computer use on): ~/saat-baje-train/anime/TARA_DESIGN.md -> anime/vrm/Tara.vrm.
- Song timeline voice/timeline.json + stems built by music/make_timeline.py. Day set by fork: blender/day_set.py ->
  out/day_set.blend (sheet out/day_stills/sheet.jpg). Build pass 1 delegated to a fork: blender/shots.py + blender/mv.py.
- 2026-11-21 (desktop app, computer use): designed Tara in VRoid Studio myself: AvatarSample_B + puff-sleeve dress
  (base #FFC21A, shade #F0A050), bandeau inner top, skin decal layers 2-7 hidden (choker/necklace/stickers), white shoes.
  VRoid is Unity: background app_* clicks don't land; needed full-screen control. Exported VRM0.0 ~/Downloads/Tara.vrm ->
  anime/vrm/Tara.vrm (meta: Redistribution_Prohibited, commercial Allow). cast.json Tara src "Tara", skin keep.
  Sheet anime/out/cast_sheet_v2.jpg sent, awaiting yes. Build fork (shots.py/mv.py) was stopped when the CLI session ended.
- 2026-11-21 user: "Cast looks good" -> cast approved (Kabir HairSample_Male teal, Tara VRoid yellow dress). Build pass 1 started from BUILD_PLAN.md.
- Build pass 1 DONE 2026-11-21: blender/shots.py (44 shots), mv.py, make_mv_tex.py, motion_test.sh; out/motion_test.mp4 (480p,
  0:20-0:55) + out/mv_sheet_00..02.jpg sent to user. Mac 1080p 24 samples 10-21 s/frame -> full 3622 frames ~10-20 h; one Blender
  at a time (4 filled 24 GB). Open: clock rim/dial z-fight smear, L13 smile-drop seen from behind, Tara hair through bench back,
  skirt spike in outro glasses CU, no lip-strip check, step-off is a slide. Awaiting user's verdict on the motion test.
