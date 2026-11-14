# Simulation: cloth and smoke

Each tutorial uses one simulation, both small and both set up near the end of the work. Tutorial 1 says why:
cloth is heavy, so it is done last, after the animation it reacts to is finished (said 50:10).

## Cloth: a towel dropped on a character (tutorial 1, 1:34:32 to 1:46:53)

**Purpose.** A towel falls over the animal's eyes at a cue and stays there while the animal moves.

### Steps (all obs)

1. Put the 3D cursor on the target (Surface Project snapping). Shift+A > Plane. Scale to a towel, lift it above
   the head.
2. Densify: loop cuts (3, 1, 4), then Subdivide three times.
3. Physics > Cloth. Leave the settings at their defaults.
4. Cache > Simulation Start = the cue frame (83). Until then the towel hangs still.
5. Give the **body mesh** Physics > Collision. An armature cannot take Collision (obs 1:38:04).
6. Play. The default cloth slid off the snout by frames 108 to 113.
7. Fix, in the order the artist did:
   - enlarge the towel in Edit Mode and Ctrl+A apply Location, Rotation, Scale;
   - add a small ground plane under it as a second collider, private to the cloth (said 1:40:07);
   - cloth Collisions Quality up; Self Collisions on;
   - **collider Friction 5 raised to 80** (obs 1:41:40);
   - cloth Object Collisions Distance down to 0.001 m, Self Distance to 0.00307 m.
8. Cache > Simulation End = the last frame (289). Bake All Dynamics.
9. Shade Smooth; add a Subdivision modifier **after** Cloth; add a material.
10. Key the towel's visibility off before its cue (off 89, on 90).
11. Re-key the hand on the frames where it passes through the baked cloth.

### Values at bake time (obs 1:42:10 to 1:45:12; quality, distances, start, end and friction rechecked by the lead)

| Group | Setting | Value | Changed? |
|---|---|---|---|
| Cloth | Quality Steps / Speed Multiplier | 5 / 1.000 | default |
| Physical | Vertex Mass / Air Viscosity / Bending Model | 0.3 kg / 1.000 / Angular | default |
| Stiffness | Tension / Compression / Shear / Bending | 15 / 15 / 5 / 0.5 | default |
| Damping | Tension / Compression / Shear / Bending | 5 / 5 / 5 / 0.5 | default |
| | Pressure, Internal Springs, pin group | off, off, none | default |
| Collisions | Quality | 5 (tried 2, 4, 3, 4) | changed |
| Object Collisions | Distance / Impulse Clamping | 0.001 m / 0.000 | Distance changed from 0.015 |
| Self Collisions | on, Friction 5.000, Distance 0.00307 m | | turned on; Distance from 0.015 |
| Cache | Simulation Start / End | 83 / 289 | changed from 1 / 250 |
| Cache | Disk Cache | off: 207 frames in memory, 19.0 MiB, about 20 s | |
| Collider (body) | Friction | 80.000 | changed from 5 |
| Collider (body) | Damping / Thickness Outer / Inner / Single Sided | 0.100 / 0.020 / 0.200 / on | default |
| Modifiers | Subdivision after Cloth | Catmull-Clark, viewport 1, render 2 | added |

Not readable: the towel's vertex count and final size; the ground collider's values.

### Python (tested)

```python
sim.add_collider(body_mesh, friction=80.0)
towel = sim.cloth_towel(location=(x, y, z), size=(1.25, 0.9), cuts=22, sim_start=20, sim_end=96)
sim.finish_cloth(towel)          # smooth + Subdivision after Cloth
sim.bake_all(scene)
ah.visibility_keys(towel, [(19, None)])
```

`cloth_towel` sets every value in the table. `cuts=22` is mine (the tutorial's density was unreadable). Tested
in the demo: the towel drops, drapes over a sphere and stays to the last frame.

**Order (tested, mine).** The tutorial bakes first and finishes after. Either order gives the same drape (same
height range in the test), but finishing after the bake leaves the cache flagged "outdated". Finish first, then
bake, and the flag stays clear.

### Expected result

Flat for a few frames after the cue, then draped over the collider with folds hanging at the sides
(`demo/contact_sheet.jpg`, frames 24 to 36).

### Common mistakes

| Mistake | Seen | Fix |
|---|---|---|
| Collision on the rig | obs 1:38:04 | put it on the body mesh |
| Cloth slides off | obs 1:38:42 | collider friction 80; distances as above |
| Object Distance left large (0.0373 m) | obs 1:43:32, it slipped | 0.001 m |
| Auto Keying wrote a key on the plane | obs 1:35:14 | delete it; turn Auto Keying off |
| Hands pass through the cloth | said 1:48:50: fixed by hand, camera side only | re-key the hand; the body has no hand collider |
| Changed a setting and nothing changed | a baked cache is locked | `sim.free_bakes()`, change, bake again |
| Cache flagged outdated at render | tested: appears after editing the cloth object or jumping frames | a baked cache still plays; re-bake only if settings changed |
| File moved to another machine without its cache | an in-memory bake lives in the saved .blend | save after baking, or use Disk Cache |

## Smoke: steam from a basin (tutorial 2 part 4, 13:57 to 19:44)

**Purpose.** Low, dense vapour over a surface.

### Steps (obs)

1. Make an emitter inside the basin: duplicate the bottom face, Separate, remove its modifiers, Set Origin.
2. Object > Quick Effects > Quick Smoke. This creates `Smoke Domain`.
3. Reshape the domain in Edit Mode to slightly wider than the basin and about twice its height. The default
   domain is far too tall.
4. Domain material: Principled Volume, Color #FFFFFF, Density 5 raised to 20.000.
5. Physics > Fluid > Dissolve on, Time 3, Slow ticked (tried 5, 4, 2).
6. Play the timeline.
7. The basin is empty on frame 1, so the shot's range is moved to 50 to 200.

### Domain values (obs 16:54 to 17:40; Resolution, Dissolve and cache type rechecked by the lead)

| Setting | Value |
|---|---|
| Type / Domain Type | Domain / Gas |
| Resolution Divisions | 32 |
| Time Scale | 1.000, adaptive time steps on, CFL 4.000, timesteps 4 / 1 |
| Border collisions, Adaptive Domain, Noise | all off |
| Buoyancy Density / Heat / Vorticity | 1.0 / 1.0 / 0.0 |
| Dissolve | on, Time 3, Slow on |
| Cache | Type Replay, frames 1 to 250, Format Volumes OpenVDB |

**Not shown:** the emitter's flow settings. They are whatever Quick Smoke gives.

**No bake is shown.** The cache stays on Replay and the artist plays the timeline. No render of this shot is
shown either, so whether a Replay cache was good enough for the final frames is unknown.

### Python (tested)

```python
dom = sim.smoke(emitter_mesh, domain_size=(1.2, 1.2, 1.6), resolution=32, dissolve_time=3)
dom = sim.smoke(emitter_mesh, bake=True)        # for a background render; the file must be saved first
```

`preflight` warns while a domain is still on Replay. The settings were tested to apply; a baked smoke render was
not run here.

### Common mistakes (obs)

Smoke grey and thin until Density went to 20. Smoke climbing out of frame until Dissolve was on. Starting the
shot on frame 1, before any smoke exists.
