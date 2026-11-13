---
name: shorts-first-2-seconds
description: "User rule 2026-11-13: fix the first 2 s of every short; Sydney lost 41 % at the start vs Howrah 20 %; face at frame 0, hold one shot to ~2 s, nothing across the lens"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 84ec7f94-af7a-401a-8400-5282a8c1aaa6
  modified: 2026-11-12T19:39:12.064Z
---

User 2026-11-13: "Work on the first 2 seconds. Sydney lost 41% of viewers immediately, while Howrah lost only 20%. Watch the two openings side by side."

What I found (~/shorts-openings-study/: 0.2 s strips, half-speed 3-way clip, first 3 s of all 20 reference shorts):
- Howrah frame 0 = two grinning engineers facing the lens plus the yellow coats; one held shot for 3 s, the pigeon walks in at 1.0 s.
- Sydney frame 0 = bird lying side-on on a bin lid, Gary peeking, dark bin across the bottom 40 %; four places in 3 s, aerial at 1.6-2.2 s.
- Reference: face in frame 0 in 19/20; first shot kept through 0.5 s in 18/20 (sheet frames at 0/0.5/1/1.5/2.2/3 s); early changes go closer to the same subject.
- Likely cause: the follow-camera rule ([[shorts-follow-camera]], 2026-11-12) was applied from frame 0 on Sydney; Howrah predates it.
- Confound: Sydney is also an Australian topic. Two shorts cannot separate topic from opening.

**Why:** the start-of-video swipe-away is the largest single loss on our shorts, and the user measured it.
**How to apply:** retention-story-short SKILL.md "First 2 seconds" section. Frame 0 = a lead's face mid-close facing the camera plus the hero object mid-act (e.g. the cooker whistling). Hold one composition to about 2 s / frame 60 (push of 5 % at most). Follow camera and travel only after 2 s. Nothing crosses the lens. Word one names what frame 0 shows. Hero sound hit at frame 0. Check frames 0/15/30/45/60 at full size against ~/shorts-openings-study/howrah_0-3s.jpg. score_short.py prints "picture change per frame 0-2 s" (information only, at most 33; Howrah 28.5, Sydney 39.9); it cannot see a missing face (cooker draft 27.5 while opening on a pot with no face).
Applied first on the cooker short: draft opened on the pot with a hair sweep at 1.0 s; the fixed 2K opens on Amma + whistling cooker, 22/24 ([[pressure-cooker-short]]). Overnight 2026-11-13 the four builders use it too ([[shorts-format-why-india]]).
Related: [[howrah-bridge-short]], [[cockatoo-bin-short]], [[retention-story-short-skill]].
