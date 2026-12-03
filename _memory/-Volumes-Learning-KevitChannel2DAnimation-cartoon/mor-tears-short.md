---
name: mor-tears-short
description: "First Katoon Original short (2026-11-24): myth-buster 'Why Peacock Tears Don't Make Baby Peacocks', Mor narrates (voice A a4657558), zackd Blender, VoiceStudio 0.76; A100 asked but Colab said Service Unavailable"
metadata:
  type: project
---
User 2026-11-24: "/zackd-3d-shorts please create a new video, do research and create with this format, please use A100 in colab
for faster rendering as I am bored with slow rendering". Answers: Katoon Original, VoiceStudio, pace 0.76, format Myth-buster,
narrator Mor's voice. Cast gate: "Yes, build it"; Mor voice pick **A** (VoiceStudio profile a4657558 "Katoon Mor A", design
"male, young adult, high pitch, indian accent" locked as clone) -> use it for every Original short.

Folder ~/mor-tears-short: research/RESEARCH.md + FACTCHECK.md (4 lines fixed), voice_vs (54.4 s, JOIN 0.42, gap 0.24,
words_cap.json = script-aligned captions), cast/ (peahen.py = Mor body copy minus train + rest-pose colour masks in a vertex
attribute; chick.py = kenchoo "Baby Chick Rebuilt" CC BY recoloured; rukh3d chick glb imports broken), blender/shared/birds.py
(add_mor/peahen/chick/eggs, NLA clip(), distance walk(), sit action, tear), timing.py (15 shots, village/forest/lab),
sets/lab.py (done), YOUTUBE.md, finish.json (last_render 1660, total 1740, proof card with Dakin 2016 + Kane 2018 quotes).
Agents (effort high): village set, forest+nest set, sound (no music).

Colab: A100 assign failed twice "Service Unavailable" (2026-11-24 ~17:30); an L4 kevit-blender was busy (98 % GPU) from
another session, left alone.
Related: [[katoon-original-pipeline]], [[zackd-3d-shorts-skill]], [[voice-picks-by-ear]], [[facts-primary-sources]].
User 2026-11-24 ~17:30: "make sure to use A100 machine in colab"; A100 refused 3x (Service Unavailable). User choice for this short:
retry A100 up to render time, else **H100** (not L4s). Lab shot rendered on Mac (86 f, ~2.1 s/frame).
Voice changes 2026-11-24: Mor voice A recorded (54.4 s) -> user: "use Bapi_normal_english" (not in VoiceStudio; used
BAPI-Narrator-Odia f72703a6 in English, 42.8 s, approved from sample) -> after the 10 s preview: "no the voice isn't good, use our
initial AI voice" = house narrator **ca2b8a4d** (user picked it over Mor voice A). Final voice 43.9 s, words realigned to script
(voice_vs/words.json via difflib; words_asr.json = raw ASR). Each change = full re-time + re-render (sets re-time from timing.py).
Colab 2026-11-24 evening: A100/H100/G4 all "Service Unavailable"/TooManyAssignments; L4s intermittent (1 of 3 assigned);
L4 EEVEE 6.5 s/frame on the rain forest vs Mac 4.5 s (CPU-bound scene eval), village 1.5 s on L4.
**DELIVERED 2026-11-24 ~21:30**: ~/mor-tears-short/Why_Peacock_Tears_Dont_Make_Baby_Peacocks_2k.mp4 (= _v3, 46.7 s, 1400 f) + _720p.
Score --bands katoon 18/24 (v1 12/24): MISS picture change 18.8, camera moves 3.9, voiced 89 %, gaps 5, voice-over-bed 18.3,
bed transients 3.4 (last 3 from the user's natural-pause / quieter-SFX rules). Motion FAIL 49 % low s, mean 3.2.
Post fixes (no re-render): render/post_motion.py (eased digital push/drift/roll per shot), whips + dissolves at cuts, grade natural
sat 1.52 contrast 0.30, card 58 f (tail 1.9 s), mix compressed (LRA 1.9) + audio/add_actions.py (10 small real one-shots on
visible actions). Two-moves-per-shot variant (v4) scored 17: scorer's bed-transient count is noisy run to run.
Mute test: look_ratio 1.78 PASS (ink hue 119 vs ref 5); blind reviewer same-channel 1/5 vs Ricks, BUT named ours "a Zack D
Films-style realistic Blender explainer" -> the realistic-Blender look itself reads as the Zack D genre; next Original zackd short:
put Mor + Katoon captions + pattern in more frames, consider a stylised (non-photoreal) render look, and add Zack D reference frames
to the mute test (--ref) as ORIGINAL.md says.
