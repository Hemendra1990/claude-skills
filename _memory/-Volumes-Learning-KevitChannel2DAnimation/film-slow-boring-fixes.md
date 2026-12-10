---
name: film-slow-boring-fixes
description: Owner called the Simulia film slow and boring at Gate B and asked for village sound design; what we did and the rules it gives future films
metadata:
  type: feedback
---

Owner at Gate B (2026-12-09): "Overall the movie is slow and feels boring" and "work on the sound design, add village sounds like birds, cows. Based on the location and timing add the bgm and sfx". Same message listed picture defects: hand holding a pouch broken, sickles floating above the paddy, bicycle and hens sunk into the veranda/plinth, no vomiting shown and face hidden, giant grey 3D hands in office close-ups, ugly truck that must drive front-to-back, half-built boundary wall.

**Why:** an 8:17 film that was 93% voice with ~4.7 s average shots, ambience at -38 LUFS and only 3 sfx felt like a slideshow. Same complaint as older films (see [[voice-pace-natural]]).
**How to apply:** (1) speed the voice before anything else: `tools/pace.py` stretches narration x1.12 and dialogue x1.06 (ffmpeg atempo, originals kept in voice/lines, lines.raw.json is the backup); story.json `pace` {n_lead,n_gap,d_lead,d_gap,d_gap_dlg} tightens gaps (timeline.py reads it). (2) cut long shots into angles with `splitShots` in shots/lib.js, no non-card shot over ~4.5 s, a person on screen every other shot, listener reaction cutaways in narration-over-symbols stretches. (3) sound: location- and time-correct ambience under every scene at an audible level, foley for what is seen, music with momentum, stings on cards; new sfx come from ElevenLabs sound effects (allowed; only the song is barred). (4) never use hand3d mannequin hands; objects and animals stand ON surfaces (veranda top y 0.45). Related: [[simulia-hooch-film]], [[no-idle-bobbing-lip-sync]].
