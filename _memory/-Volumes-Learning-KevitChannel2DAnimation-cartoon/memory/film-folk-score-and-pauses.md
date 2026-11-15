---
name: film-folk-score-and-pauses
description: "Hindi village films - user wants village folk music on the village intro, sad music at a death, and a pause between repeated shouted names; use the ToonStudio score engine and protect pauses from gap-squeezing"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 90880bdc-0e00-4906-9d51-72e53bac78f6
  modified: 2026-11-12T07:41:29.484Z
---

On 2026-11-12, after watching the Dashrath Manjhi film ([[mountain-man-film]]), the user said: "there is a doalouge where the person
goes and calls Dasarth, the dialogue is 'Dasarath, Dasarath, ....' that need to be adjusted. it should take a pause in between, also if
we can add a village music and sad music while his wife died and village intro, that would be better."

**Why:** the film's score was the short's synthesised march in every scene, so the village and the death had no music of their own; and
the TTS take ran the two calls together (0.73 s for both) with nothing between them.

**How to apply:**
- Score a Hindi village film from the start with our own engine, `cartoon/toonstudio/film/music.py` (bansuri, tabla, dholak, tanpura,
  santoor; `render_cue("gaon_theme", seconds, variant="opening")` fits any length; Sa = D). For grief, write a slow bansuri line over
  tanpura with the Score API (the village hook turned minor, raga Asavari) and place phrases on the silent shots. Worked example:
  ~/mountain-man-film/audio/folk_cues.py. `audio_library.py` does not list this engine; it only lists rendered files.
- A repeated call or name ("दशरथ! दशरथ!") needs an audible pause. The TTS gives none and `squeeze_gaps` removes what there is: find the
  word boundary in the take (low band dips, high band silent), cut there, insert about 0.5 s, save it as the `_sq` take, rebuild with
  `--skip-gen`. Check every such line before the first render.
- My reading, not stated by the user: they listen for emotional music cues at the story's turns (arrival, death) more than for a
  constant bed.

Related: [[film-own-audio-first]], [[shorts-bgm-audible]], [[film-voice-speed]], [[cartoon-3d-film-skill]].
