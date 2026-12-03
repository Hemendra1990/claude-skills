---
name: trincomalee-long-doc
description: "Long History-Channel-style documentary of the Trincomalee short, 10-12 min, hybrid archival + Blender, ElevenLabs, Colab L4 + Mac; new skill first; started 2026-11-22, folder ~/trincomalee-long"
metadata:
  type: project
---

User 2026-11-22: make long form of [[trincomalee-short]] in History Channel documentary style; research doc craft first
(storytelling, camera, timeline), build a skill, then the video. Answers: ElevenLabs, Blender Colab L4 + Mac, 10-12 min,
hybrid visuals (public-domain paintings/photos with Ken Burns + animated maps + Blender reconstructions reused from the short).

- Folder ~/trincomalee-long; research/DOC_CRAFT.md (craft agent) + research/FACTS.md (primary-source agent).
- Rules: [[facts-primary-sources]] fact-check before voice, [[agent-effort-high]], [[voice-picks-by-ear]].

**2026-11-22 status:**
- New skill `~/.claude/skills/history-doc-long` built and tested: doc.json -> doc_timeline -> doc_compose (Ken Burns, doc inserts, mapkit maps, cards, supers, CG seq, dissolves, act chunks ~1x realtime with 2 jobs), doc_voice (ElevenLabs + Scribe), doc_mix, doc_plan_check, archive_fetch (curl; Wikimedia 429s bursts, so --sleep 25).
- Script ~/trincomalee-long/doc.json: 11:45, 1,470 words, 5 acts + cold open, 7 reader quotes. Fact check found 9 must-fix lines (cut Jamsetjee quote, copper "under sheathing", land promised not granted, Briggs cite), all fixed.
- Voice reel sent: narrators David / Peter Guiness / Grant / Langston, British readers Liam Dale / Old Wizard, Indian readers Vaikunthan / Kabeer.
- AT GATE: waiting for voice picks + script yes. Then record voices (~4,200 credits of 24.6k left) and render 17 CG shots in 16:9 from the short's sets (Colab + Mac).
- 2026-11-22 later: user said "go with your recommendations": voices Grant (narrator J9gbaR3XWZq9razzBxca), Liam Dale (reader w2ZdKT3ghAOcMRbpjC3u), Vaikunthan (Jamsetjee xo3pkHo1LLuYznzuyHou). Recorded 70 beats, 3,391 credits, 0 regens.
- Timeline 11:41 with defaults gap 1.0 (126 wpm). Music: 11 ElevenLabs music cues (~12.5 credits/s, ~9.5k total; balance about 10.8k left). Mix -14.1 LUFS / -1.2 dBTP, VO 13 LU over music.
- Draft out/draft_preview.mp4 sent. 3 CG builder agents (bombay / sea / land) are rendering 17 shots (~5,800 frames) per blender/BRIEF_cg.md. Final render after the CG lands, then archive re-fetch for the failed images.
- 2026-11-22 night: all 40 archive images fetched. 17 of 19 CG shots were delivered. Contact sheet out/cg_contact.jpg sent.
  User said "yes" to the documentary grade (now the `cg` grade in doc_compose) plus a cg08 fireball re-render.
  Then the user went to sleep: "don't wait for my confirmation". So finish and deliver autonomously.
  YOUTUBE.md written. It flags 6 CC BY-SA images and that ElevenLabs Music commercial use is unverified.
- **DONE 2026-11-23 00:32:** out/trincomalee_doc_1080p.mp4. It runs 11:41 and measures -14.1 LUFS, -1.3 dBTP, LRA 4.9; plan check 0 FAIL. The 720p preview and YOUTUBE.md were sent. Awaiting the user's verdict.
  - Lesson: a JPEG that a builder had half-written (cg06b frame 13) passed the size check. Decode every frame with cv2 and watch for "Corrupt JPEG" before the final render.
- **v2 rebuild (2026-11-23 ~01:00):** the user reviewed the 1080p and found it too slideshow-like. Their brief:
  - cinematic animated film, environments, rigged acting characters;
  - camera variety, bright light;
  - no image over 2 s without activity.

  Then: "Flow max 300 credits, build in three.js / Blender with depth, no AI-content feel".
  - Plan: v2/plan.py -> shots_v2.json (190 shots: 146 three.js, the rest maps, archive inserts and Blender), v2/ENGINE_SPEC.md, v2/BIBLE.md.
  - Agents ENGINE / CAST / SHIP started 01:30. Code is in elephants-bees src/videos/trinco/, renders go to v2/renders/<id>.mp4.
  - v2/build_v2.py -> doc_v2.json -> edl_v2.json (same 701.2 s, same mix.wav). It falls back to the old visuals per beat until each render lands.
  - Flow spent 36 credits. The user said NOT to use the Flow clip in the opening (2026-11-23), so both clips were moved to v2/flow_unused and are never used.
- **2026-11-23 ~03:30 v2 first full cut built:** out/v2_draft_540p.mp4 (701 s). It has 165 three.js shots from 5 set agents (bombay 45, interior 39, england 38, sea 37, forest 6) plus maps, cards and 12 archive inserts. Nothing in it is from Flow.
  - Motion check: no 2 s stretch is static, and median frame-diff is 5.9.
  - Second passes are running on bombay, england and sea weak shots. Then the final 1080p render goes to out/trincomalee_v2_1080p.mp4.
  - Lessons:
    - One shared Remotion bundle across 5 agents breaks whenever any one file is half-written. Each agent needs its own REMOTION_TMP or entry.
    - The ship GLB decks are single-sided.
    - The stern name text has to be hidden.
- **v2 DONE 2026-11-23 02:45:** out/trincomalee_v2_1080p.mp4 (11:41, -14.1 LUFS, -1.3 dBTP).
  - Phone copy trincomalee_v2_phone.mp4 and YOUTUBE.md were sent; awaiting the user's verdict.
  - The story check caught errors that were then fixed: Jamsetjee standing behind his deathbed, Napoleon as a ghost, the quote bar over the carving, and a giant cropped face.
  - Known weak spots: T090 swell stripes, macro rot and copper, and Napoleon still only OK.
  - Lesson: check a labelled mid-frame sheet of every shot against its narration. Set agents pass their own gate yet miss story logic.
- **Published 2026-11-23 ~07:06 (video yq0-86YELOw).** Studio check at 22:38 (15.5 h in): 88 views, 730 impressions, CTR 3.0 %, AVD 2:41 (22 %), 2.8 h watch, +1 sub. Traffic: browse 35, related Shorts 21, other 32. The retention graph said "not enough data". The same-title Short sAv18aqfeR4 had 177,737 views by then, so its traffic barely converts to the long video. Diagnosis: a weak small-figure thumbnail, a title copied from the Short (no new promise), and a channel audience that only watches Shorts. Re-check retention at 48-72 h with film-analyst.
- **Studio check 2026-11-24 ~23:33 (40 h in):** 167 views, 1.0K impressions, CTR 3.8 %, AVD 2:25 (20 %), 4.3 h watch, 9 likes, 0 comments, 0 shares, +1 sub. Traffic: browse 81, related Shorts 41, other 45. Retention: 62.3 % at 0:30, 43 % at 2:57, 30 % at 4:57, flat 30 % to 10:58, so the leak is the first 5 min and the back half holds. The curve's area (~38 %) disagrees with the 20 % AVD; small sample. Geography and demographics: not enough data.
- **2026-11-24 repackage (user: "you update other things in studio"):** title changed to "Why This Indian-Built Warship Outlived the British Empire" (verified after reload). Related-video link to the long video added on Shorts Dharmapada (uoZjKr4A8Us) and Irula (BnEWPBHWEss); the Trincomalee Short (sAv18aqfeR4) already had it. Howrah (ZJYJ1HngIWA) links to the Viking Short, left unchanged pending user. New thumbnail prompt given to the user (big Jamsetjee face + ship + faded empire map, "STILL AFLOAT"). Do not use the "damned black fellow" carving for this ship: FACTS row 41, it was on an 1800 frigate.
- 2026-11-24 late: user uploaded the new thumbnail (big Parsi builder + mallet, ship right, "STILL AFLOAT" + "1817" badge), as a direct swap, not an A/B test. Title and thumbnail changed together, so a CTR change cannot be split between them. Baseline before: CTR 3.8 % on 1.0K impressions, ~80 views/day. Review notes: white coat with buttons reads as a chef's jacket (should be a wrap angarkha), the 1817 badge is unreadable on a phone, the empire map reads as plain beige paper.
- 2026-11-24 thumbnail v2 (direct swap again, one uploaded thumbnail, no A/B test): one-line "STILL AFLOAT", big red "1817" badge, pink map with crumbling edge, bigger ship, collar coat (chef look mostly gone), bright red tall cap (reads a little like a fez). Judged good to keep; measure CTR vs 3.8 % baseline after 48-72 h.
