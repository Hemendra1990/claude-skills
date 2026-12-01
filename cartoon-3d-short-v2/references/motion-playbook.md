# Anti-Still-Frame Motion Playbook (How to Pass `motion_check.py` & Keep Viewers Hooked)

## Why Videos Feel "Still / Boring" Even With Camera Glides

`motion_check.py` measures optical flow (Farneback at `180×320`) and **subtracts the median flow vector** (which removes plain uniform camera pans/drifts!). The remaining p90 residual flow is `loc` = **real subject & parallax motion**:
- **Gate:** `<= 45%` of seconds with `loc < 3.0` **AND** `mean(loc) >= 5.0`.
- **The trap:** If a short has 20 slow 3-second shots where characters stand in one spot gently waving their hands (`±5 cm`) while the camera drifts slowly sideways, the viewer's eye sees a **static tableau**, and `motion_check.py` drops to `mean ~1.2–1.6` (`85–97%` low seconds).

---

## Rule #0: ZERO "Dancing Puppets" — Visualise Word by Word!

The #1 mistake in code-generated 3D shorts is lining up cute characters on a bridge/street and making them bounce and wave their arms while the narrator reads facts. Viewers immediately see through it: **"only the puppets are dancing, no visualisation word by word."**

Replace puppet-waving with **literal animated 3D visualisations timed to each spoken phrase**:
- **Growth / Time:** Animate curve `drawRange` / segmented spline extrusion so roots, vines, walls, or bridges *literally grow across the screen* in front of the viewer.
- **Speed / Numbers / Geography:** Build live 3D relief maps with popping location pins, animated 3D gauges/thermometers/rain-cylinders filling up, flipping 3D day/year calendars (`DAY 1 -> DAY 2 -> DAY 3`, `YR 25 -> YR 150`), and glowing 3D route lines that snap with a bold `X`.
- **Material Failure / Physics:** Animate shaders/masks so mold or rust visibly creeps across a surface, planks splinter and splash into rising water, metal strands fray and whip-snap with bright sparks.
- **Hidden Science ("How?"):** Dive straight into dedicated **3D cross-section cutaways** (underground soil slice showing roots branching downward; anatomical slice showing two circular wood cores swelling, peeling bark, and merging into one solid glowing core).
- **Characters Only Act the Verb:** Characters NEVER stand idle waving at camera during an explanation beat — they dig soil, lower a sapling, physically coil a root around bamboo, leap back when a bridge breaks, or walk loaded with market goods. On pure map/gauge/cutaway beats, drop the characters so the 3D diagram owns 100% of the frame!

---

## The 7 Laws of Dynamic Cartoon 3D Motion

1. **The 1.8-Second Visual Escalation Law:**
   - Never hold the same shot size, angle, and character stance for > 2.0 s.
   - Aim for **28–38 shots/beats per 60 s** (1.5–2.2 s average), OR insert mid-shot **action state transitions** (e.g. character enters frame running -> skids to a stop -> jumps back as prop collapses!).
2. **Real Locomotion Over Idle Wiggles:**
   - Move leads across `1.5–3.5 m` of world space during a 2-second beat (walking, jogging, running, marching, scrambling up stairs, diving aside, stepping toward the lens).
   - Pair locomotion with strong vertical squash/bounce (`0.06–0.12 m`), opposite arm/leg stride (`walkAmp 0.9–1.1`), torso lean (`±12°`), and expressive head turns.
3. **Big Silhouette Acting & Pose-to-Pose Snaps:**
   - Instead of soft continuous sine-wave hand waving, choreograph **clear pose-to-pose action beats** with 6–8 frame ease-out snaps + overshoot:
     - `0.0–0.6 s`: character leans back winding up / looking shocked (`hands up`, wide O-mouth),
     - `0.6–1.2 s`: lunges forward slamming/pointing/throwing/pulling (`torso pitch +20°`, arm fully extended),
     - `1.2–1.8 s`: recoil + big expression swap (`proud grin` or `dizzy wobble`).
4. **Multi-Plane Parallax Camera Moves (Not Flat Sideways Drifts):**
   - Uniform sideways pans get subtracted out by `motion_check.py` AND feel flat to human eyes!
   - Use **depth-rich camera moves** that create huge foreground-vs-background parallax:
     - **Fast Push-In / Pull-Out (Dolly Zoom / Crane):** moving `3–6 m` along the Z-axis past foreground foliage/arches/props creates massive natural differential optical flow!
     - **Orbit Arcs (`35°–75°` around hero):** rotates background past foreground rapidly while keeping the hero face locked center!
     - **Whip-Pan / Swooping Crane Transitions:** fast eased acceleration (`u^3` / smootherstep) connecting two zones.
     - **Impact Camera Kicks (`KICKS`):** 7-frame decaying alternating roll/vertical shake synced to every physical crash, stomp, thunderbolt, or punch word!
5. **Hero Prop & Mechanism Physics (Every Beat Moves Something Big):**
   - Bridges bend, crack, splinter, and splash; water surges with rolling waves & foam; saplings pop up & unfurl leaves; ropes/roots coil and tighten visibly across the frame; gears spin; doors burst open; lightning forks across the sky; papers/coins/leaves scatter in wind.
   - Make the moving prop fill **`>= 25%` of the frame** during its beat so it carries huge readable optical flow.
6. **Active Multi-Lane Crowds & Secondary Movers:**
   - Background extras should **walk/run steadily across the full width of the frame** (`1.6–2.4 m/s`) on clear background lanes (never colliding behind hero heads!), accompanied by moving vehicles, drifting boats, fluttering banners, swirling mist/rain, or gliding birds.
   - **Never** cheat `motion_check.py` with ugly giant bird flocks or confetti over faces/EndCard — earn every point with story-motivated action!
7. **Always Run the 45-Second 540p Draft Motion Gate BEFORE 2K:**
   ```bash
   # Render fast 540x960 draft (~35-50s on Apple Silicon)
   npx remotion render "$BUNDLE" <Slug>Draft out/draft_540p.mp4 --codec h264 --crf 22 --gl=angle --concurrency=4 --log=error
   # Run motion_check.py BEFORE spending 6-10 min on 2K!
   ~/.cache/retention-short-venv/bin/python ~/.claude/skills/retention-story-short/scripts/motion_check.py out/draft_540p.mp4
   ```
   - Read the `low seconds:` list and fix EVERY flagged cluster (`3+` consecutive low seconds) before rendering 2K.
   - Target: **`<= 35%` low seconds** and **`mean subject motion >= 5.5`** on the 540p draft (2K reads ~0.5–1.0 points tighter than 540p/share, so aiming for `>= 5.5` on draft guarantees a solid 2K PASS!).
