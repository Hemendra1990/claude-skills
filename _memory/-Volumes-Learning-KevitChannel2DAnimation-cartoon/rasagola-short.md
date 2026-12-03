---
name: rasagola-short
description: "2026-12-02 rasagola short (Odisha vs Bengal dessert GI fight): new PILL-BODY ornate 2D cast approved ('cast looks very good'), old pipeline, ElevenLabs Victor 3.5 w/s, builders A/B + sound running"
metadata:
  node_type: memory
  type: project
  originSessionId: a4725859-d133-41f4-9bba-355a123afb6a
  modified: 2026-12-03T05:14:20.596Z
---

User 2026-12-02: `/cartoon-3d-short` with own script (`~/rasagola-short/SCRIPT_user.md`), "ask in Odia Rasagulla Kahar? along with English" at the end, "make it cinematic, views not passing 3K for 5-6 days, no one can ignore it".
Answers: Old pipeline, cast "similar style to 3 devotees" (two reference frames: pill bodies, ornate patterned costumes, stick legs, inked flat 3D pavilion, crowd on lawn), ElevenLabs, Ricks pace.

**Cast gate: APPROVED 2026-12-02 ("cast looks very good")** on sheets in `Videos/Shorts/2026-12-02/rasagola-war/frames/cast/`. This overrides the old "no bean heads / stick limbs" rule when the user picks this style ([[new-cast-style-search]], [[character-approval-gate]]).
Kit (own designs, all Canvas2D code): `elephants-bees/src/videos/rasagola/pill.ts` (pillPerson, 12 characters, 10 expressions, props, 3 Puri deities kept close to real form), `cards.ts` (actors + crowd atlas), `RasaSheet.tsx` (pose table P), `common.ts`, `Short.tsx` (master: post, captions, hook title, end card), `segA.ts` / `segB.ts` (builders).

State when written: fact-check done (`research/FACTCHECK.md`: "500-year-old poem" not 15th-century; tag line reworded), voice locked `voice/voice.wav` 51.29 s (Victor Nqq3Kr2AiGtk9G8OYzDp, eleven_v4, tempo 1.22, Odia line generated with language_code "or", ASR heard "rosagola kaharo"), shots.md (48 scenes), BRIEF.md; picture builder A (plaza/temple/Rath Yatra/door/kitchen), builder B (India floor map/Kolkata 1868/poem grove), sound builder launched ~16:20.
Temple = existing `public/bahanaga/puri_mandir.glb` (flat-colour, reads well inked). End card photo: Commons "Rasgullas from Odisha and Bengal.jpg" CC BY-SA 3.0.

**How to apply:** for future shorts in this style start from the rasagola folder (pill.ts + cards.ts + common.ts + Short.tsx). Blender host question was not asked (no Blender work needed for this style). Related: [[shorts-show-every-line]], [[retention-levers]], [[people-vs-foreigners-batch]].

**Draft 1 review (user, 2026-12-02 ~17:10, phone):** "the god idols are not good looking. ratha yatra shown is not goodlooking. I have added Jagannath temple as well. for Bengalis they chew paan and wear dhoti. please make more aerial or drone shots to make the world look better and colorful. audio and everything is correct." Four reference photos saved in `~/rasagola-short/ref/`.
- Audio (ElevenLabs Victor voice 3.5 w/s + real-SFX mix, -14 LUFS) APPROVED as is.
- End card: user asked to add the Bangla line too -> Odia (teal) + Bangla "রসগোল্লা কার?" (marigold) + English.
- Deities must be richly dressed like the real Rath Yatra look (crown, flower arch, layered garlands, gold hand discs): plain cute blocks were rejected. `deity()` v2 in pill.ts.
- Chariots: tall bulbous striped cloth domes with kalasha, deity big in the front opening, sea of people, buildings both sides (ref1/ref2). Flat umbrella canopies were rejected.
- Temple: the channel's own Meshy Jagannath model (`~/Downloads/Meshy_AI_Sacred_Temple_of_Jaga_1116121410_texture.glb`, decimated to `public/rasagola/jagannath_temple.glb`, loader `common.loadJagannathTemple`, NOINK) reads right in the flat inked world; the stylised stepped-gold GLB (`bahanaga/puri_mandir.glb`) did not satisfy.
- Culture detail matters: Bengalis in dhoti-panjabi + kantha shawl, chewing paan; women in red-bordered sari. `chew` pose + "paan" prop added.
- Wants many aerial/drone shots and a denser, more colourful world.
- Draft 1 measured motion FAIL 60 % / 3.24 (hook seconds 1.0); builders' motion round brought A to 4 % / 5.17. Tools: `~/rasagola-short/{draft.sh,final.sh,motion.sh}`.
- Usage limit hit mid-build once; builders resumed with SendMessage after account switch.

**Draft 2 APPROVED 2026-12-02 ~18:45 ("render 2k looks good everything")** after the rework: deity v2, real Meshy temple, rebuilt bulbous chariots, Bengali dhoti + paan, 14 drone shots, sound-locked impacts. Draft 2 motion PASS 6 % / 5.28 (draft 1 was 60 % / 3.24). Builders A/B relaunched on Opus xhigh via HANDOFF_A/B.md mid-job. 2K render started 18:46 with `~/rasagola-short/final.sh`.

**State on 2026-12-03:** 2K + phone + share copies rendered in `Videos/Shorts/2026-12-02/rasagola-war/final/`; motion PASS 6 % / 5.39, -14.1 LUFS, scorer 16/24 (below [[shorts-score-floor-22]]). Independent visual gate was stopped by the user before reporting; share copy was not sent. User published it anyway: youtube jL-Shh60zJQ on Whyalaya, uploaded 2026-12-02, 13.2K views / 372 likes when read 2026-12-03, so the 16/24 question is closed.

**User 2026-12-03:** "create another shorts like this as it is trending... search this type of content, colorful environment and characters". Offered: Hapus mango Maharashtra vs Gujarat (recommended; verdict still reserved), Kotia villages Odisha vs Andhra, Gir lions Gujarat vs MP. User picked the mango fight, see [[hapus-short]]. Mysore Pak "fight" rejected (it was a joke tweet).
