---
name: kanchi-vijay-3d-project
description: Kanchi Vijay 3D remake - 1080p final delivered 2026-12-08, owner uploading it themselves
metadata:
  type: project
---

Project sources: `Projects/kanchi-vijay-3d/` (web/film.html live preview on vite port 5190, web/render.mjs, build_audio.py, web/sheetfilm.html for stills). Outputs: `Videos/Long/2026-12-08/kanchi-vijay-3d/`. The older `kanchi-vijay/` delivery stays untouched.

State 2026-12-08: owner approved the 720p draft (only change asked: spoken ଅଜା, see [[odia-aja-pronunciation]]). 1080p final in `final/`, `docs/YOUTUBE.md`, thumbnails in `thumb/`, judge PASS (`docs/JUDGE_FINAL.md`). On 2026-12-08 the owner said they would upload it themselves now (upload not verified). Polish offered and not taken up: king's head cut off in S029, speaker slides under captions in S042 and S085, narration c3 says ଶିଳାଲେଖ (stone) for the copper plate. Horse pairing (Jagannath white, Balabhadra black) was shown to the owner and accepted with the draft.

Rig bug in the delivered final: standing Mili has no legs under the skirt (visible about 5:45). `look.showLegs` in `web/src/cast/draw.js` fixes it, but only `web/charref.html` sets it so far; set it on the `mili` look before any re-render. Character reference sheets and thumbnail prompts are in `thumb/ref/`.

The framing check built into [[history-doc-3d-skill]] found more in the delivered film: the speaker leaves the frame in S008, S013, S023 and S039. Its music also stops mid-note at the very end (no fade), and Mili's legs are hidden by their stool in veranda shots.

**How to apply:** do not upload or change the picture without the owner asking. Run `touch web/src/film.js` after adding a new shots file, or vite will not load it.

Observed 2026-12-09 in the delivered 1080p: around 6:23 the commander sits on the horse's neck, ahead of the saddle (old `seat()` offset). Fix exists in the history-doc-3d template; re-render only if the owner asks.
