---
name: retention-story-short
description: Make high-retention vertical story shorts engineered from a measured study of 20 viral cartoon shorts (the Ricks Clips channel). Adds the script formula, captions, continuous-camera staging, narrator setup, sound targets, a script linter, voice check, video scorer with art checks, and the lit three.js world kit (real light, outlines, crowded backgrounds), on top of the cartoon-3d-short render pipeline. Use this whenever the user wants a short "like Ricks Clips", "like that channel", a viral or high-retention animated short, a story short with a twist ending, better hooks, more watch time or retention, asks why their shorts are not holding viewers, or wants better art or a richer look for a three.js short, wants to remake or copy a specific viral short, asks to score, audit or improve a finished short, even if they do not name this skill. Also use before writing any new cartoon-3d-short script.
---

# Retention story short

> **Render output location (user rule 2026-12-01, date-wise):** every rendered file of a video made with this skill goes to `/Volumes/Learning/KevitChannel2DAnimation/Videos/<Shorts|Long>/<YYYY-MM-DD>/<slug>/` (`Shorts`; the date is the day the video is started, e.g. `Videos/Shorts/2026-12-01/moscow-church-pool/`). Inside it: `final/` (2K/1080p masters + phone/share copies), `thumb/` (thumbnails), `docs/` (YOUTUBE.md, SCRIPT.md, REPORT.md, CREDITS.md, cue sheet, scene graph), `drafts/` (540p drafts, previews, test encodes), `frames/` (PNG/frame sequences, stills, gate packs). This overrides any `out/`, `~/<slug>-short/out`, `renders/`, `stills/` or `frames/` path written elsewhere in this skill or its scripts (pass the Videos path as the output argument; Colab pulls land there too). The project folder keeps only sources (scripts, voice takes, audio stems, code, .blend, GLBs) and never renders. Never put renders on the system disk or the home folder. After delivery: copy the docs into `docs/`, then ask before deleting `drafts/`, `frames/` and any render left in the project folder; keep `final/`, `thumb/` and `docs/`.

This skill decides what to make and checks that it worked. `cartoon-3d-short` still does the building: fact-checking, voice generation, world, characters, render, QA.
Read that skill too and follow its pipeline, except where this file overrides it.

The reference is private study material. Take structure, numbers and technique. Never reuse its stories, scripts, characters, shots or voice, and never name it in a video or description.
When the user asks for an exact copy of a reference video, explain that it would be a re-upload of someone else's work, then offer an original short on the same true mechanism told through a different true story. Search YouTube for the topic first: a viral short draws same-title clones within a day, so pick an angle none of them uses (the loop short did this, 2026-11-08).

## Version 2 (2026-11-11): what changed
The user reviewed the langur short against a new reference short and asked for a clearer, richer look and a fixed ending. These rules now lead:
- **Crisp look:** start from `templates/crisp_world/` and read `references/crisp_look.md`. Detailed tiling textures with bump maps, standing grass,
  leafy trees, a neutral tone map with a final sharpen, no grain, thin world lines, high-resolution actors.
- **Real assets:** CC0 photographic materials, a sky HDRI for light and GLTF props from Poly Haven, loaded in three.js (`scripts/polyhaven_get.py`,
  `templates/crisp_world/assets.ts`); hold the render from the outer component until they load.
- **Modelled assets:** trees, plants, vehicles and furniture come from BlenderKit through the open Blender (`templates/blender_kit/`:
  search, fetch, export to GLB) and load through `templates/crisp_world/bk.ts`. Sphere and cylinder trees are called placeholder geometry.
  Read the last section of `references/crisp_look.md` (modelled assets round) before building the world.
- **Judging the look:** blind A/B panels only (`scripts/blind_panel.py`, `scripts/blind_panel_prompt.txt`), eight reviewers, reported as returned.
- **Ornamented, colourful cast:** every costume carries a pattern or ornament (quilt, stripes, checks, dots, sash, epaulettes, necklace, garland),
  and no two leads share a colour. A uniformed crowd varies its colours. Colour animals from a real photo.
- **Objects clearly visible:** a named object is at least a quarter of the frame width on its word; a lead's head is at least a fifth of it.
- **Length 51-58 s** including the end card (about 200-210 words).
- **Real-reference ending:** the last 2.6 s show "TRUE STORY", a freely licensed real photo with credit, and one or two real headlines as typed text.
Earlier text below still applies where it does not contradict these five.

## Retention levers checklist (user rule 2026-11-26, read before every script)
Average % viewed fell from ~70 % to 45-50 %. Every script now passes `references/retention_levers.md` before voice:
open loop by line 2, stakes by ~10 s, no background lines 3-20 s, a turn every 8-10 s, payoff in the last third, kicker,
a comment trigger (fair two-sided question + pinned comment), 40-50 s target, pattern interrupt every 2-4 s in the edit.

## How the audience is held

Twenty videos, 175M views in three weeks from a 142K-subscriber channel. Production metrics barely vary between its hits and misses, so production is the entry ticket, and the story decides the outcome.

1. **Instant incongruity.** The first sentence and first frame create a question before viewers can decide to leave.
2. **A debt.** Someone is mocked or something does not add up, and the viewer wants it settled.
3. **A withheld mechanism.** The strange fact comes early, the reason near 75 %.
4. **A payoff that flips the setup.** The ending is the last word, so nothing competes with it.
5. **A picture that never rests.** The camera travels instead of cutting, so there is no natural moment to swipe.
6. **Something to say.** Viewers joke, correct or argue in the comments.

Evidence and limits: `references/STUDY.md`. Read it when a decision depends on how strong a finding is.

## Workflow

Run the tools with the analysis environment. First use only: `scripts/setup.sh`.
`PY=~/.cache/retention-short-venv/bin/python`

**Pipeline: ask first, every video (user rule 2026-11-24).** "Katoon Original (Recommended) or Old pipeline?" in the same first
question call; Original = follow `~/.claude/skills/_katoon_original/ORIGINAL.md` on top of this skill (it replaces the
reference-measured ink, captions and scorer bands with ours and adds the mute test). Details in cartoon-3d-short Step 0.

**Voice engine: ask first (user rule 2026-11-20).** In the same first reply to a new video, ask which voice engine to use: **ElevenLabs** (user's Starter plan, ~36k credits a month: check `python3 ~/.claude/skills/cartoon-3d-film/scripts/eleven_tts.py credits` first; library storytellers incl. Hindi; model `eleven_v4` with audio tags `[whispers]` `[laughs]` `[angry]`; key in the cartoon project's `.env`, never in code or chat; pick voices by ear with `cartoon-3d-film/scripts/eleven_audition.py`; record with `film_voice.py` using cast entries `{"engine": "elevenlabs", "voice_id": ...}`; a full 8-minute Hindi script is roughly 8-10k credits a pass) or **VoiceStudio** (local and free, locked clone profiles; every call must send `engine=omnivoice`). Tone guide for both: `stickman-long/references/voice_tones.md`.

**Blender host: ask first (user rule 2026-11-13).** In the first reply to a new short request, before any Blender work, ask one question: run Blender on Google Colab (L4 GPU, skill `colab-blender`) or on this Mac. Combine it with any other opening question and skip it when the request already says. On Colab, follow `colab-blender` (`cb.py up`, push, run, pull, `down`).

1. **Topic** (`cartoon-3d-short` step 0 trend research, then step 1 facts). Format (user rule 2026-11-13): "Why [surprising true story]", an India topic whenever one fits. Search YouTube for the candidate itself before choosing: famous twists are heavily cloned and some are legends (the Everest "added two feet" story: the published 29,002 ft was a mean of values spread over 36 ft, so "exactly 29,000" is folklore). Choose a story with a person doing something for a hidden reason. If the topic only offers an explanation, invent an everyman who gets hurt or wins because of it, and keep the mechanism true. See `references/script_craft.md`. To see which stories over-performed in the niche, rank channels' Shorts tabs by multiple of each channel's own median, not raw views: `uvx yt-dlp --js-runtimes node --flat-playlist -J --playlist-end 60 URL/shorts > ch.json`, then `python3 scripts/outlier_swipe.py ch1.json ch2.json --min 2`.
2. **Write the hook first.** Draft five. Pick the one that makes a stranger ask "wait, why?" and that fills the first frame with one literal image. If none does, change the topic; a weak hook cannot be fixed downstream.
3. **Write the script** using the beat plan below, reading `references/script_craft.md` first.
4. **Lint:** `$PY scripts/lint_script.py voice.txt`. Fix every HARD failure. Then judge the two things the linter cannot: is the hook surprising, and does the last line pay off the setup?
5. **Cast: stop and show the user. This is the one approval gate, and it is not optional.** Read `references/character_design.md`. Design a cast for this story, render the three sheets it describes, review them at full size, open them for the user, and wait for a clear yes. In the same message ask the voice pace (1999 style = default, or faster; see Narrator) unless the user already said. Change what they ask and show again. Do not stage shots, build the final world or render the video until they approve. Everything else in this skill runs without approval, this does not.
6. **Read `references/crisp_look.md` (the current look), `references/lit_world.md` and `references/literal_visuals.md`, then plan the picture** before staging: give every spoken line its own literal, moving picture (see Show every line), one hero object, one continuous camera path, the light plan, the mechanism view, and the crowd for every shot (see Crowded backgrounds). Read `references/visual_sound.md`. Write `shots.md`: a table with time, beat, voice line, picture, how the camera reaches the next beat, light, and sound, plus a list of every join that is not continuous and why.
7. **Voice:** see Narrator below. Run `scripts/voice_check.py voice_vs/` as well as the word check, and fix every DRIFT line.
8. **Build** from `templates/crisp_world/` (one connected three.js world with the crisp surface kit, live rigged actors, ornamented cast, word-keyed `dstory.ts`, end card; `templates/lit_world/` is the older base), using `cartoon-3d-short` steps 4-10 for voice, sound and render, the overrides below and the Continuous camera section. Once the cast is approved, render 2K directly with no further approval step.
9. **Score:** `$PY scripts/score_short.py final.mp4` (about 2 min), then the static-feel gate `$PY scripts/motion_check.py final.mp4` (subject motion, user rule 2026-11-12; earn it with moving subjects, never clutter over the hero object). Score the 2K, not a draft: the ART metrics read lower at 2K. Scorer quirks seen 2026-11-13: a short white dip counts as several hard cuts, fast moves across a set count as cuts, and more subject motion lowers "% frames in real camera move" (fix with gentle follow pans). Each MISS names a measured gap. Fix misses caused by craft and re-render. Target 20/24 or more (the reference median); voice pitch is an expected miss for now, and with the real-reference end card "tail after last word" and "% of time voiced" are expected misses too. The score covers pacing, motion, colour statistics and sound. The four ART checks measure surface richness but not taste, so still build a side-by-side with a sheet from `references/sheets/` and judge the picture by eye. Check that the final wide shot reads on a phone, and report the art gap honestly.
10. **Visual gate, then deliver (user rule 2026-11-16, mandatory).** Read `references/visual_gate.md` and run all of it on the 2K before anything goes to the user: the in-engine floor, intersection and card-plane checks (`templates/checks/`), `scripts/beat_frames.py` for the frame pack, and an independent reviewer agent answering checklist A-M for every frame (coordinator verifies each defect). Five shorts in a row passed 22/24 and still came back for broken models, sunk feet, a snake inside a table, sticker explainers and dark scenes. **Check every shot at full size.** Thumbnails hide faults, and the score cannot see them: a broken final shot and a necklace across a face both passed 20/24. Extract one frame from each beat at 1080 wide and look at each one, especially the first shot and the last; for the first 2 s, check frames 0, 0.5, 1.0, 1.5 and 2.0 s against First 2 seconds. In each frame, check that the beat's subject is actually in frame and matches its line, no caption covers a face, no half-face sits at the bottom edge, no sign is clipped, and the background is crowded. The last frame must read instantly as a picture. Do not call anything the best yet from contact sheets. For any rendered 3D short (Blender or three.js frames), also run `zackd-3d-shorts/scripts/tools/blink_scan.py FRAMES` (about 8 s): the Lingaraj user saw a ground flicker ("screen blinks") that passed 22/24 and the motion gate. Deliver with the score and YOUTUBE.md (title rules are in `script_craft.md`). Files over 30 MB do not reach the user's phone through SendUserFile, so also send a 720p share copy (`scale=720:1280`, about 2.8 Mbit/s, about 23 MB for 63 s).

## First 2 seconds (user rule 2026-11-13)
The user's YouTube Studio numbers: Howrah lost 20 % of viewers at the start (swiped away), Sydney lost 41 %. Side by side in
`~/shorts-openings-study/` (strips at 0.2 s steps, a half-speed three-way clip, and the first 3 s of all 20 reference shorts):
- **Howrah:** frame 0 = two grinning engineers facing the lens, heads large, the yellow coats (hero object) beside them. One composition
  held for 3 s with a slow drift; new things walk into it (the pigeon at 1.0 s). Word one, "Engineers", is what frame 0 shows.
- **Sydney:** frame 0 = a bird lying side-on on a bin lid, Gary's forehead peeking out, a dark bin filling the bottom 40 %. Then four
  places in 3 s: lid flip, street sign, an aerial view with tiny figures at 1.6-2.2 s, Gary again. "A whole city is losing a war" is abstract.
- **Reference:** a character's face is in frame 0 in 19 of 20; 18 of 20 keep the first shot through 0.5 s, and an early change goes
  closer to the same subject, not to a new place.
Rules:
1. Frame 0 is a lead's face, front or three-quarter to the lens (head at least a fifth of the frame width), in the middle of the act,
   with the hero object in the same frame. Not an object alone, not a side profile, not someone peeking from behind something.
2. Hold one composition until about 2 s: drift or push of 5 % at most, the action happens inside the frame, and new things enter it.
   Travel, aerials and the follow camera start after 2 s. A change before 2 s goes closer to the same subject.
3. Nothing crosses the lens in the first 2 s (heads, hair, poles, leaves).
4. Word one names what frame 0 shows, and the strange idea is said by about 2 s in concrete words.
5. The hero sound fires at frame 0 with word one (hook hits, about -3 LU).
Check: look at frames 0, 0.5, 1.0, 1.5 and 2.0 s at full size next to `~/shorts-openings-study/howrah_0-3s.jpg` before the 2K render.
`score_short.py` also prints "picture change per frame 0-2 s" (information only, not in the /24; at most 33; Howrah 28.5, Sydney 39.9).
It catches a frantic tour, but not a missing face: the cooker draft measured 27.5 while opening on a pot with no face.
Limit: Sydney was also an Australian topic for a channel whose hit was Indian, and two shorts cannot separate topic from opening.
That is one reason for the format rule in Workflow step 1.

## After publishing: read the retention curve
When the user exports a short's audience-retention CSV from YouTube Studio, run
`python3 scripts/retention_curve.py retention.csv --video final_2K.mp4 --words stories/<slug>/voice_vs/words.json`
(several CSVs in one run print a comparison table). It reports points lost in the first 3 s, the steepest drops with the narrator's
words at each one, and the bleed per second after the opening. Check the "position axis" line it prints: a short's seconds axis also
ends under 100. It does not see "viewed vs swiped away"; ask for that number from Studio too. Turn a repeated drop into a rule here.
Third-party scoring not to use for our shorts (measured 2026-11-17): `yt-script`'s hookscore ranked our 29 published spoken hooks
at Spearman -0.21 against views and can never rate a third-person hook strong; `yt-package`'s title linter scored about 0.

## Crowded backgrounds (user rule 2026-11-08)
The background of every shot is crowded: people going about their business, plus dense set dressing, the way the reference fills its frames. The foreground action stays readable because the crowd sits in depth, smaller and partly soft. The checkable bar:
- **Wide and medium shots:** at least six extras visible behind the action (onlookers, queues, riders, passers-by, period-correct for the scene), several mid-gesture or walking.
- **Close-ups:** at least two figures or a busy, recognisable place behind the subject.
- **Travel moves:** the camera passes people, not empty ground. A move that would cross an empty stretch gets strollers placed along it.
- **Set dressing:** stalls, signs, lamps, bunting, props in the near, middle and far distance; repeat props across depth so the place feels inhabited.
- **Extras on the cast sheet:** design them with the cast (recoloured variants are fine), so they pass the approval gate too.
Count extras in the step 10 frame check and add more where a frame falls short.

## Show every line (user rule 2026-11-09)
Every narrated line gets its own literal picture that moves: a number of people becomes a drone pass over that crowd, time passing
becomes a time-lapse of sun and moon, a size or the hero object becomes a low-angle reveal, a distance between places becomes a travel
sequence, a substance becomes a close-up of it pouring or spilling. Build the hero object so it looks like its name (a "thorn hedge"
needs woody arches and spikes, not green blobs). Spend the most on the first 12 s. A few extra hidden cuts for travel are worth it.
Recipes and code pointers: `references/literal_visuals.md`. The user's verdict after this rule was applied: "Looks good now."

## Beat plan (a 60 s example)

The percentages are where reference beats usually fall, not slots to fill. If the story's worst moment lands at 40 %, put the dim there. Keep the order: strange fact, escalation, withheld cause, reveal, payoff.

| Time | Beat | Picture |
|---|---|---|
| 0 % | Hook, about 13 words, word one at frame 0 | The act already happening, hero object in frame, 2-3 sound events in 3 s |
| 5-15 % | Rules of the world, one line | Camera travels out to show the place |
| 15-55 % | Escalation in three steps, someone mocks, a number climbs | Bright. New gag every few seconds, one spoken mock line |
| 17-60 % | Spoken question: "Wait, what?" | Reaction close-up, then more delay |
| 50-70 % | Worst moment: stakes peak | Dim the picture (14 of 20 do); optionally go cool |
| 65-90 % | The turn ("You see,"), mechanism, analogy | Cross-section or x-ray view; warm light may return (8 of 20) |
| Last 10 % | Ironic payoff | Cut about 0.3 s after the last word |

## Overrides to cartoon-3d-short

These replace base guidance because measurement contradicts it. None conflicts with a user rule.

- **Hard cuts:** the base says "hard cuts on big jumps", which led to about 34 per video. Target under 6. Join shots into continuous camera paths.
- **Ending:** the narration still ends on the payoff word. Then hold the last shot for the 2.6 s real-reference end card (user rule 2026-11-11, `references/crisp_look.md`); the older rule was to cut 0.3 s after the last word.
- **Camera:** creeping push-ins are not movement. Target about 40 % of frames in real moves.
- **Brightness and detail:** target mean brightness about 0.64, not 0.76, and denser line detail. Build real darks.
- **World look:** the crisp look in `references/crisp_look.md` (version 2), built on the lit three.js world in `references/lit_world.md`.
- **Hook:** no dates in the first sentence. Put years later as colour.
- **Length:** 51-58 s in total, end card included (user rule 2026-11-11); the older default was 50-66 s.
- **Captions:** on (user decision 2026-11-05). See Captions below.
- **Music level:** a real tune (melody and bass), about 12 LU under the voice between words (user feedback 2026-11-05, "Add bgm": the earlier reference-level bed at 19 LU under was inaudible on a phone). Per-word ducking keeps every word clear.
- **Default mix levels (user rule 2026-11-20, "make this sound volume as the default"): the Thanjavur short's mix.** Integrated -14.0 LUFS, true peak -1.2 dBTP, LRA ~2.2 LU; voice over music 12.2 LU integrated (music -10.7 LU re voice between words, -12.5 under words), voice over SFX ~15 LU; every word >= ~6 dB clear in the speech band (> 200 Hz), hook words >= 7.6; 3-4 broadband hook hits in the first 3 s (bell + boom at 0.00 s, drum/bell hits in the voice gaps ~0.9 and ~1.8 s); voice +2.5 dB high shelf at 2.4 kHz; end-card quote-card whoosh+slaps exempt from the duck (+6 to +11 LU over music); no silence below -45 dB. Engine and full numbers: `~/thanjavur-short/audio/thanjavur_audio.py` and `cues.md` (adapted from the Puri engine). Start every new short's mix from that script.

## Where the reference and standing user rules conflict

User rules win until the user changes them. Keep following them and report the gap; never quietly switch.

| Topic | Standing rule | Reference | Default here |
|---|---|---|---|
| Characters | No bean heads, stick limbs or primitive shapes. Bold, saturated, story-built cast shown for approval (user decision 2026-11-05) | Egg heads on stick limbs | Our own vector cast from `references/character_design.md`. Take the reference's principles, never its designs |
| Facts | Jokes are researched real facts | Often invented everyman stories | Mechanism must be true. An invented story is labelled as a dramatisation. For a real event, full fact rules apply |
| Narrator | VoiceStudio, our own voice | About 196 Hz | Locked profile below, about 135-150 Hz. Report the pitch miss as expected |

## Real people, real harm

An invented everyman suits a story with no real victims. Real events are stricter, because the humour can hurt someone and the invention can mislead.
- Do not invent actions, quotes or characters for real people or real events. A clearly unreal device (a talking object, a narrator aside) is fine when no viewer could take it as history.
- If real people died or were badly hurt, aim the comedy at the object, the idea or the arrogance, never at the victims or the moment of harm. Show the disaster off-screen or as a diagram. If the story only works by joking near the deaths, pick another story or play it straight.
- Popular "true" mechanisms are often simplified. Check them under the `cartoon-3d-short` fact rules before the script is locked: both trial runs doubted a well-known aviation story supplied to them.

## Narrator

Use VoiceStudio profile **"Shorts Narrator Bright Locked (EN)"**, id `ca2b8a4d`. It is our own synthetic voice, made from one of our own generated clips. Never clone the reference narrator. The older "Shorts Narrator (EN)" (`3fd58826`) stays for older films.

**Voice pace: ask the user every short (user rule 2026-11-13, confirmed 2026-11-20 "ask me everytime"); 1999 style is now the DEFAULT option (2026-11-20, "1999 sound speed").** Unless the request already names it, ask one question with the two choices below, 1999 style first and marked default/recommended, in the same message as the cast gate (step 5), so it costs no extra round trip.
- **1999 style (default)** (the Odisha super cyclone and Thanjavur shorts): `--speed 0.76 --gap 0.04`, about 3.1-3.5 words/s. Gap 0.08 at this speed left 0.17 s pauses at line ends, which the scorer counts as gaps. At ~3.3 words/s, 160 words make about 47 s and 190 words about 62 s, so write about 150-190 words to stay inside the scorer's 65 s band (the cyclone short ran 80.7 s and missed it).
- **Faster (the other choice):** `--speed 0.875 --gap 0.035`, about 3.7-4.1 words/s (Howrah, cooker and the 2026-11-13 overnight shorts).
Write the answer at the top of SCRIPT.md and use it in the command below.

Copy `scripts/make_voice.py` and `scripts/voice_check.py` into the short's `voice_vs/` first, then run `$PY make_voice.py voice.txt --profile ca2b8a4d --seed 512 --gap 0.04 --speed 0.76` there (1999 style, the default answer; the faster pace is `--speed 0.875 --gap 0.035`) (a copy of the base script with tighter gaps). It writes every output beside itself, so running it from the skill folder fills the skill repo with wav files. At the default 0.76 expect ~3.1-3.5 words/s; at 0.875, 3.7-4.1 (above 4.2 w/s the locked voice starts dropping words).

Tested failures, so you do not repeat them:
- A surprised question line can pitch up a whole speaker (seen: "Wait, a circle?" at 208 Hz against a 131 Hz median). Rewrite it as short statements ("Wait. A circle.") and try four seeds; keep the take within 1 semitone of the median. Spelled-out numbers ("nineteen oh one") score below the ASR threshold because Whisper writes digits: read the transcript before chasing those lines.
- A **design** voice re-rolls the speaker on every generation (seen: 83-228 Hz within one script). Word-perfect ASR hides this, which is why `voice_check.py` exists.
- A very short line can come back as noise, so keep lines at 10 words or more by merging sentences. Whisper "hears" noise as "Thanks for watching!": treat that phrase as a failure.
- Speed 0.82 gave 4.0 w/s on a 224-word script; re-run with `--skip-gen --gap 0.026` to tighten gaps without regenerating. Trim leading silence so word one is on frame 0, and shift `words.json` to match.
- A weak first word gets swallowed ("The photo" lost "The"). Start each line on a strong word.
- Gap squeezing can garble a word the raw take had right (seen: "stopped bothering" became "stop authoring" only in `line_07_sq.wav`). Run the padded word check on the squeezed lines, and re-roll that line's seed when it fails.
- One line off pitch (seen: 2.7 st above the median): generate 3-4 seeds of that line alone with `curl ... /generate`, run `voice_check.py` on each, swap in the closest, then `make_voice.py --skip-gen` to reassemble and re-time.
- ffmpeg here has no rubberband, so do not pitch-shift. A 2-3 kHz lift of about 2.5 dB brought brightness into the reference band.

## Captions

One or two words, hard swap on each word, heavy rounded white sans with a thick black stroke, centred at about 70 % of height. Implementation: the `Captions` component in `src/videos/rats/Bridge.tsx` of the Remotion project; `gen_timeline` writes `captions.json` from the words.

## Continuous camera

This is the largest gap, and the method matters more than any parameter. Results on the same scorer: scattered sets with hard cuts 4-7/20; the same sets with whips and glides 16/20.

**New shorts: build one connected world (`templates/lit_world/` places several sets along one map and travels between them), and shoot it on a wide lens from inside the places.** The first version stayed outside on a long lens to avoid floors; that flattened everything. See `references/art_direction.md`. Put every place in a single vertical doll-house (`src/videos/rats/`, `templates/world_dollhouse.ts`, `templates/story_continuous.ts`), open toward the camera, and move one camera between floors with a key list. Portrait frames suit a tall stack, and vertical moves are the reference's most common. `camAt` steps the camera out past the open front when it changes rooms, so the path never crosses a floor.

**Existing separate sets:** `src/videos/lemon2/` shows the fallback. An edit list maps new frames onto old scene frames, a join inside one set carries the camera across, and a join between sets gets a whip plus an 8-frame dissolve.

**Timing:** drive everything from words. `templates/gen_timeline_beats.py` turns spoken phrases into `beats.json` and `captions.json`, so a new voice take re-syncs picture, sound and captions. Re-run it after every take.

Sound follows the same beats: `templates/audio_example.py` shows a flat quiet bed, a whoosh on each big camera move, and cues keyed to phrases.

## Grade every world against the band

A grade tuned for one world breaks on another: `lemon2`'s grade on the saturated doll-house gave saturation 0.78. Measure stills with `scripts/art_metrics.py --stills` before the full render. Sets also need dressing: awnings, shelves, pipes and plants raised line density by 58 %. The same pass added character sway and frequent pose swaps, which took picture change from 8.3 to 14.1.

For LRA, ride voice lines by about +-0.8 dB (setup back, punch forward). +-2.5 dB overshoots to LRA 5.

## Keeping the study current

`scripts/study/` holds the extraction tools. To rebuild the bands, re-run them on fresh downloads, then `score_short.py --extract`. The bands in `references/data/bands.json` date from 2026-11-05. Channels drift, so refresh them after a few months, or study a different channel the same way.

Contact sheets of all 20 videos are in `references/sheets/` (first 3 s sampled densely, then the timeline). Use them as look targets; they stay private.
