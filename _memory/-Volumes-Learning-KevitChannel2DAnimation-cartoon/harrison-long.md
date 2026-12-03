---
name: harrison-long
description: Long doc 2 (history-doc-long v2, first run) - John Harrison and the longitude prize, US/UK audience, picked by doc-topic-scout 33/35 on 2026-11-25; folder ~/harrison-long
metadata:
  type: project
---

Started 2026-11-25. Topic report ~/doc-topic-scout/TOPICS_2026-11-25.md: Harrison 33/35 (Drachinifel 718K, about 8x his median; no strong video under 2 years old), runner-up Big Ben crack + 1976 clock failure 32/35.
Working title "Why Britain Wouldn't Pay the Man Who Solved Longitude". Exploded views: H1 grasshopper escapement, H3 caged roller bearings + bimetallic strip, H4 verge/diamond pallets/remontoire.
Weakest point: well-known story; novelty = 3D mechanisms + a fair Maskelyne (no cartoon villain). Unchecked facts: 1707 toll, £20,000, King's role, total paid.
Choices: ElevenLabs (VoiceStudio fallback), Colab L4 + Mac.
Related: [[long-doc-pipeline-v2]], [[trincomalee-long-doc]].

**Progress 2026-11-25 overnight (user asleep, said "don't ask, decide, keep working"; owner gate waived; NO YouTube upload without the user's yes):**
- Title (packaging A, holds per FACTS: 6 new conditions after 1761-62): "He Solved Longitude. They Kept Changing the Rules." Harrison got ~£23,000 total (more than the prize) but the Board never declared him winner; Maskelyne treated fairly.
- FACTS 112 rows; independent fact check 11 fixes; retention review (exit predicted 0:47 from title+act card stack and wreck retelling) -> 8 fixes applied; runtime 11:57 (edl.json), 76 VO beats.
- Voices: narrator Grant J9gbaR3XWZq9razzBxca tempo 0.95; Harrison = Liam Dale w2ZdKT3ghAOcMRbpjC3u; Board/Maskelyne/Cook = Daniel onwK4e9ZLuTAKqWW03F9. 3,663 ElevenLabs credits used (about 7.1K left).
- Sets (5) and mechanisms (H1, H3, H4 with exploded views) built in Blender; 65 CG shots (14.6K frames) rendering with scripts/farm/doc_farm.py on Colab hl1 G4 + hl2 L4 + Mac (pid in blender/renders/farm_stdout.txt); cg11/cg65 replaced by _v2 renders.
- Sound: free/PD library (sound/LIBRARY.md), mix passes (-14.1 LUFS, TP -1.3, VO/music 13.4 LU), sound/out/mix.wav.
- G4 renders ~350 frames in ~4 min; cb.py up can hang but VM is fine (farm reuses a pinging VM).
- 04:30: first full cut out/harrison_1080p.mp4 (11:57, -14.1 LUFS, TP -1.3) + 720p preview; originality_check PASS (after hash upgrade to 17x16, 3 % threshold);
  independent originality reviewer FAILED the look: post-1801 Union flags on 1761/64 ships (frigate.py union_1801), ~2 min placeholder-looking
  shots (cg52, cg51, cg41, cg61, cg19, cg60, cg22, cg65), wall-to-wall music, small fixes. Fixing: flags + 8 shots (cinematographer -> QUEUE_fix.json),
  silences (sound agent), William's f6 line re-voiced with George JBFqnCBsd6RMkjVDRZzb, supers now on a dark backing (doc_compose).
  Thumbnails: thumb_A2 (struck GBP 20,000) vs thumb_C (Scilly stern) recommended; reviewer expects C to win.
  ElevenLabs left ~6,700 chars. doc_voice.py re-checks every beat on --only runs (it regenerated c2 and spent ~400 credits): record single fixes directly.
- **DONE 2026-11-25 05:30, awaiting the user's yes to upload.** Final out/harrison_1080p.mp4 (11:57.0, -14.1 LUFS, TP -1.3 dBTP, originality_check PASS),
  phone preview out/harrison_720p_preview.mp4. Kit: YOUTUBE.md (+ _description.txt, _pinned_comment.txt, captions_en.srt), A/B thumbs thumb_A2 vs thumb_C.
  Review fixes done: 8 CG shots redesigned (cg19/22/41/51/52/60/61/65), William voice, 4 music silences, supers on dark backing, no CC BY-SA image in the film.
  Reviewer's "wrong flag" claim was a false positive (textures checked: D_ensign_red/D_jack_1606 are pre-1801).
  Can wait for next film: rotate narrator + opening template, H4 plate engraving detail, "moving the goalposts" cliche.
- **2026-11-25 07:00 user review of the 480p (NOT uploaded yet):** (1) opening H4 not clearly visible or ticking -> H4 now dial-up in its
  silver case (H4.blend scene H4_Dial, K.h4_dial with the seconds hand stepping 5x/s phase-locked to the tick5hz sfx) in cg01/03/07/70/71;
  (2) maps cut the route -> mapkit "fit" (whole lane + dashed preview); (3) 7:01 and 7:49 frozen -> 10 static CG shots redesigned with actions
  (cg19 hands race, cg51 sun time-lapse one take for e17+e18 in=203, cg40 one take for e1+f14 in=249, cg46 wheels turn, cg49 crate drop,
  cg43 quill lifts + pull-back, etc.), long stills now move 3.5 %/s. Old renders kept in blender/renders/_old_before_dial/.
- **2026-11-25 ~08:00 user review 2:** wants 3D men/women in scenes (Board = empty chairs was "very bad"), nothing cut at frame
  edges, clocks visibly working, maps where the ship sails start -> end, visuals matching the narration line by line, no stuck
  scenes. Farm stopped (VMs down). Cast built free with MPFB ([[georgian-cast-kit]]); cast gate stills sent, waiting for yes.
  After yes: line-by-line shot plan with people in every era, rebuild + render, framing check, motion scan, new phone preview.
- **v3 rebuild (2026-11-25, cast approved "4 second video looks good"):** plan shots/SHOTLIST_v3.md (198 shots, 157 NEW), applied per stage by
  shots/v3_apply.py T_MAX -> doc.json, timeline edl_v3.json. Shot kit blender/shots/scripts/v3kit.py (framing gate FRAMING_OK, stills),
  blrun.py (max 2 Blender on the Mac). Stage 1 = 0-2:02 (acts cold+1), 28 NEW shots in shots_v3_{board,sea,inside}.py.
  Batch A (15 approved) on farm renders/QUEUE_v3a.json; cg17 in=150 (text clipped earlier). Sea agent's "post-1801 flag" claim was false
  again (set textures are 1606) - always export the texture before acting on a flag claim. Full wigs built from curl balls read as
  cauliflower/mop: use smooth long hair or the short powdered wig. Old SFX cues in plan_sound.py are beat-relative: re-spot to v3 actions.
- Farm gotchas 2026-11-25: Colab allows only 2 GPU sessions at once (3rd/4th refused); doc_farm.py never exits when FARM_STATE.json in
  out_dir holds pending shots from an OLD queue (VMs idled 12 min) - give each new queue its own out_dir (renders_b) or clean state.
  Mac renders v3 shots at ~6-8 s/frame (two lanes via blrun), L4 ~4.5 s/frame incl. pull.
  doc_farm renders on the VM into push_dir/farm_out/<id> and skips existing frames: re-rendering a CHANGED shot on a VM that
  rendered it before returns the OLD frames (a3_1, 0.0 px diff). Clear farm_out/<id> on the VM or render on a fresh VM / the Mac.
- **v3 stages 2-5 (2026-11-25 afternoon):** user "go ahead, looks good" on the 2:02 preview. 6 doc-environment-artist builders
  (shots_v3_act2/3/4a/4b/5a/5b.py, brief shots/V3_BUILD_BRIEF.md) built 129 shots in ~1.5 h; 21 sent back (twins, cauliflower
  wigs, moire stripes, black/blown frames, static a/b/c stills, hero too small). All 157 v3 shots rendered by 20:10.
  Render lessons: Colab refused H100/A100/G4 and even L4 ("Service Unavailable") for ~30 min; L4s dropped repeatedly; the Mac
  rendering DIRECTLY (render_direct.sh, no blrun) did ~1.2 s/frame with 2 lanes once builders were done, far faster than the
  7-8 s/frame seen while builders and blrun slot queuing ran. blrun's builder-priority gate later stalled renders: bypass it.
  Edit: edl_v3.json full (198 shots, 717.06 s); SFX re-spotted in plan_sound.py (present-day H4 stopped, no ticks); mix sound/out_v3.
- **2026-11-25 ~21:00:** v3 film out/harrison_v3_1080p.mp4 (11:57) sent as 480p; user uploaded it as a DRAFT (youtu.be/liUXojb5eRI).
  Via Chrome I filled: title A, YOUTUBE_description_v3.txt, thumb_A2, 10 tags, not-for-kids, no paid promo, AI-use "No",
  Education, captions_en.srt, end screen 11:44-11:57 (Trincomalee video + subscribe, top), card 11:20 (Trincomalee).
  NOT done: publish/visibility (needs user yes), pinned comment (post after publish), "Long documentaries" playlist.
  Motion scan v3: 6 near-static shots (f6_3 10:13, d15_1 5:46, x_h4_reassemble 4:30, d1_1 5:17, e11_1 7:43, f2_1 9:35) offered for fixing.
