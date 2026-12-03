---
name: indopak-wagah-short
description: "Overnight 2026-11-28/29 short 'Why India and Pakistan End Every Day in a Draw' (Attari-Wagah flag race); old pipeline, ~/indopak-short; DONE 2K 53.8 s 22/24, motion PASS 5.35 after lead pass, 3 reviewer rounds; metric + visual lessons"
metadata:
  type: project
---

Overnight batch 2026-11-29 (video 2, user asleep, rules ~/batch-2026-11-29/SHARED_RULES.md). Brief: funny but important India AND
Pakistan short, warm and fair. Picked the Attari-Wagah ceremony after trend research (VOA ceremony clip 21.8M, Indian Express
sweets-exchange clip 8.2M: the WARM angle wins); mango diplomacy weak; Kartarpur + Indus treaty dropped as live political disputes.
Angle: rivals out-do each other (kicks, flagpoles 360 -> ~400 -> 418 -> ~456 ft, 25,000-seat stands) yet both flags come down at the
same moment; since 24 Apr 2025 gates shut, no handshake. Facts + sources: ~/indopak-short/research/FACTS.md (Pakistani news sites
blocked from this Mac; used Wayback ProPakistani + neutral outlets).

Code: elephants-bees src/videos/wagah (wworld.ts world, wstory.ts word-keyed camera/acting, cast.ts BSF + Ranger fan turbans and
10 fans, flags.ts correct flags, wkit.ts BlenderKit GLBs), entry src/wagah-entry.tsx, stills scripts/wagah-stills.mjs.
Voice ca2b8a4d 0.76/0.04, 168 words 53.6 s. Mix ~/indopak-short/audio/wagah_audio.py (no music, own SFX library).

Lessons:
- score_short "real camera move" = global affine (RANSAC inliers >= 45 %) >= 2 px at 270x480/15 fps. Bouncing crowds near the lens
  break RANSAC, so a pan over a jumping crowd does NOT count. motion_check = p90 of flow minus median at 180x320: uniform sky and flat
  colour regions give ~0 flow, so sky-dominated shots read static even with a flag rising. Recipe that balanced both: crowd goes wild
  only on "hype" beats (crowd close-ups, pole shots) and sways gently elsewhere; pans on two-shots; trucks for parallax shots.
- Every visual fix (wider framing for fairness, centred two-shots) lowered motion; plan framing for both from the start.
- beats.json keys must all exist: an undefined key (B.every2) made seg() NaN and the ceremony flags silently vanished for 3 renders.
- MeshStandard flag cloth goes black in shade: give flags emissiveMap = map (0.5).
- mirror() of a pose must also negate IK `at` x, or the mirrored salute lands on the face.
- Independent reviewer (3 rounds) caught: face cut by edge on one nation only (fairness), black Pakistani flag, salute over mouth,
  noon sky on "the sun sets", camera inside gate pillar mid-glide.
- What finally passed both: shots taken from INSIDE a stand with cheering fans in the foreground (motion 6-10) for the
  flag-lowering, gates and ending beats; pans (not trucks) with calm crowds elsewhere so 'real camera move' stays >= 34.3 %.
Related: [[railball-short]], [[shorts-score-floor-22]], [[shorts-no-static-feel]], [[shorts-format-why-india]].

v2 2026-11-29 (owner: "boring, no camera movement, same character > 5 s"): picture rebuilt to 60 scenes of 0.85 s (shots_v2.json via gen_shots.py, scenes.json drives wstory.ts camera table C), v2_2K 22/24, motion 8.90; v1 code in ~/indopak-short/v1_src.
Lessons: score_short counts a cut as hard when the scene around it is calm (8 found) - a 0.3 s whip-in + 0.2 s whip-out fixes it; crowd A/B pose flicker breaks the RANSAC "real camera move" even on calm beats - calm crowds must hold one pose.
Lessons: guard billboards at x=0 collide with the stand divider fence (hide it when |cam.x| < 1.6); a CSS brightness lift after "wins" washed out the sunset - keep grade <= 1.06 there; IK `at` cannot lift hands above the head, use FK sh 150.
