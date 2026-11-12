---
name: mountain-man-film
description: "Long Hindi dialogue film \"पहाड़ से बड़ा आदमी\" (Dashrath Manjhi): build 3 DONE 1080p 5:50 on 2026-11-12 with the user's song, folk village theme and lament; Voice A for every role; waiting for the user's verdict on build 3"
metadata:
  node_type: memory
  type: project
  originSessionId: 90880bdc-0e00-4906-9d51-72e53bac78f6
  modified: 2026-11-12T07:41:20.419Z
---

User request 2026-11-12: "generate the long version of it with cinematic videography film in hindi audio. Use/create All the Assets in
blender. This Hindi Video should be of type Narrative Storytelling with Character Dialogue." Gate answer: "Voice A for all characters
sounds pretty good". They also asked for a Hindi song, got my lyrics (SONG.md), made the track and supplied it
(~/Downloads/बाईस_बरस_का_रस्ता.mp3, in song/).

DONE (build 3): ~/mountain-man-film/Pahad_Se_Bada_Aadmi_1080p.mp4 (1920x1080, 10,488 frames, 349.6 s, -14.0 LUFS, 1.7 GB) and
Pahad_Se_Bada_Aadmi_share.mp4 (540p, 71 MB); YOUTUBE.md (titles, chapters, sources, credits). Earlier build kept in v2_before_music/.
- Build 1 (first session, cut off by a shutdown during QA) -> build 2: seven staging fixes found on contact sheets (hammer shot cropped
  the hero, tree hid the cart on the death line, Kaka rose under the lens, Mukhiya walked through the lens, empty rock frame,
  Munni's shrug read as a T-pose, Munni stood 0.9 m from the Mukhiya and sat in his shots).
- Build 3, after the user watched build 2 and said: Kaka's "दशरथ! दशरथ!" must have a pause between the calls; add village music on the
  village introduction and sad music where his wife dies. Done: 0.5 s pause cut into the take (voice/lines/015_KAKA_sq.wav, original in
  voice/v1_backup/), village theme over scene 2 and a lament from the cot to the vow (audio/folk_cues.py -> audio/folk/*.wav, placed by
  film_audio.py). See [[film-folk-score-and-pauses]].

Film folder: source_script.md, make_script.py -> script.txt, voices/cast.json, voice/ (60 takes, timeline.json, captions.json), song/,
audio/ (film_audio.py, folk_cues.py, mix.wav, stems, cues.md), blender/build_sets.py, qa/ (sheets, qa3.log). Code: elephants-bees
src/videos/mountainfilm (scenes.ts holds all blocking and cameras), entry src/mountainfilm-entry.tsx, scripts/mountainfilm-stills.mjs,
chunks in out/mountainfilm/final/film_chunks (chunks_v1, chunks_v2 hold older renders; ask before deleting).

Voices ("Mountain Film <ROLE> A"): DASHRATH 7d9c0012, PHAGUNIYA 1244fb56, MUKHIYA 3a4c3dc0, KAKA 13d138cb (= Bus Film Buzurg),
MUNNI ec27f39c (= Bus Film Munni B), SETH 431363e6, BABU 21a293e3, NARRATOR Deepak 6c838cac at 0.85. Unused B candidates still in
VoiceStudio: DASHRATH 50432ed3, PHAGUNIYA cb61faf6, MUKHIYA bbf115c2, KAKA 470c6c33, MUNNI cea417b9 (ask before deleting).

Rebuild recipe after a voice or timing change: film_voice.py script.txt voices/cast.json voice --lang hi --skip-gen; re-make
voice/voice_eq.wav (ffmpeg equalizer 2600 Hz +2.5, highshelf 5 kHz +1); audio/folk_cues.py; audio/film_audio.py; lipsync.py voice
<src>/mouth.json; copy timeline.json + captions.json to src; move away the chunks from the changed frame on; render_long.py
(12 chunks in about 8 minutes at concurrency 3).

Not done / open: no blind panel was run on the film; the end card holds about 20 s under the song's last hook; the opening hook
(scene 1) still uses the "Hammer" march, not the village theme (my choice, the user asked for the village introduction).
My assumptions from the gate, never corrected by the user: "all assets in Blender" = sets and props as Blender GLBs, cast stays the
shaded 2D cast; an opening card says the dialogue is dramatised.

Related: [[mountain-man-short]], [[cartoon-3d-film-skill]], [[voice-picks-by-ear]], [[film-voice-speed]], [[hindi-narrator-voice]], [[blender-blenderkit-pipeline]], [[film-own-audio-first]].
