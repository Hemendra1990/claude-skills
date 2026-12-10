---
name: ice-ship-version-b
description: "Ice ship Short version B (Tudor ice to Calcutta), independent of the other session's cut: FINAL rendered 2026-12-04, not uploaded; lessons inside"
metadata:
  node_type: memory
  type: project
  originSessionId: 357228a6-0690-461c-b26c-a056fe7afb18
  modified: 2026-12-03T16:27:06.038Z
---

User 2026-12-03 ~21:45 IST: another session (scratchpad s/825354836465, not in the app's session list) built "Why America Sold Frozen Ponds to India"
in `whyalaya-universe/` (Blender EEVEE, cast Kyu/Barfi/Ghanti/Garmi) with outputs in `Videos/Shorts/2026-12-03/ice-ship/`, and was rendering its final 1080p.
User: "I want to compare your output and the other ones, so after that finishes, you start. do not copy his work."

**Why:** they are comparing two independent takes on the same script + creative brief (the brief that asks for an original universe, words as physical 3D objects, a loop ending, and section 12 pre-production docs).
**How to apply:** version B lives in its own folders (sources outside whyalaya-universe, renders in `Videos/Shorts/<date>/ice-ship-b/`); never read or reuse
the other session's PREPRODUCTION.md, cast, worlds, voice or drafts; invent new species/names. Answers given: ElevenLabs narrator, ~3.5 w/s to fit 55 s,
Blender on Colab, 1080x1920 (brief spec, overrides house 2K for this one). Start heavy work only after the other render ends. No upload.
**Outcome (2026-12-04 ~01:10 IST):** final at `Videos/Shorts/2026-12-03/ice-ship-b/final/ice_ship_b_1080x1920.mp4` (49.8 s) + `_share.mp4`,
thumb, docs (QC.md = section 13 answers). Sources in `whyalaya-iceship-b/`. Two blind reviews: 6.5 -> 7/10, all must/should-fix items done after.
Not uploaded; owner decides. Owner was away: cast, voice and draft gates were skipped (listed in QC.md).
Lessons: (1) "A third melted ... 100 tons survived" got flagged as bad maths even though true per the 1833 source; line now "Nearly half melted away".
Write numbers so the viewer's own sum works. (2) Colab G4 and L4 both gave "Service Unavailable" and a later L4 hung on every exec; this Mac rendered
the 1080 final in about 35 min with 2-3 parallel Blender jobs (tools/farm.py), so local is a fine fallback for EEVEE shorts.
(3) kit.show() lost its hidden key when t_on*30 ended in .5 (banker's rounding); fixed to frame-exact keys.
Related: [[icehouse-short]], [[character-approval-gate]], [[facts-primary-sources]].

**v2 rework (started 2026-12-04 ~09:00 IST, owner present):** owner disliked v1 look ([[shorts-dialogue-not-slideshow]]).
Answers: anime VRM cast in 3D (anime-3d-film pipeline), ElevenLabs character voices, 60-70 s, render on this Mac (Colab fallback).
Sources in `whyalaya-iceship-b/v2/` (script.txt approved = narrator + 9 dialogue lines; SHOTPLAN.md 24 shots / 8 sets;
voice_el/ 68.2 s; voices/crowd/ 6 extra "Swamiji!" takes). Owner said "Pick by letter" -> I picked voices: Docker Hank, Tudor Mark,
Cutter Jerry B, Sailor Leo, Captain Chuck, Babu Darshan, Briton Posh Josh. Cast v1 (VRoid hoodies) failed my own gate; owner chose
"build costumes in Blender": anime/costumes.py -> blender/out/chars_anime.blend, cast_sheet_v2 APPROVED 2026-12-04.
Owner pointed to Tripo for 3D assets ("tripo is also connected"): 7 HD v3.1 models in v2/assets/tripo (TRIPO.md); account runs
3 tasks at once (4th+ returns concurrency_limit_reached and leaves an 'admitting' record that never runs).

**v2 FINAL (2026-12-04 22:30 IST, not uploaded):** `Videos/Shorts/2026-12-03/ice-ship-b/final/ice_ship_b_v2_1080x1920.mp4` (68.2 s)
+ `_v2_share.mp4`, `thumb/thumb_v2_1080x1920.jpg`, docs in `docs/v2/` (YOUTUBE, CREDITS, QC). Owner saw the 540p draft: "everything looks good".
-14.0 LUFS / -1.6 TP; motion PASS 7 % / mean 5.05 (first draft failed 67 % / 2.69: slow sine-eased cameras read as stills; fix = keep the camera
moving through cuts (LINMIX) + bigger arcs, shotlib.energize). Mac render: 3 Blender jobs ~4-7 s/frame at 1080x1920, ~65 min.
Gotchas: `nohup ... &` jobs die with the Bash tool shell, so use run_in_background; assemble must wait until ALL frames exist (it held the last frame).
