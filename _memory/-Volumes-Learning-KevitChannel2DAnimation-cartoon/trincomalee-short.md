---
name: trincomalee-short
description: "Short 'Why Britain's Oldest Floating Warship Was Made in India' (HMS Trincomalee, Bombay 1817, Wadia), zackd Blender on the Mac, ElevenLabs, 1999 pace; started 2026-11-21, folder ~/trincomalee-short"
metadata:
  node_type: memory
  type: project
  originSessionId: d5ec1874-7252-48e9-98c5-b3766456f83f
  modified: 2026-11-21T07:37:29.206Z
---

User 2026-11-21: /zackd-3d-shorts "Indian History connected with any countries like USA, UK, Vietnam, Bali..., visually appealing and colourful, aerial + dolly + close-up camera, mesmerising, hook people can't ignore".
Offered Chennai Ice House (USA) vs HMS Trincomalee (UK); user picked **Trincomalee**. Answers: voice **ElevenLabs**, Blender **this Mac**, pace **1999 style**.

- Folder `~/trincomalee-short` (research/src has the downloaded sources, bk/ ship search).
- Key sources: Wikipedia raw; Friends of HMS Trincomalee TK001 history (plans lost on HMS Java sunk by USS Constitution 1812; oak ship life 11.75 y vs teak 30 y; silver nail; 2nd-oldest warship afloat in world), QD040 (JRAS 1860 via Gen. Briggs: Jamsetjee had "This ship was built by a damned black fellow, A.D. 1800" engraved on a frigate's kelson, NOT Trincomalee), QD12 (Analectic Magazine 1813: teak oil preserves iron + destroys worm, Chiffonne bolt test).
- Rejected: HMS Minden wrote-the-US-anthem claim (myth per Wikipedia).
- Assets: Meshy balance 1 credit; BlenderKit not logged in (api key empty), only true frigate 93513ce5 is paid; free Dutch ships are 1600s galleons (wrong era).

**How to apply:** if resumed, read ~/trincomalee-short/SCRIPT.md + research/RESEARCH.md first; cast gate + voice pick by ear still owed. Related: [[zackd-3d-shorts-skill]], [[shorts-format-why-india]], [[voice-picks-by-ear]], [[character-approval-gate]].

**Status 2026-11-21 ~15:10:** voice LOCKED (ElevenLabs David rSLmFOTRq9g87aTxSUr6, tempo 1.12, 62.31 s, voice_el/final); title "Why Britain's Oldest Floating Warship Was Made in India"; timing blender/shared/timing.py (17 shots, END = USS Constitution in sea set); sound DONE audio/mix.wav (-14 LUFS, cards 63.43/63.83/64.23); finish.json drafted (proof card, Chris Morgan photo). Ship (blender/ship) + 5 sets phase 1 done; CAST APPROVED ("looks good"); phase 2 agents (effort high) running per BRIEF_phase2.md; coordinator renders sets one at a time into blender/frames.

**DONE 2026-11-21 18:09:** `~/trincomalee-short/Why_Britains_Oldest_Floating_Warship_Was_Made_in_India_2K.mp4` + `_share.mp4`, 62.47 s, 22/24 (only bed + pitch), motion PASS 14 %. Render split: Mac (sea, harbour) + 3 Colab L4 trinco-1/2/3 (bombay ~4 s/f, england, forest; packed .blend 1.7 GB, push 3-15 min each) — VMs stopped after. Finish fixes 14->22: whips at every set join + in-set hard cuts, dissolves on time-lapse jumps, lingaraj grade with sat 1.36, end cards INSIDE the narrated tag (last_render 1800, total 1874, mix cut to 62.55 s + gentle compressor for LRA 1.9).
Lessons: (1) a `while pgrep -f "X"` wait loop matches its own bash command line -> waits forever; use a pid or `[X]` pattern. (2) words.json from voice_el.py uses key "w"; finish_short needs "word". (3) cb.py sh launch often drops connection; verify with pgrep on the VM and relaunch. (4) 4 parallel xhigh builder agents cost ~1.5M+ tokens; user asked for effort high.
Weak spots shipped: Malabar forest shot (floating-looking rocks, small elephants), bolt/shipworm macros unclear.

**PUBLISHED 2026-11-21 ~19:00** (Public): https://youtube.com/shorts/sAv18aqfeR4 — user uploaded the 2K via an ngrok link; I set title/description/tags, AI = No (user's choice), not for kids, Public.
Upload lesson: Chrome file_upload + Drive MCP cap 10 MB; never compress the master to fit (user: "compression will eat the quality"). Colab Drive auth needs an interactive click. What worked: `python3 -m http.server` on a random-hex subfolder + `ngrok http PORT` (ngrok configured on this Mac), user downloads and uploads, then stop both.
