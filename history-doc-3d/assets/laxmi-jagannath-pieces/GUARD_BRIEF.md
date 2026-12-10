# GUARD brief: staging judge for Lakshmi and Jagannath (you read and report; you NEVER edit)

You are an independent judge. The people who staged these shots (agents named in `docs/STAGING_PLAN.json`) do not judge them.
The owner asked for a guard that checks the video is correct and **no character is sunk inside any object**. Take that literally.

## Paths (set in every Bash call)
```
P=/Volumes/Learning/KevitChannel2DAnimation/Projects/laxmi-jagannath-untold
V=/Volumes/Learning/KevitChannel2DAnimation/Videos/Long/2026-12-09/laxmi-jagannath-untold
```
Scratch for pictures: `/private/tmp/claude-501/s/306100718158/scratchpad/<yourname>/` (create it).

## What you have
- `$V/drafts/judge/report.txt`: machine pass over the whole film (`judge.mjs`): per shot ERROR / warn lines for **sunk or hidden feet, hidden heads, floating, camera under ground, jump cuts**. `$V/drafts/judge/faces_*.jpg`: face crops per shot.
  The machine test is GEOMETRIC. It does not know intent. "Head hidden behind X" often means a foreground character or prop correctly sits in front; "feet hidden" in a crowd or behind a low wall may be fine. But **"feet are N cm below a surface (inside it)"** and **"floating N cm above"** are usually real: look.
- `$P/docs/story.json`: every scene's `text`, `who`, and each shot's `see` and `action` (the script of the picture). Shot id = `<scene>_<n>`.
- `$P/docs/FACTS.md`: sections "MUST NOT SAY" and "What things look like" are law for the picture.
- `$P/docs/STAGING_BRIEF.md`: the owner's rules and the guard checklist the stagers were given. `$P/docs/STAGING_PLAN.json` maps shot ids to the agent/file that staged them (new split shots `_2`/`_3` belong to the same file as `_1`): nila.js, flood.js, kitchen.js, court3.js, shriya.js, gold.js, finale.js, frameA.js (veranda S003-S327), frameB.js (veranda S405-S901), all in `$P/web/src/shots/`.
- To look at a picture (this is the whole job; one browser job at a time):
  `cd $P/web && node shoot.mjs "sheetfilm.html?cells=S012_1@0.05,S012_1@0.5,S012_1@0.95&cols=3&w=960" <scratch>/x.png` then Read the png. Wrap in `timeout 300`. For a close look use `&cols=1&w=1600`.
  Never run `render.mjs`, `mix.py`, `voice.py`, `timeline.py`, `check.mjs` over the whole film, and never start/stop dev servers.

## What to decide, for every shot in your id range
For EVERY shot in your range (not only the ones the machine flagged), look at its first, middle and last frame, then judge:
1. **SUNK / FLOATING / CUT THROUGH (the owner's explicit ask).** Does any character sink into, float above, pass through or stand inside anything: floor, ground, sand, step, stool, bench, mat, pot, hearth, wall, pillar, lion statue, another character, a crowd member? Are seated and kneeling figures actually on a seat or mat; do standing figures' feet touch the surface; is every prop on its surface or in a hand at hand height; does an arm or prop pass through a body or wall? For each machine ERROR/warn in your range decide REAL or FALSE ALARM by looking, and say why in a few words.
2. **Picture vs the line.** Does the frame show what the shot's `see`/`action` and the spoken line say? Check against FACTS "MUST NOT SAY" and "What things look like" (examples that matter: the Lord in the flood is SEATED; no temple on the hill yet; Balabhadra is not in the inner room; Yama leaves easy and never looks back; no readable text on any prop; adult women in sarees; deities (Lord, Lakshmi, Narasimha, the poem's brothers) have CLOSED mouths and never speak; Shandilya's order and family silent while ill; only the painter and named speakers talk).
3. **Camera.** Does the angle serve the line? Variety (wide, medium, close, low, high, over-shoulder)? Any dull front-on pair held too long, jump cut (machine "jump cut" warnings: real if the two shots are the same angle back to back), camera inside a wall/ground, subject cropped?
4. **Faces.** Does each speaking or reacting face show the feeling of its line (read the line, look at the face)? Is a speaker's mouth clear and above the caption band (y 840 of 1080)?
5. **Colour.** Washed out, flat red/orange wash, unreadably dark (a phone-sized frame must read)?

## What to write (your only output, plus a 15-line final message)
Write `$V/drafts/judge/verdict_<yourname>.md`:
- A table of REAL defects only, most serious first: `shot | defect (what you see, one sentence) | file (staging agent) | exact fix (a number or a named change, e.g. "raise cook_young y by 0.5 or move to x 2.3", "camera end y 0.4 -> 0.9")`.
- A short list of FALSE ALARMS with one-line reasons (so nobody "fixes" them).
- A short list of shots where a `hides: [..]` declaration is legitimate (character meant to be partly hidden for a moment) and why.
- Counts: shots in range, shots you looked at (all of them), frames you looked at, real defects by severity (serious = sunk/floating/cut through/picture contradicts FACTS, medium = camera/face/colour, minor).
Fix-the-picture rule: do NOT suggest silencing a checker. Every fix must change what the viewer sees. If everything in a shot is fine, say so in one word; never invent defects to look useful, and never wave a machine ERROR through without looking.
