---
name: long-doc-alive-feedback
description: Owner review of the Dharasana long doc 2026-12-06 - rejected v1 (stills, same-looking 3D stickmen, grey photoreal); v2 rule set for every future long doc
metadata:
  type: feedback
---

Owner watched v1 of [[dharasana-telegram-long]] and said (2026-12-06 ~17:50): too many stills (79 of 112 shots), every character looks the same, characters chosen are not good, scenes make no sense (leg close-ups), film feels "dead", wants it hookable and alive; environment in true 3D with NATURAL day/night colours; use the 2D colourful stickman (pill-body cut-out cast) not the 3D stickman; American reporter with a US flag on his chest in American style; real train running with person inside + aerial view + SFX; BULSAR station sign and train stopping with SFX; car arrives and the person steps down; Bombay shown sea -> famous place -> office building -> person; lots of people walking with footstep SFX, no bad blinking; put real text on telegram cards only if verified.
**Why:** "picturise by sentence and major words, as a video director"; the 12-minute photoreal-grey look with stickman rig read as a slideshow.
**How to apply:** for any long doc: <=6 stills (archive only), 2-4 animated shots per beat (avg ~2.7 s), distinct designed cast (50+ designs), natural-colour Blender worlds (Bharatpur Short look), SFX per action, cast sheet to owner BEFORE mass render, owner checkpoint after act 1. v2 work lives in Projects/freedom-doc/v2/ (V2_BRIEF.md). Related: [[shorts-ramu-look-colourful]], [[shorts-scenes-not-stickers]], [[shorts-show-every-line]].

**Update 2026-12-06 night:** owner approved v2 first act ("far better than the previous", 22:45), then said they are away for the night: run everything without asking ("I will not be able to run command or approve"). New feedback: trees are low-poly and look bad -> tree kit v2 (v2/sets/scripts/tree_kit_v2.py). Colab: old account lost GPU quota (G4/L4 refused), a second Google account was used via a non-interactive OAuth paste; that account allows ONE session (L4). Farm lessons: farm_out cache on VM re-sends old bad frames (wipe it after a texture fix); push external texture dirs (assets/ph) to the VM; builders' est_s_per_frame were 2.5x high which blocked mac_ok; light-push must exclude big folders (sound 5.8 GB). Related: [[dharasana-telegram-long]].

**Update 2026-12-07 00:30:** tree kit v2 (procedural gulmohar/mango/neem/peepal/banyan/palms, 4.5-31k tris each) swapped into 10 sets; frames got 2-3x slower. Process lesson: after any set change, move (not delete) old frames to frames/shots_old_trees, wipe VM farm_out for those ids, sync sets to the VM, THEN restart the farm (shot_farm computes its queue at start). The tree artist's re-render list missed wide shots (v182 rail wide, v130, v167, v204): do a contact-sheet check of rendered shots not on the list. Bulsar stop sound was keyed 0.5 s late vs the shot (v050 stops at frame 47 = 1.92 s): read F_STOP in the shot script when keying sync SFX.

**Update 2026-12-07 05:30 (v2 finished, not uploaded):** final `Videos/Long/2026-12-06/dharasana-telegram-v2/final/film_v2_1080p.mp4` 12:43; docs/REPORT.md lists everything. Reviewers: retention FAIL (exit 0:44 at the film-trivia aside a1_2; 0:36-1:24 is "and then"), originality FAIL then fixed 1-7. Lessons:
- VM (Colab) renders silently lost the ground texture on 4 shots (pink ground). The reviewer's magenta scan found only 1. Scan EVERY frame for pink (r>150, b>140, g<r-50, g<b-40 on >3% of pixels) after any VM render, and push external texture dirs first.
- Shots listed in farm/TWOS.txt must be rendered `--every 2`; a dir with the full frame count is read at 12 fps = half speed (v101, v301). Compare file count with READY.frames.
- render_shot.py SKIPS frames that already exist: move old frames away before re-rendering a changed shot.
- A stray GUI Blender (`--python open_setA.py`, left by an agent) used 5-7 cores for 8 h and slowed every render: `ps` for Blender GUI before starting a farm.
- doc_timeline gives cites a 3.5 s minimum; photo credits must match the photo seconds: use `v2/tools/patch_edl_v2.py` after doc_timeline.
- doc-* and film-* reviewers have no write tool: save their final reply yourself (JSONL in the task output file).
- Narration claims must match FACTS wording (police officer vs Director of Information); re-voice with doc_voice.py --only <beat>, then pad the take to the old duration so timings stay.
- Open owner decisions: trim a1_2/a1_7 (v2b), held 8-15 s shots, new face template (all cast share one face), mannequin hands v187/v226.
