# Drawn (anime) characters from Flow - "limited animation" mode (tested 2026-11-20, ~/anime-train-test)

Instead of SVG stickmen, Flow draws the characters into the shot, and Flow EDITS of that same picture give everything needed to
animate them like TV anime: a clean plate, eyes closed, mouth open, other faces. Edits came back pixel-stable (ECC alignment
shift 0.0-0.4 px), so patches swap invisibly.

## Per shot in Flow (all Nano Banana 2.1, 0 credits)
1. The shot with the character(s). Prompt rule: characters stand on open floor, NOT in front of thin structures (pillars, lamp
   brackets, poles): the plate re-draws what they hid and the cutout picks it up (Arjun got a pillar capital on his head -> `--trim`).
2. Close-ups and other angles = edits of the first shot ("Medium close-up of the same girl ... same face, same hair ...") so
   identity holds.
3. From the SAME base version (select its card in the history panel before each edit; the newest version is selected after
   every edit):
   - plate: "Exactly the same picture and framing, but the girl is completely removed ... Change nothing else. No people."
   - blink: "Exactly the same picture ... but the girl's eyes are fully closed. Change nothing else."
   - talk: "... but her mouth is open as if she is speaking a word ..."
   - any face: "... her face is furious and shouting ..." (scared, crying, smiling ...)
4. Download every version 2K. Name files `<shot>.jpg`, `<shot>_plate.jpg`, `<shot>_blink.jpg` ... (bash, not zsh arrays: zsh
   arrays start at 1 and shifted every name by one on 2026-11-20 - check a contact sheet after renaming).

## Cut out
```
DPY=~/.cache/depth-venv/bin/python; S=~/.claude/skills/stickman-long/scripts
$DPY -I $S/anime_cast.py --orig flow/close.jpg --plate flow/close_plate.jpg --blink flow/close_blink.jpg \
     --talk flow/close_talk.jpg --var angry=flow/close_angry.jpg --out cast/close --names meera
$DPY -I $S/anime_cast.py --orig flow/two.jpg --plate flow/two_plate.jpg --out cast/two --names meera,arjun \
     --feet meera=0.255,0.885 --feet arjun=0.535,0.91 --trim arjun=0.296
$DPY -I $S/depth_layers.py close_plate=cast/close/plate.png two_plate=cast/two/plate.png --out layers
```
Read `cast/<shot>/preview.jpg`: green outline = mask, red dot = feet, magenta = face patches. Wet floors put a reflection
under each figure; it stays in the sprite (it should fade with the figure) but the automatic feet point can land in it ->
always check the red dot and pass `--feet` from a grid crop. Dark legs on a dark floor are recovered by grouping blobs
stacked in the same columns + GrabCut over the whole figure box.

## In plan.json
Background = the PLATE's layers (`"two": {"layers_from": "two_plate"}`); actors reference the cutouts:
```json
{"id": "arjun", "cast": "cast/two/arjun", "keys": [{"t": 0, "dx": 0.14, "alpha": 0}, {"t": 0.6, "alpha": 1}, {"t": 3.2, "dx": 0}]}
{"id": "meera", "cast": "cast/close/meera", "voice": "MEERA", "keys": [{"t": 0, "face": "angry", "breathe": 3}]}
```
- Sprites breathe and sway a little on their own, blink every 2.5-4.5 s, flap the `talk` patch from the voice stem
  (`"voice_dir": "voice_hi"` at plan top; resolve turns `stem_<ROLE>.wav` into a per-frame mouth curve), show `face` patches,
  slide with `dx/dy`, fade with `alpha` (the ghost reveal), and sit on the depth band of their drawn feet (no pop while sliding).
- Close-ups cut by the frame bottom get no occluder (they are the nearest thing in the shot).
- Shot `"caps": "top"` moves captions off a face (the puddle reflection shot).

## Limits
Characters do not walk or turn: a different pose is a different Flow picture (cut to it). Hair/cloth do not move beyond the
whole-body sway. A wide shot with a tiny figure can simply keep the figure in the background layers (no cutout).
