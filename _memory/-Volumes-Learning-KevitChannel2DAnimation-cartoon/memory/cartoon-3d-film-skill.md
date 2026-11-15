---
name: cartoon-3d-film-skill
description: "Skill cartoon-3d-film (2026-11-10): supplied screenplay -> long 16:9 dialogue film in the lit three.js house look; proven on the Hindi bus story \"Gaon ki bus ka anokha safar\" (6:40, 12 voices)"
metadata:
  type: project
---

User prompt 2026-11-10 (after the Kolkata short): "Create a new skill for long video like this. And test with the story" + a pasted
Hindi screenplay "गाँव की बस का अनोखा सफर" (12 scenes; Chintu, Dadi, driver Bhola Kaka, conductor Nandu, Munni, her mother, lost
puppy Sheru hiding in the bus). Gate answer the same day: "looks good" (no voice picks given, so my picks were used: A for every
main role except Dadi B; normal pace; natural length instead of the script's 9-10 min).

Skill ~/.claude/skills/cartoon-3d-film: for SUPPLIED scripts carried by dialogue ([[cartoon-3d-long-skill]] stays for narrator-led
fact videos). Scripts: parse_screenplay.py, voice_audition.py, voice_reel.py, film_voice.py (takes, word + pitch checks, timeline.json,
captions.json; `caption || spoken` override), lipsync.py, render_long.py. templates/busfilm = the engine (film.ts: automatic speaker
shots with reaction cuts, look-at, lip-sync, back-of-head views from each actor's `dir`), Stage.tsx, scenes.ts, cast, world;
templates/audio/bus_audio.py; references/directing.md.

Film folder ~/gaon-ki-bus-film (PLAN.md, script.txt, make_script.py, voice/, audio/, YOUTUBE.md). DONE 2026-11-10: Gaon_Ki_Bus_Ka_Anokha_Safar_1080p.mp4 (6:40, 600 MB) + _share.mp4 (540p, 26 MB, sent); then v2 on 2026-11-11 with the Voice B cast the user asked for after watching (Chintu 6ffea64d, Bhola 2ac42b4f, Nandu b530bfc8, Munni ec27f39c, Dadi 9d365ee7): 6:45, sent; v1 kept in v1_voiceA/. See [[voice-picks-by-ear]]. Code elephants-bees
src/videos/busfilm, entry src/busfilm-entry.tsx, scripts/busfilm-*.mjs + busfilm-review.sh + sheet.py. 100 takes, 893 words,
400 s; 1080p chunked render at about 1.3 min per 30 s chunk; mix -14 LUFS, phrase margin median 10 dB.
VoiceStudio clone profiles in the final v2 cast ("Bus Film <Role> <A|B>", v2 = Voice B after the user's feedback): Chintu B 6ffea64d,
Dadi B 9d365ee7, Bhola B 2ac42b4f, Nandu B b530bfc8, Munni B ec27f39c, Maa 7e680a5d, Buzurg 13d138cb, Yatri 21708be8, Chaiwala 5ed19e32,
Ramu 6d01fda7, Charwaha 56069a12; narrator Deepak 6c838cac at 0.85. Unused candidates still in VoiceStudio: Chintu A 6094520f,
Dadi A c49b8a9b, Bhola A 2410aaf0, Nandu A 90c4a742 (ask before deleting). Munni A was the user's own Twinkle dd521a36 (never delete).

Lessons (all in SKILL.md / directing.md): draw sight lines on the seat plan before trusting an automatic shot; only the speaker
turns round in a bus; kids stand on seats; no props where end-of-scene cameras stand; people walking toward a camera fill it, shoot
walks from the side; mystery object = silhouette with eyes; design voices can be noise (check the reference); two-word Hindi
questions pitch up, read them as statements; Dadi's clone drifts 175-300 Hz; a script's own running-time claim can be far off.

Related: [[howrah-bridge-short]], [[kolkata-places-short]], [[character-approval-gate]], [[film-voice-speed]], [[hindi-narrator-voice]].
