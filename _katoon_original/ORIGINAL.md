# Katoon Original pipeline

A layer on top of `cartoon-3d-short` (with `retention-story-short`) and `zackd-3d-shorts`. It makes every short look,
sound and read as this channel's own work, so YouTube's reviewers do not see a copy of another channel or a template
repeated at scale. Built 2026-11-24 at the user's request. **Provisional:** no Original short has been made yet; tune the values
on the first one and write what changed here.

## Why
- YouTube's Partner Program rule "inauthentic content" (renamed from "repetitious content", effective 15 July 2025) makes
  mass-produced or repetitive content, content made from a template with little variation, and AI content with no original
  perspective ineligible for money. AI tools are allowed. Source: support.google.com/youtube/answer/1311392.
- Our risks (user conversation 2026-11-24): the three.js look was measured off Ricks Clips frames (navy ink, lit world, narrator
  and mix targets); the zackd look copies Zack D Films habits (glowing arrows, X marks); every short shared one title pattern, one
  AI narrator and one beat sheet; a 4-a-day plan. The GTA short used Rockstar trailer footage (the user is removing it).

## Step 0: the choice, every video (user rule 2026-11-24)
In the FIRST reply to any new short, before research or building, ask with AskUserQuestion and WAIT for the answer.
Never default silently, never carry the answer over from an earlier video.

Question 1, "Pipeline for this video?":
- **Katoon Original (Recommended)**: this file: peacock mascot Mor, own palette, teal ink, Baloo captions, format rotation,
  narrator choice, mute test, scorer on our own bands.
- **Old pipeline**: exactly as before (Ricks-Clips-measured look and bands, Zack D arrows allowed). Faster, higher policy risk.

Ask the house questions in the same AskUserQuestion call (max 4 per call): voice engine (ElevenLabs / VoiceStudio), Blender host
(Colab / Mac), voice pace (1999 style 0.76 default / faster 0.875). If the answer is Original, ask a second call:
- **Format** (show which formats the last 3 shorts used, from memory or the workbook, and recommend one that keeps the mix):
  1. Why story (the house format: hidden reason behind a real thing).
  2. Myth-buster: the popular story is wrong, here is the real one (title still a "Why").
  3. Series episode: a named series with a playlist ("Forts of India", "Railway Secrets"), episode number on the end card.
  4. Then vs now: a 3D recreation matched shot-for-shot to a free-licence real photo of today.
  5. Comment reply: answers a real viewer comment (the user supplies it; upload with YouTube's "Reply with a Short").
  Rule: never three of the same format in a row on the channel.
- **Narrator**:
  1. Your own voice (strongest authenticity): the user records voice.txt line by line on a phone; `make_voice.py`'s ASR path
     times it; clean with the house leveller.
  2. A clone of your voice: one-time 1-2 min clean sample -> VoiceStudio clone profile "Katoon Host (EN)" (engine=omnivoice), or
     an ElevenLabs instant clone. Lock it like the house narrators.
  3. Mor's voice: one locked character voice for the mascot, picked by ear from A/B samples (voice-picks-by-ear rule); Mor
     narrates in first person ("I'm Mor, and this wall made a king cry"). **LOCKED 2026-11-24 (user picked A of 3):
     VoiceStudio profile `a4657558` "Katoon Mor A"** (engine=omnivoice, speed 0.76 on the first short). ElevenLabs has no Mor
     voice yet: ask before making one.
     **First Original short (2026-11-24): the user rejected a Bapi clone and chose the house narrator ca2b8a4d over Mor
     voice A. Offer ca2b8a4d first; send a 10 s picture+voice preview early, since the verdict comes from the picture.**
  4. House narrator (current locked voices): least distinct.

The old pipeline stays fully supported: when the user picks it, ignore everything below.

**Mascot:** Mor is built and APPROVED (2026-11-24): `mascot/mor.glb`. Reuse it; never rebuild or restyle him without the user.
Clips: idle, walk (0.415 m/s), peck, head_tilt, hop, talk, blink, crest_spread, point_wing, fan_open, fan_close, fan_shimmer,
fan_hold. Each clip keys only its own bones, so layer them (idle + talk + blink). A bare import shows the tail folded.

## What Original changes

| Area | Old pipeline | Katoon Original |
|---|---|---|
| Mascot | a different critic animal per short | **Mor the peacock** in every short (mascot/MASCOT.md): in the first 2 s, one reaction near 40 %, fans his train on the payoff |
| Ink (three.js) | navy #20183A / #16224A, off the reference | deep peacock teal **#0E3B43** (`KATOON.ink`). Maroon/plum is banned: the reference ink measures warm plum (Lab hue 5 deg) |
| Colour | grade + reference bands | colour from content: saffron #F28C28, peacock teal #0F8B8D, rani pink #E0218A in every wide shot (costumes, bunting, signs, flowers, rangoli); natural grade |
| Pattern | none | one Indian pattern per short on a real surface (Pattachitra sign border, Madhubani wall, block-print canopy, doorway rangoli) |
| Captions | Arial Rounded, white + black | **Baloo 2 ExtraBold** (OFL, Latin + Devanagari), white + dark-peacock stroke #10313A, the hero noun or number of each line in turmeric #FFC83A |
| End card | yellow TRUE STORY pill | teal pill, white text, Baloo; Mor's fan on the last frame behind it; series shorts add "Ep N" |
| Transitions | whips, dissolves | the same, plus at most two **rangoli wipes** at place or time changes |
| Explaining | glowing arrows + X marks (zackd) | **no arrows, no X marks**: explain in-world (scenes, not stickers) or Mor points with a wing or his crest |
| Title | "Why ..." | still "Why ..." (our data: about 10x views), but the format varies inside it |
| Score | reference bands | `score_short.py --bands katoon` (our 8 most-viewed shorts); the reference score is printed for information only |
| Extra gate | none | **mute test** before delivery (below) |
| YouTube kit | title, description, sources | plus pinned comment, series playlist, AI-disclosure decision, the About text once |

Everything else in the house pipeline is unchanged: fact-check from primary sources, cast gate, crowded colourful worlds,
first-2-seconds rules, follow camera, real SFX, the visual gate, motion gate, blink scan, real-reference ending, 22/24 floor.

## How, per pipeline

### cartoon-3d-short (three.js + Remotion)
1. Copy `remotion/katoon_identity.ts` and `remotion/RangoliWipe.tsx` into `src/videos/<slug>/`; copy `fonts/Baloo2-ExtraBold.ttf`
   to `public/<slug>/fonts/`. Call `useKatoonFont("<slug>")` in the root component.
2. Ink: `new InkPass(scene, cam, { ...KATOON.ink, distNear: 4, distFar: 80, creaseScale: 0.7, farOpacity: 0.35, fadeNear: 90, fadeFar: 260 })`.
3. Captions: `katoonCaption(isKey)`; mark one key word per line in captions.json (`"k": 1`).
4. Mor: copy `mascot/mor.glb` to `public/<slug>/mor.glb` and load it like the Hawa Mahal elephant (SkeletonUtils.clone +
   AnimationMixer.setTime driven by the frame; one action per clip, several actions at once for layering; walk position driven by distance).
5. Wipes: render the last frame before each wipe cut as a still into `public/<slug>/wipe_<cut>.png`, then `<RangoliWipe still=... from={cut} />`.
6. End card pill and title from `KATOON.card`.

### zackd-3d-shorts (Blender)
1. In `finish.json`: `"identity": "katoon"`, `"caption_keys": [the hero nouns / numbers]`, `"wipes": [[cut, 14]]` (max two).
   finish_short.py then uses Baloo, the identity caption colours, the teal pill and the rangoli wipe. Without "identity"
   the output is identical to before (checked 2026-11-24: 200 decoded frames byte-identical).
2. Mor: append `mor_rig` + meshes from `mascot/mor.blend` (or import `mor.glb`); put clips on NLA tracks (one track per layer, as in
   `mascot/build_tools/motion.py`); `inside_check.py` must include him (`--movers "mor_*"`).
3. Do not use `graphics.py` arrows or X marks.
4. Grade "natural"; colour from the set and costumes.

## Gates (in addition to the house gates)
1. **Score:** `$PY score_short.py FINAL_2K.mp4 --bands katoon`, floor 22/24 (the user's floor number). Leave-one-out on our own 8 hits
   gave 22, 22, 22, 22, 22, 20, 16, 16, so a miss on a check where our hits spread widely is reported, not chased past 2 tries.
   Also run the default reference bands and report both.
2. **Mute test:** `$PY scripts/mute_test.py FINAL_2K.mp4` writes numbers and blind sheets to `<video dir>/mute_test/`.
   - Numbers: `look_ratio` (colour distance to the reference / the reference's distance to itself) and the ink colour.
     PASS >= 1.6 and ink not near the reference ink; WARN below 1.6 or near ink; FAIL below 1.25, or below 1.6 with near ink.
   - Then spawn ONE independent reviewer agent (effort high) with only `sheet_1.jpg`, `sheet_2.jpg` and `mute_test_prompt.txt`.
     Never pass key.json or say which sheet is ours. PASS = same-channel score 1-2 and no "imitates <channel>" naming ours.
   - Both must pass before delivery. Report the numbers and the reviewer's words as returned.
   - For zackd shorts there are no Zack D Films frames on disk yet: the test compares with the Ricks frames only. To add them,
     extract frames from a few public Zack D Shorts into `references/zackd_frames/` (private study, never published) and pass `--ref`.

### Mute test calibration (2026-11-24, old-pipeline shorts, reference = 38 Ricks Clips frames)
| Short (pipeline) | look_ratio | ink hue / chroma | ink distance to reference | verdict |
|---|---|---|---|---|
| Howrah (three.js) | 1.58 | 294 / 12.1 | 13.4 | WARN |
| Kolkata (three.js) | 1.92 | 68 / 5.4 | 9.8 | PASS |
| Sanchi (three.js) | 1.54 | 45 / 2.8 | 9.1 | WARN |
| Hawa Mahal (three.js) | 1.52 | 11 / 10.2 | 1.4 | FAIL |
| Gir voter (three.js) | 1.65 | 60 / 8.1 | 9.2 | PASS |
| Sydney cockatoo (three.js) | 1.41 | 18 / 3.2 | 8.0 | WARN |
| Puri (Blender) | 1.75 | 69 / 13.9 | 13.4 | PASS |
| Lingaraj (Blender) | 1.96 | 62 / 17.0 | 14.3 | PASS |
| Dharmapada (Blender) | 1.95 | 52 / 17.8 | 13.0 | PASS |
| Irula (Blender) | 1.78 | 90 / 11.0 | 14.9 | PASS |
Three.js median 1.56 vs Blender 1.87: the numbers separate the groups but individual shorts overlap (Kolkata 1.92), so they are a
coarse colour signal, not a style judge. The blind reviewer is the real test. Reference ink measured: Lab a 11, b 1 (warm plum).

## YouTube kit additions (YOUTUBE.md)
- **Mor credit (required, CC BY 4.0)** in every description: `Mor's body model: "Indian Peacock – Fanned Tail Bird" by s8819296 (Sketchfab), CC BY 4.0, modified.`
- **Pinned comment** from the channel: the main source in one line + a question that invites replies.
- **Sources** line by line (as now) and the format/series name.
- **AI disclosure:** tick YouTube's "altered or synthetic content" box when a short shows realistic-looking people or events that
  did not happen as shown (realistic MPFB/Renderpeople casts, photoreal reconstructions). Cartoon casts generally do not need it.
  Write the decision and why in YOUTUBE.md.
- **About text** (once, on first Original delivery): who makes Katoon and how (research from primary sources, written and
  directed by the creator, animated with 3D tools, narrated by ...). Mor introduced as the channel host.
- **Cadence advice:** 1-2 Original shorts a day beats 4 near-identical ones; never upload a batch that shares sets or beats.

## Files
| Path | What |
|---|---|
| `identity.json` | every identity value (both pipelines read it) |
| `mascot/MASCOT.md` | Mor's design brief, rig, clips, rules, build routes; `mor.glb` once built |
| `fonts/` | Baloo 2 (OFL.txt), static ExtraBold instance used by both pipelines |
| `remotion/katoon_identity.ts`, `remotion/RangoliWipe.tsx` | three.js shorts (type-checked 2026-11-24, not yet used in a short) |
| `scripts/rangoli_wipe.py` | the wipe (self-test: `python3 rangoli_wipe.py preview.jpg`) |
| `scripts/mute_test.py`, `mute_test_prompt.txt` | the mute test |
| `data/katoon_bands.json`, `data/katoon_top8_metrics.json` | scorer bands from Irula, Howrah, Dharmapada, Lingaraj, Kolkata, Puri, Sanchi, Trincomalee |

## Change log
- 2026-11-24 v1: built. Maroon ink rejected after measurement (same hue as the reference ink); teal chosen.
- 2026-11-24: Mor built from a Sketchfab CC BY body + our rig, eyes, beak, thread, fan and clips; approved by the user.
- 2026-11-24 first Original short (Mor tears myth-buster, zackd): score --bands katoon 18/24 after post fixes, motion FAIL 49 %;
  mute test look_ratio 1.78 PASS, blind reviewer 1/5 vs Ricks but called our photoreal Blender look "Zack D Films-style":
  the realistic zackd look needs more Katoon identity per frame (Mor visible, Baloo captions, pattern) and Zack D reference
  frames in the mute test. Voice: the user chose the house narrator ca2b8a4d over Mor voice A and a Bapi clone.
