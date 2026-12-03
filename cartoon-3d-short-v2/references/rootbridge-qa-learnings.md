# Production QA Learnings from `rootbridge-short` (2026-12-01)

Hard-won Three.js + Remotion rules extracted from 5 independent visual-gate rounds (`13 -> 5 -> 5 -> 4 -> 1 -> 0` blockers, final `gate30.py` `27/30 PASS`) on **"Why India Grows Bridges Instead of Building Them"** (`vinyl_cast.ts` + `meghalaya_world.ts` + `visuals_3d.ts`). Follow these on every new build to pass the visual gate on **Round 1**.

---

## 1. Geometry & Grounding Traps (Zero Floating / Detached Parts)

1. **Sample full trunk footprints on slopes (`minGroundY`):**
   - Never ground large trees (`peepal`, `banyan`, wide rock clusters) using only `terrainHeightAt(tx, tz)`. On steep cliff/riverbank slopes, terrain can drop `> 2 m` across a `1.5 m` trunk radius, exposing a hollow floating trunk underside!
   - Always sample `min(terrainHeightAt(tx + dx, tz + dz))` across an 8-point `±1.6 m` footprint ring and embed `-1.4` to `-1.5 m` below `minGroundY`. Keep cliff-top trees on flat upper plateaus, not cliff walls.
2. **Dynamically anchor moving structural joints every frame:**
   - If a bridge deck, crane, or platform translates or tilts over time (`deckY + Math.sin(rotZ) * x`), NEVER hardcode static vertical suspender/cable lengths.
   - Create unit-height cylinders (`height = 1.0`) and recompute each rod's `scale.y` and `position.y` inside `updateEnv` every frame so BOTH front and back rows stay anchored `~4 cm` into the moving deck with zero air gap and zero poke-through.
3. **Ring-snapped arc-length tube growth (`setTubeGrowth`):**
   - Always grow `TubeGeometry` using exact ring multiples (`rings * radialSegments * 6` in `setDrawRange`) and place pointed tip caps with `curve.getPointAt(u)` / `curve.getTangentAt(u)` (arc-length!) so growing roots/vines/pipes never show jagged sawtooth triangles.
4. **Hide world backdrop on elevated isolated dioramas:**
   - When placing elevated cutaways/relief maps/macro cross-sections (`y = 22..36`), toggle `worldBgGroup.visible = false` so distant horizon hill spheres or low clouds never appear floating in the sky behind the diorama.
5. **Map pins vs. miniature trees (radial + sightline clearance):**
   - Never use bare 3-sphere/cone blob trees on 3D relief maps — use scaled modelled GLB trees (`scale ~0.07–0.08`) restricted to outer perimeter ridges.
   - Enforce **both** radial clearance (`>= 1.60 m`) **and** oblique camera-ray sightline exclusion (`!(|px - ox| < 0.90 && pz < oz && oz - pz < 2.1)`) between every map pin and every tree so no pin ever embeds in or peeks out of a canopy. Align ground rings to the exact hillside surface normal (`normal76(x, z)`).

---

## 2. Character Posing, Framing & Occlusion Rules

6. **Valid `HandPose` keys & natural arm routing:**
   - Never pass an unlisted `HandPose` string (e.g. `"open"` instead of `"relaxed" | "wave" | "point" | "fist"`) — it hides all hand meshes.
   - Never drive cross-torso `setWorldGripHand` targets (causes arms to clip through the chest); use clean forward local-space wrist targets or verify every grip at 1:1 crop.
7. **Single-direction evenly spaced bridge/path walkers:**
   - On narrow decks/bridges, move all commuters on a given deck in **one direction** (`+1` lower deck, `-1` upper deck) spaced uniformly (`>= 3.4 m`) using deterministic shot-local time `(frame - s.f0) / FPS` — making head-on character collisions mathematically impossible.
8. **Zero foliage/pole occlusion on stationary held shots:**
   - Before locking any wide/held shot with stationary villagers, inspect **1:1 crops of both left and right banks** after the **final** coordinate tweak (even a `0.25 m` backward nudge can put a character's eyes inside a foreground tree branch!). Keep `z`-foreground bank trees and pennant poles cleanly behind or well outside character sightlines.

---

## 3. Lighting, Clean VFX & Anti-Cheat Motion

9. **Never fake `motion_check.py` with floating gimmick particles:**
   - Do NOT add flat `PlaneGeometry` V-box birds, giant floating diamond leaf polygons, or spinning calendar cards around props to inflate optical flow — independent visual reviewers rightly reject them as defects, and removing them later drops `motion_check.py`.
   - Instead, earn real optical flow natively on the 540p draft via **larger hero 3D transformations, faster camera parallax dollies/orbits (`35°–75°`), and wider character locomotion** across every 1.5–2.2 s beat.
   - Cull rain streaks within `4.8 m` of the camera lens (`drop.position.distanceTo(camPos) > 4.8`) so no raindrop becomes a giant white plank across the foreground.
10. **Simultaneously satisfy `mean_HSV_V >= 0.60` AND `score_short.py mean brightness <= 0.69`:**
    - Storm/rain/underground soil scenes tend to dip below `0.58` unless soil strata are warm mid-tones (`#885C38`–`#A87648`) and storm shots get boosted fill/hemisphere light (`bright: 0.89–0.92`).
    - Meanwhile, bright sunlit outdoor scenes and white-sky dioramas can push whole-video `mean brightness` slightly above `0.69` (`0.695` in `rootbridge-short`) — keep standard outdoor `bright` around `0.75–0.77` and bright dioramas around `0.81–0.82` so **every frame clears `>= 0.60`** while the overall mean stays cleanly inside `0.64–0.68`.

---

## 4. Fast Surgical Shot-Patching & High-CTR Thumbnail Workflow

11. **80% faster single-shot QA patching:**
    - When the independent visual gate passes 29/30 frames and flags only 1 shot (`f0..f1`), verify the fixed shot at 1:1 crop first (`remotion still`), then render **only** `--frames=f0-(f1-1)` plus `Handles` (~15–20 s total!), frame-splice those exact frames into `raw_2K.mp4`, re-run `finish_video.py`, and have the independent reviewer re-verify the patched shot + transitions (`f0 - 0.3s` to `f1 + 0.3s`).
12. **Clean-Art + Crisp PIL Typography Thumbnails (9:16 + 16:9):**
    - Generate **text-free** Pixar/vinyl-chibi hero artwork leaving clean azure sky headroom (top 28% for `9:16`, top-left 38% for `16:9`), inspect at full size, then composite razor-sharp PIL typography (crimson rounded number pill + bold dark-stroked white/gold-gradient headline, saved as JPG `< 2 MB` + PNG + clean original). Eliminates AI text typos and guarantees consistent channel branding.
