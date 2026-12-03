---
name: england-history-batch
description: "6 England-history zackd Shorts started 2026-11-26: polar bear 1252, Pepys cheese 1666, Blood heist 1671, Parliament cellars 1605, Big Ben pennies, London Bridge Arizona; old pipeline, VoiceStudio 0.875, Colab G4"
metadata:
  node_type: memory
  type: project
  originSessionId: 9173b3e9-996c-4350-b9a9-64cd51e587b5
  modified: 2026-11-26T07:17:40.055Z
---

User 2026-11-26 (/zackd-3d-shorts): "create shorts related England History. Make rich in visualisation." Picked all 6 offered topics.
Answers: **Old pipeline** (no Mor), **VoiceStudio ca2b8a4d**, **Colab G4 (L4 fallback)**, **pace Faster 0.875**.

Folders: `~/polarbear-short`, `~/pepys-short` (DELETED by user 2026-11-29, unrecoverable; only ~/england-shorts/kits/backup_r2/pepys + research/cast_src diary texts survive), `~/bloodheist-short`, `~/gunpowder-short`, `~/bigben-short`, `~/londonbridge-short`;
batch root `~/england-shorts/` (BRIEF_script.md, research/search3.json trend scrape of 595 England-history Shorts).

Flag given to user: non-India "Why" shorts median ~1.7K views vs ~16K India ([[katoon-channel-stats]]); user chose England anyway.
Premise checks done before pitch: Blood's "£500/yr Irish lands" unconfirmed; polar bear daily allowance disputed (4d vs 6d);
London Bridge "thought it was Tower Bridge" is a myth (the twist); Big Ben 0.4 s/day per penny (Parliament).

Status 2026-11-26 pm: all 6 scripts written (lint pass); titles changed to dodge clones: "Why London's Sheriffs Paid for the King's
Polar Bear", "Why the Man Who Stole the Crown Ended Up on the King's Payroll", "Why Samuel Pepys Buried His Cheese While London Burned",
"Why Guards Still Search Parliament's Cellars With Lanterns", "Why Big Ben Ignores the Wind but Obeys One Penny", "Why London Bridge
Was Rebuilt Over Dry Desert Sand". 3 independent fact-checks + 3 cast agents (medieval / stuart / modern; kits in
~/england-shorts/kits/) running. Blender calls go through ~/england-shorts/bl2.sh (2-slot lock, waits for memory_pressure free >= 25 %;
vm.swapusage 'used' stays high long after load, so it is a bad live gauge). Polar bear = Sketchfab kenchoo deeb7f4a CC BY
(~/polarbear-short/assets/BEAR.md). Meshy balance 1 credit: free models only.
Related: [[zackd-3d-shorts-skill]], [[facts-primary-sources]], [[colab-g4-first]], [[character-approval-gate]].
Voices DONE 2026-11-26 (~/england-shorts/VOICES.md): 51-65 s + tags. Fact-checks applied (FACTCHECK.md per short; no WRONG facts left).
VoiceStudio gotcha: a closing quote mark or a semicolon ends the take early (rest of line dropped); 1-sentence tags come out breathy (seed sweep: ~/england-shorts/try_seeds.py).
**PAUSED 2026-11-26 ~14:30 (user at 97 % weekly tokens).** Cast agents stopped mid-build; resume from ~/england-shorts/CHECKPOINT.md
(per-short state table, next steps, resume prompt). Cast status: bigben nearly done, londonbridge/polarbear partial, Stuart trio
(blood/pepys/gunpowder) barely started. Nothing shown to the user yet; cast gate still owed.

2026-11-26 15:40 resumed (new account login). User REJECTED Blood + Pepys casts (hands/grips/weights; see [[cast-prop-grip-check]]).
All other cast builders stopped; one fix agent on Blood + Pepys first, coordinator reviews cast/checks/review_*.jpg, then roll out to
Big Ben (arm stump, floating glove, balloon gloves), polar bear, London Bridge, Gunpowder (not started).
2026-11-26 ~19:45: user saw the Pepys round-4 sheets: "looks good" (Pepys cast approved; 3 small trim fixes in round 5). Blood cast in round 5
(crown shown openly at H1, faint re-staged seated). Grip method saved in [[finger-grip-method]]. Pepys timing written:
~/pepys-short/blender/shared/timing.py (13 shots, sets garden / city / river). Next: Pepys set builders.
2026-11-26 ~21:15: user approved the Blood cast ("yes, go ahead") after round 5 (crown carried openly, seated faint). Blood sets started
(tower, whitehall); Pepys sets (garden, city, river) building. G4 eng1 (RTX PRO 6000) acquired 20:44, kept alive for renders.

2026-11-26/27 overnight (user asleep, "render by morning, no phone"): Pepys v1 finished 01:10 (13/24 -> v2 finish 15/24, motion
39 % low / mean 4.56); Pepys v2 full re-render (motion fixes S7/S11/S12/S13 + haze rim fix) on G4 eng1. Blood + Big Ben (v2 script,
4 sets) rendered on G4. polarbear/gunpowder/londonbridge: v2 scripts + voices only.
Lessons (all verified tonight):
- Fire kit: Blender adds image_user.frame_offset AFTER the cyclic wrap -> frames past 240 = missing file = MAGENTA. Offset via
  frame_start instead (fire_kit.py patched). ~/england-shorts/kits/fire/fire_fix.py: shared materials per offset bucket,
  near-camera dim+fade, lights culled (no shadows); per-fire shadowed 10 kW point lights blew frames white.
- Thin grey stepped line over skylines = compositor distance haze rim on far silhouettes; fix wk.haze(..., mist_erode=5).
- Sets that key per-shot render visibility override any hide_render you set by script (hide tests lie); clear keys first.
- Mac disk filled (128 MB free) from packed blends: pack -> push -> md5 check -> delete local copy, one set at a time.
- G4 (RTX PRO 6000, 177 GB) ran 7 EEVEE procs at once (~101 GB RAM) without reclaim; VM stops answering cb.py during 3 Mantaflow bakes.
2026-11-27 ~05:40 FINAL overnight: Pepys 17/24, Big Ben 17/24, Blood 16/24, Polar bear 14/24, all motion PASS, 2K + share (no phone),
report ~/england-shorts/MORNING_REPORT.md; gunpowder + London Bridge still at v2 voice stage. User has not reviewed any of them yet.
