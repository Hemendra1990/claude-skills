# Simulia hooch film: shared brief for every helper (read fully)

Odia documentary film, acted: flat 2D cartoon cast (doodle black-and-white faces, bright coloured clothes, sarees for adult women) as billboard cards inside real three.js 3D sets. Voices are done and must not change. Draft 480p is being reworked after the owner's Gate B notes.

## Paths (set these in every Bash call, shell state does not persist)
P=/Volumes/Learning/KevitChannel2DAnimation/Projects/simulia-hooch
V=/Volumes/Learning/KevitChannel2DAnimation/Videos/Long/2026-12-09/simulia-hooch
S=~/.claude/skills/history-doc-3d/scripts ; PY=~/.cache/retention-short-venv/bin/python
Read first: ~/.claude/skills/history-doc-3d/references/staging.md and the top of references/lessons.md.

## What exists
- docs/story.json = scenes (id, kind, text, amb/music/sfx, shots[{set, see, action, share, hits}]). Shot ids are `<scene>_<n>`. Scene time is split between its shots by `share`.
- web/src/shots/act1..act4.js, song.js: default export { "<shot id>": { set, preset?, build(c) -> { cam, run(u, lt, t) } } }. lib.js has helpers (cam, k, talk, stroll, lookTo, keys, sitAt, ...). NEW in lib.js: `splitShots(item, baseDef, [camA, camB, ...])` returns { <item>_1, <item>_2, ... }: the action runs once on scene time, every cut only changes the camera. Use it in a story file as `...splitShots("S213", {…base def…}, [camA, camB])` and give the scene the same number of shots in story.json. (Engine detail: ctx.item = time window of the whole scene; run(u, lt, t) gets shot-local times.)
- web/src/sets/village.js (sets), web/src/cast/* (draw.js 2D rig, poses.js, looks.js, actor.js, pouchart.js).
- timeline: `$PY $S/timeline.py $P` rebuilds web/public/timeline.json from story.json + voice (safe to run any time; if a render says timeline JSON is invalid, a colleague was writing it, retry). Voice is already tempo-stretched (voice/fast) and gaps tightened: film is ~7:35.
- Look at pictures: `cd $P/web && node shoot.mjs "sheetfilm.html?cells=S213_1@0.2,S213_2@0.8&cols=3&w=640" /private/tmp/claude-501/s/097347302267/scratchpad/<yourname>/x.png` then Read the png. Check rules: `node check.mjs --ids S213_1,S213_2 --sheet <png>` (0 errors needed: speaker in frame, mouth above caption, mouth moves).
- Do NOT start/stop/kill dev servers (5190 and 5191 are in use; shoot/check start their own). One browser job at a time, this Mac has 16 GB and four helpers work at once.
- Do NOT run render.mjs, mix.py, voice.py or anything in voice/ or drafts/. Do NOT touch the song (shots/song.js, voice/song). Never upload or post anything. Never touch other projects.

## Editing rules (several helpers work at once)
- Edit only the files and scenes in YOUR scope. Use small Edit operations, never rewrite a whole shared file. Shared set files (sets/village.js, cast/draw.js, cast/poses.js, shots/lib.js): add or change only what you need and say so in your report.
- docs/story.json: ONLY through tools/sp.py (locked read-modify-write): `import sys; sys.path.insert(0, "$P/tools"); from sp import edit, scene` then `edit(lambda s: scene(s, "S213")["shots"].append({...}))`. Touch only your scenes. Never change spoken text, captions, `say`, cites, cards' text.
- Syntax check a file before leaving it (other helpers load it): `node --input-type=module --check < file`. A syntax error in any shot file stalls everybody's renders.
- Backup a file you rewrite heavily to the scratchpad first.

## Owner's standing rules for the picture
Real 3D colourful world (not washed out), stylised cast. Picture matches the line. Clear wide framing: heads and mouths inside the frame and above the caption band, nothing in front of the subject. One continuous camera move per shot (no hold-and-whip). No idle bobbing; people move only for the spoken verb; speakers lip-sync, listeners look at the speaker. Hands: use the inked cartoon hand style (see act3.js `arm()`/act1.js `inkHand`), never the grey 3D mannequin `hand3d` and never a hand bigger than the object it handles. Nothing may sink into floors: objects and animals stand ON the surface (veranda floor top = y 0.45). Real local livery (108 ambulance white with green stripe). Women wear sarees. Legal care: no real person's face, officials/investigators only as hands or sleeves, symbols not accused persons.
Pacing goal (owner: "movie is slow and feels boring"): no non-song, non-card shot longer than ~4.5 s after the speed-up; a long line is cut into several angles (wide, medium, close, over-shoulder, reaction of the listener, detail insert), always something acted on screen, people on screen at least every other shot.

## Report (your final message)
At most 15 lines: what you changed (shot ids), shots added, what is still wrong, files edited. No pasted code or logs.
