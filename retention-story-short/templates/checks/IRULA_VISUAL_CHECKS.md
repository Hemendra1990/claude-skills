# Visual checks automated on the Irula short (2026-11-16)

All paths are under `/Volumes/Learning/KevitChannel2DAnimation/elephants-bees/` unless they start with `~`. Each check prints a count; the gate is 0 events.

1. **Card floor check: the lowest drawn pixel of every card, every frame** (`scripts/irula-floorcard.mjs`, which runs the `IrulaFloorCheck` composition in `src/videos/irula/IrulaFloorCheck.tsx`).
   - **How it works:** it uses Remotion `renderFrames` with `imageFormat: "none"` and reads the per-frame JSON from the browser log. About 10 s for 1,708 frames. Every placed 2D actor is drawn as in the short. The script measures the lowest opaque pixel of the legs (columns round each knee and ankle) and of the whole card, including props.
   - **It fails when:**
     - the legs' lowest pixel is more than 2 cm off the surface under the actor, after the renderer's lift;
     - any drawn pixel is more than 3 cm below that surface;
     - the drawing touches the bottom edge of the card canvas ("clipped": this was the real cause of "legs inside the ground");
     - a crowd look's atlas lift and a live-card measurement disagree by more than 2 cm.
   - **It checks itself:** `--nolift` simulates the old renderer and must fail. It does: 4,736 problems, legs 25 cm under.
   - **The fix it guards** is in `src/videos/irula/actors.ts`: the canvas runs 275 design units below the feet line, not 25. `sink` is measured each draw, and the card is lifted by it in `IrulaShort.tsx`. Crowds are lifted per look in `crowd.ts` (`sinkU`).
2. **Anchor floor check** (`scripts/irula-floor.mts`, run with tsx). Every frame it checks:
   - each actor's anchor, each dog's paws and each crowd point against `floorAt()` in `src/videos/irula/places.ts` (one shared surface function: levee, pads, pits, airstairs, porch, marsh);
   - every python joint is at or above the surface.
3. **Intersection check: 3D animals against props, every frame** (`scripts/irula-hits.mts`).
   - **Props:** boxes (tables, pot shelves, posts, tank stand, pit curbs, launcher deck, stair truck, tug, carts, village houses, check-in station), a capsule for the inclined launcher and missile, and point slabs for the open pit doors.
   - **Animals:** python joints with body radius, dogs as oriented point boxes, the cobra as coil plus neck.
   - **It also flags:** pythons through pit walls, python touching dog, and actors' feet or crowd points inside props or buildings.
4. **Flicker scan** (`~/.claude/skills/zackd-3d-shorts/scripts/tools/blink_scan.py`, whole frame and lower half, through `~/irula-short/qa/gates.sh`). It catches alternating brightness at whip pans and in fast globe flights. The fix is a hard cut, or a slower camera.
5. **Score and motion** (`score_short.py` and `~/shorts-day-2026-11-15/motion.py`, both in `~/irula-short/qa/gates.sh`).
6. **Beat frames at full size.** Shot midpoints are computed from `SHOTS` with a small tsx script (see `~/irula-short/qa/shots2.json`), extracted with ffmpeg at 1440x2560, and reviewed by eye in grids (`~/irula-short/qa/beats2k_*`). The eye check covers:
   - a face cut at an edge;
   - floating, sunk or clipped cards and objects;
   - labels or planes passing at the lens;
   - a missile pointing at the airliner.

Lessons worth folding into the gate:
- Measure the drawn result, not the anchor. A card whose drawing is clipped by its own canvas looks sunk while every anchor test passes.
- Make each check prove itself once with a deliberately broken input.
