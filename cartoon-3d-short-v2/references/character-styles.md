# Channel Character Style Catalog (5 Styles)

Always ask the user which style they want in Step 0 (unless already named in the prompt). Never mix incompatible character styles in the same short unless an intentional cutaway/contrast calls for it.

---

## Style 1: Pixar / Vinyl-Chibi 3D Stickman *(Recommended Default)*

- **Visual signature:**
  - Warm ivory-porcelain chibi heads (`rx/ry/rz` rounded squash, soft pink rosy cheeks, warm subsurface peach wrap shading).
  - Big glossy 3D obsidian oval eyes with dual white catchlight pearls + smooth blinking lids.
  - Sculpted 3D floating curved brows + recessed crimson smiling mouths with pink 3D tongue (plus swappable O-mouth, worried frown, curious smirk).
  - Smooth tapered glossy 3D hair locks, cultural headwear (headbands, Khasi cloth caps, hard hats, top hats, crowns), and snug curved 3D glasses.
  - **Jointless smooth matte-charcoal rubber-hose limbs** (analytic 2-bone IK curved quadratic Bezier tubes — **ZERO ball-joint beads!**).
  - Plump puffy off-white 5-finger cartoon gloved hands (wave, point, fist, open, relaxed + world-space prop grip solver).
  - Plush layered sculpted 3D outfits (belts, buttons, sashes, woven patterns, conical baskets, backpacks).
- **Kits & Reference Files:**
  - **Three.js / Remotion (fast ~3–6 min 2K shorts):**
    - `/Volumes/Learning/KevitChannel2DAnimation/elephants-bees/src/videos/rootbridge/cast/vinyl_cast.ts`
  - **Blender 5.2 Cycles (premium Pixar clay lighting & soft shadows):**
    - `/Volumes/Learning/KevitChannel2DAnimation/vinyl-stickman-test/scripts/vinyl_stickman.py`
    - Reference renders: `vinyl-stickman-test/renders/vinyl_stickman_match_5s.mp4`, `vinyl-stickman-test/renders/gangasagar_makeover_still.png`
- **Best for:** Modern viral explainers, "Why India..." stories, upbeat historical/science shorts, friendly high-appeal thumbnails & 0–2 s face hooks.
- **Watch-outs:** Keep rubber-hose arm targets within natural reach (`<= 0.38 m` in local torso scale) so arms bend with cute curved elbows rather than stretching straight; keep upper-deck/balcony rails below `0.64 m` for adult height (`scale 1.48–1.58`) so mouths stay 100% clear.

---

## Style 2: Simple / Classic Stickman *(Older Channel Style)*

- **Visual signature:**
  - **3D Polyfork Stickman variant:** Matte-white round sphere head with crisp painted 2D Canvas face expressions (`face.ts`), skinny black ball-jointed Mixamo-rigged 3D limbs driven by **37 CC0 UAL mocap animation clips** (`Idle, Walk, Run, Sprint, Talking, Sitting, Driving, Knockback, Pushing, Holding torch, Calling from rail...`), dressed in bright geometric 3D torsos/saris/kurtas/uniforms.
  - **2D SVG Stickman variant:** Minimal crisp SVG FK stick figures (`31` poses, `8` expressions, auto-grounded feet, non-skating distance-locked walk cycles) acting inside 2.5D Depth-Anything parallax scenes.
- **Kits & Reference Files:**
  - **3D Polyfork Stickman + 37 Mocap Clips (Three.js/Remotion):**
    - `/Volumes/Learning/KevitChannel2DAnimation/elephants-bees/src/videos/gangasagar3d/cast/stickman.ts` (`face.ts`, `cast.ts`, `poses.ts`, `CastLab.tsx`, `stickman_parts.glb`, `clips/*.json`)
    - Also used in `bhopal3d` and `slothbear` projects.
  - **2D SVG FK Stickman:**
    - `~/.claude/skills/stickman-long/templates/remotion/src/stick/rig.tsx`
- **Best for:** Fast physical-action / crowd / vehicle / survival / disaster explainers where 37 ready-made full-body mocap actions (`Run, Sprint, Knockback, Driving, Crouch, Sitting, Hard landing`) immediately produce high `motion_check.py` scores.
- **Watch-outs:** User noted ball-jointed limbs feel less premium than Style 1; only pick when the user asks for "simple stickman" / "older stickman" or wants heavy mocap action variety fast.

---

## Style 3: Ramu Kaka / ToonStudio Style *(Channel Mascot & Indian Village Look)*

- **Visual signature:**
  - Clean Indian 2D/3D cartoon anatomy with consistent `#3A2416` dark-brown ink outlines, warm flat color + cel-shadow crescent + soft highlight, big white-sclera glossy eyes with dark iris (`#231815`) and two white glints, blush `#D07A62`, 9 lip-sync mouth visemes (`X, A–H`).
  - Starring recurring channel characters: **Ramu Kaka, Dada, Ramesh, Birju, Kamla, Munni, Chhotu, Golu**, plus Indian village archetypes (`village_elder_3q`, `village_man_3q`, `village_woman_3q`, `village_boy_3q`, `village_girl_3q`) and western character rigs (`dale`, `hank`, `gus`, `prof`, `officer_pitt`).
- **Kits & Reference Files:**
  - **2D Cutout Sprites in 3D World (Three.js/Remotion or Blender 2D Cutout):**
    - `~/.claude/skills/cartoon-3d-short/templates/characters/render_sprites.py` & `sprites.ts`
    - `/Volumes/Learning/KevitChannel2DAnimation/cartoon/assets/characters/` (24-bone `biped_cutout_v1` puppets)
    - Skill: `~/.gemini/config/skills/toonstudio-cutout-pipeline/SKILL.md`
  - **3D Toon-Shaded Blender Village Cast:**
    - `~/.gemini/config/skills/village-world-3d/scripts/people.py` (with `villagers.py`, `vehicles.py`, `world.py`, `flora.py`)
- **Best for:** Indian village stories, moral/folk tales, Ramu Kaka episodes, dialogue-driven comedy shorts requiring 9-viseme lip-sync.
- **Watch-outs:** Sprites rendered from ToonStudio are pre-shaded (do not over-light them in Three.js); in Blender `village-world-3d`, enable `use_backface_culling_shadow` on inverted-hull ink shells.

---

## Style 4: Bold Vector 2.5D Card Cast *(Royal / Lit-World Canvas2D Puppets)*

- **Visual signature:**
  - Crisp Canvas2D flat-shaded vector characters rendered onto `600×1000` (people) or `1000×900` (animals) lit cards on the `NOINK` layer inside a Three.js lit world — big clean expressive faces, pure ornamented garment colors, bold constant outline, necks integrated into `head()`.
  - Includes rich dedicated vector animal/creature rigs (elephants with 6-point trunks, lions, zebras, goats, sacred cows, whales, seagulls) plus the viral **2.5D bean-head cutout** variant (`ceaser-shorts-video`).
- **Kits & Reference Files:**
  - **Human Vector Cast:** `~/.claude/skills/cartoon-3d-short/templates/characters/royal_cast.ts` (`RoyalCastSheet.tsx`, `royal_cast_sheet.jpg`, `royal_cast_poses_sheet.jpg`)
  - **Animal / Creature Vector Kits:** `~/.claude/skills/cartoon-3d-short/templates/characters/{animals,elephant_family,farm_creatures,beach_creatures}.ts`
  - **2.5D Bean-Head Method:** `~/.claude/skills/ceaser-shorts-video/SKILL.md`
- **Best for:** Animal/nature true stories (elephants, ants, whales, goats), royal/historical gag shorts, ultra-fast Canvas2D pose-switching comedy (e.g. rolling a head-on goat card sideways like a plank).
- **Watch-outs:** Keep 2D cards `>= 2 m` clear of 3D walls so angled faces never clip into geometry; ensure camera orbits stay within `±35°` of the card plane so cards never turn razor-thin.

---

## Style 5: Specialty — Hand-Inked Cel (5A) OR Stylized Period Blender 3D (5B)

- **5A — Hand-Inked Old-Cartoon Cel (2D-in-3D):**
  - *Look:* Variable-width dip-pen sepia ink (`#170b08`, `inkkit.stroke()`), expressive caricature proportions (lumpy big heads, wrinkles/jowls/moustaches), short ticks-and-dots shading, locked 4–5 colour flat palette acting inside a cel-lit Three.js world with warm vintage film pass.
  - *Kits:* `~/.claude/skills/inkcel-3d-short/SKILL.md` · `/Volumes/Learning/KevitChannel2DAnimation/elephants-bees/src/videos/inkcel1/cast/draw_cast.py`
- **5B — Stylized Period / Realistic Blender 3D Cast:**
  - *Look:* Full Blender 5.2 sculpted/rigged 3D human anatomy with period costumes (Georgian/Stuart/colonial/modern uniforms, drapery, hats), EEVEE toon+Freestyle ink (`zelva-shorts-3d`) or realistic PBR Cycles (`zackd-3d-shorts`, `england-shorts`), strict solved hand grips (`hand-grips.md`).
  - *Kits:* `~/england-shorts/kits/lib/{ckit,garb,gchars,georgian,gkit,grips,people,poses,tchars,tkit,vkit}.py` · `/Volumes/Learning/KevitChannel2DAnimation/elephants-bees/src/videos/englandusa3d/cast/rig.ts`
- **Best for:** Dramatic historical reconstructions, heroic true-story biopics, engineering/science explainers needing realistic proportions or graphic-novel editorial flair.
- **Watch-outs:** Whenever a 3D Blender character holds or touches ANY prop, follow `~/.claude/skills/katoon-video-playbook/references/hand-grips.md` verbatim (pose body/arm first -> solve hand ON prop -> `Child Of` inverse from evaluated pose -> verify 900 px side close-up).
