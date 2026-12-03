---
name: singing-stone-short
description: "First Google Flow short (2026-11-19) \"Why This Ancient South Indian Temple Rings Like Musical Bells\" - Hampi/Darasuram, Flow via Claude in Chrome, premise fixes, at cast gate"
metadata:
  node_type: memory
  type: project
  originSessionId: 01ca1b01-fc5e-4564-8476-2f5917b25427
  modified: 2026-11-19T16:16:41.411Z
---

User asked 2026-11-19 for a short made in Google Flow through Claude in Chrome, "matching our skill" (script formula, VoiceStudio narrator, captions, mix, end card, gates). Folder ~/singing-stone-short (SCRIPT.md has facts + Not used + shot plan).

- Premise fixes told to the user: no phonolite and no hollowing (Kumar et al. JASA 2008: solid granite shafts, flexural vibration); Darasuram "singing steps" verified only as a name (Wikipedia), seven-swara detail is tourism-only.
- Flow facts: user's account is ULTRA; Nano Banana 2.1 images 0 credits; Omni 1.2 Flash 720p 4 s video = 12 credits. Uploading local images triggers a "Rights to use this image" agreement (needs the user's yes). Flow's upload input is created off-DOM: patch HTMLInputElement.prototype.click to append it, then file_upload by ref.
- Cast v1 (Meenu, Thatha, Dr Kavya, Guard Mani) APPROVED; world = 3D CGI with flat 2D cast (user pick). Voice default 0.875, 56.1 s.
- Flow recipe that worked: one anchor keyframe (S01, favourited) then every other keyframe made as an EDIT of it ("New shot in exactly the same 3D world style...") so style holds; versions stack inside one asset, and the version selected in the editor is what the Frames picker uses. Video = Frames mode, Start frame, Omni 1.2 Flash 720p, 3 credits/s; prompt "Animate this exact frame... No dialogue, no music, no on-screen text". Clip audio came back clean (ambience, knocks, laughs) and works as the SFX layer.
- After 11 clips (~213 credits) Flow failed one with "We noticed some unusual activity... browser extensions that modify the page" = anti-automation flag; stopped generating, S11 became a still push-in. Ask the user to hit retry themselves.
- Local ffmpeg has no libass/drawtext: captions burnt with PIL frame pipe (build.py). Files: ~/singing-stone-short/build.py, clips/, final/.
- Flow output carries a small visible sparkle watermark bottom-right; left in place.

Related: [[character-approval-gate]], [[shorts-voice-pace-question]].

Outcome 2026-11-19 22:55: delivered v1 2K 56.1 s at 17/24 + motion FAIL + visual gate FIX LIST (below the 22 floor), user not yet reviewed.
- Digital 1.3x pans pushed scorer to 21/24 at half scale but cropped leads' faces at frame edges (gate caught it); 1.12x keeps faces, score 17. Scorer's "camera moves per 10 s" barely moves: Flow clips' own drift merges pan phases, so moves ~ shot count.
- Flow defects the gate found (need regeneration, not post): fused/extra hands, garbled guard badge, costume drift (Meenu pink skirt in S10/S11), floating pillar top in S10, S12 dusk jump; motion gate fails on Flow's gentle subject motion (mean ~1 vs min 5) -> prompt bigger actions next time.
