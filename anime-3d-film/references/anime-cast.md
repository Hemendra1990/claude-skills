# Anime cast from VRoid VRM avatars

Why anime: on 2026-11-21 the user rejected the realistic MPFB cast of the Aakhri film: "characters are not properly rigged,
teeth are looking like monster teeth ... the story line is very good but just that the characters are not good". In
open-mouth visemes, MPFB faces show realistic teeth and a tongue that look monstrous at film size, and realistic people fall into the
uncanny valley. VRoid avatars carry a clean humanoid rig and VRoid's expression keys (A/I/U/E/O, blink, sorrow,
angry, surprised), and their mouths open into clean anime shapes. The same story, sets, train and voices with the anime cast got
"I like it".

## Contents
1. One-time setup (add-on, models, licences)
2. Choosing a model per character
3. What `anime_cast.py` does, and the cast.json fields
4. Gate checks for the cast
5. Problems seen and their fixes

## 1. One-time setup

**VRM add-on.** "VRM format" 4.10.5 from extensions.blender.org (MIT/GPL). Blender's online access is off here, so
`extension sync` fails. Download the zip once (ask the user before any download) and install it from the file:

```bash
/Applications/Blender.app/Contents/MacOS/Blender -c extension install-file -r user_default -e ~/Downloads/vrm-*.zip
```
`bpy.ops.import_scene.vrm(filepath=...)` then works in `-b` runs. The MToon materials it builds are ordinary node
trees, so a packed .blend renders on a Colab VM without the add-on (checked on the Aakhri farm).

**Models.** VRoid sample avatars from github `madjin/vrm-samples` (already downloaded: `~/aakhri-train-film/anime/vrm/`,
84 MB: AvatarSample_A, AvatarSample_B, AvatarSample_C, HairSample_Male, Vita; `masc_vroid.vrm` fails to import (CANCELLED), so leave it out).
Put downloads in their own folder, not inside a skill.

**Licence.** Read it from each file's embedded glTF JSON before use (`scripts/probe_vrm.py -- VRM_DIR` prints a LICENCE line per file from the VRM meta, `extensions.VRM.meta` for 0.x and
`extensions.VRMC_vrm.meta` for 1.0, then height, bones, Fcl keys and meshes; `--detail NAME` lists bones, keys and materials).
Read on 2026-11-21: HairSample_Male and Vita are CC0; AvatarSample_A/B/C (author VRoid,
licence "Other") allow commercial use, everyone as user, and violent use, which a horror film needs. Record what you used in
YOUTUBE.md credits when the licence asks for it.

## 2. Choosing a model per character

| Model | Body | Use it for |
|---|---|---|
| AvatarSample_A | girl, bob, cardigan + skirt | young woman lead (Aakhri: Meera) |
| AvatarSample_B | girl, long twin-tail hair, ribbons, crop top + jacket | a stylish or modern young woman; the ribbons read as cute, so not for horror leads |
| AvatarSample_C | boy, hoodie | young man lead (Aakhri: Arjun) |
| HairSample_Male | young man, spiky hair, hoodie, 1.81 m | any man; recolour + props make different people (Aakhri: Mohan and Ramesh both) |
| Vita | girl, CC0 | spare young woman |

There is no old person, child or adult woman in a sari in this set. Recolouring and props carry a lot of the difference
(Aakhri: grey hair, cap and glasses made HairSample_Male read as the station master), but the face stays young. Say so at the cast gate, as was done for Ramesh.
Two characters on one model share a face shape, so stage them apart and give them different hair and costume colours. For new
body types, VRoid Studio (free) exports VRM; ask the user before installing it.

## 3. `scripts/anime_cast.py` and cast.json

```bash
Blender -b --python ~/.claude/skills/anime-3d-film/scripts/anime_cast.py -- anime/cast.json [--only Meera,Arjun]
```
It writes one `.blend` that the film engine loads exactly as it loaded the MPFB `chars.blend`:

- **Collections and names.** `CH_<Name>` holds `<Name>.rig` (at the origin, facing -Y) and `<Name>.<Mesh>` meshes as rig children
  (`.Body`, `.Face`, `.Hair...`).
- **Bones renamed to MPFB names** (vertex groups follow automatically): Spine→spine04, Chest→spine03, UpperChest→spine02,
  Neck→neck02, Head→head, Shoulder→clavicle, UpperArm→upperarm01, LowerArm→lowerarm01, Hand→wrist, UpperLeg→upperleg01,
  LowerLeg→lowerleg01, Foot→foot, ToeBase→toe1-1, Thumb..Little→finger1..5-1..3 (all `.L/.R`).
- **Dummy bones.** MPFB-only bones that the pose code touches (spine01, spine05, neck01, neck03, upperarm02, lowerarm02,
  shoulder01) are added as tiny non-deforming bones with `bone["dummy"] = 1`. `poses.real()` skips them; `spine()` and `head()`
  renormalise their shares over the real bones; `palm_to()` twists on lowerarm01 + wrist when lowerarm02 is a dummy.
- **Face units.** The VRoid `Fcl_` keys are copied into MPFB face-unit keys: MTH_A→x_mouth-open, MTH_U→x_mouth-pursing,
  MTH_I→x_mouth-corner-puller, MTH_Sorrow→x_mouth-depression, EYE_Close_L/R→x_eye-left/right-closure,
  EYE_Surprised→x_eye-*-opened-up, EYE_Angry→x_eye-*-slit, BRW_Sorrow→x_eyebrows-*-inner-up, BRW_Angry→x_eyebrows-*-down,
  BRW_Surprised→x_eyebrows-*-up. Left/right split by vertex x (+X = the character's left). There is no x_mouth-compression
  (m/b/p closures); the lip-sync curve's compression value has nothing to drive, and it was not missed.
- **Recolour** with numpy HSV on per-character copies of the MToon base + shade textures (`img.pack()`), matched by
  material name: HAIR/FaceBrow → hair, SKIN → skin multiply toward the target, EyeIris → brown, Tops/Bottoms → cloth hue.

Top level: `vrm_dir`, `out` (the cast .blend), `cast` {Name: fields}, optional `cloth` {name: [hue, min_sat, value_scale]}.
The Aakhri file is `examples/aakhri/anime/cast.json`. `--only Name` rebuilds just that character inside the existing `out`.

| Field | Values |
|---|---|
| `src` | VRM file name without `.vrm` |
| `hair` | `black` (blue-black, low value), `grey`, `brown`, `keep` |
| `skin` | display RGB like `[0.80, 0.61, 0.48]` (Indian tones 0.70-0.86 red), or `keep` |
| `iris` | `brown` (default) or `keep` |
| `tops`, `bottoms` | yellow, brown, navy, maroon, green, red, white, or a name added under top-level `"cloth": {"name": [hue, min_sat, value_scale]}` |
| `scarf` | `true` (red) or `[r, g, b]`: slim wrap on the collar + two tails, skinned to spine02 |
| `cap` | `true`: peaked cap; the crown clears the skull top and hides the hair inside it (MASK modifier). `cap_color` / `band_color` [r,g,b] (default railway navy + gold; a bus conductor's khaki: `[0.30, 0.25, 0.12]`) |
| `glasses` | `true`: round rims at the `J_Adj_*_FaceEye` bones + bridge |

Props are toon-shaded (Shader-to-RGB → constant ramp → emission) with an inverted-hull ink line (Solidify, flipped normals,
backface-culled ink material), so they match the MToon look. Add new props the same way: build the mesh at the
right bone, then call `skin_to(ob, rig, bone)` + `outline(ob)`.

## 4. Gate checks for the cast (before any film build)

1. `scripts/cast_sheet.py` inside the real set (`--spot X,Y --turn 180` if the camera must stand on the +Y side), or `--studio`
   with no set. Then run `scripts/compose_sheet.py OUTDIR` to get one image: the lineup plus five expressions per character (neutral, aa, oo,
   sad, scared). Show the user and wait for a yes (house rule: cast approval gate).
2. **Lip-sync test** before the farm: Aakhri made `anime/out/anime_lipsync_test.mp4`, 12 s at 720p, one speaking close-up
   per character with its stem. Watch that the mouth opens on loud syllables and stays shut in pauses.
3. **Contact gate** on the built film (`examples/aakhri/blender/contact_check.py`): feet on the floor, seats under the
   buttocks, nobody inside a prop. Anime legs are shorter, so seated actors sink or dangle unless the seats are lowered (see below).

## 5. Problems seen and their fixes

| Symptom | Cause | Fix |
|---|---|---|
| Seated anime actor sinks 5 cm into the bench, or the feet float | benches were sized for MPFB legs (0.46 m) | anime benches 0.42 m (`props_bk.SEAT`) + automatic seat lift in `Actor.key` (buttocks 2 cm into the seat, feet down) |
| POV insert of a watch or phone is blocked by bangs, the face, the scarf or a wide sleeve | the camera sits at the viewer's eyes | hide the POV actor's non-Body meshes for the insert, lift the prop past the sleeve, camera 0.17 m from the prop |
| `keyframe_insert("hide_render")` silently did nothing on objects made in Python | Blender 5 layered actions | write the keys with `fcurve.keyframe_points.insert(f, v, options={"REPLACE"})`, CONSTANT interpolation, `fc.update()` |
| Skin patch showing through the top of the cap | the crown sat below the skull top | crown top = max(eye_z + 0.128, skull top + 0.016), skull top from the Face/Body vertices |
| Cap read as a top hat, or had a hole on top | tall crown; the top ring had zero radius | low peaked cap (`rows` in anime_cast.py) + a centre-vertex fan |
| Moustache read as a cigarette | a small grey bar under an anime nose | dropped; anime men here are clean-shaven |
| Sneakers poke through trouser hems | VRoid shoe tops above the hem | MASK the shoe's upper 58 % (`film.py load_cast`, Arjun) |
| Two characters look like twins | same VRM | different hair colour and props, different costume hue, never in the same close two-shot |
