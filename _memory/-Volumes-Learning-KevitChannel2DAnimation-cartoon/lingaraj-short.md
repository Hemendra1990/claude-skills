---
name: lingaraj-short
description: "Short \"Why the British Had to Peek Over This Temple's Wall\" (Lingaraj viewing platform): first zackd-3d-shorts short, MPFB cast; v2 22/24 sent 2026-11-14; v3 (blink/flag/crowd fixes, Colab render) DONE 2K 22/24 + motion PASS, sent 2026-11-15"
metadata:
  node_type: memory
  type: project
  originSessionId: ca797212-7878-475d-a15b-85367c3209aa
  modified: 2026-11-14T10:10:05.991Z
---

User 2026-11-14: "using the /zackd-3d-shorts create shrts on Lingaraj temple, you must bring 'why' in the title as my channel is more into why". Blender host answer: this Mac.

- Folder `~/lingaraj-short`: `research/RESEARCH.md` (sourced, each claim marked documented / belief / disputed), `SCRIPT.md` (161 words, fact table, must-not-say list), `voice_vs/voice.txt`, `blender/` (`temple.py` set builder, `chars.py` + copied `vkit.py` cast, `poses.py`, `sheetlib.py`, `sheet3.py`, `compose_sheet3.py`), `cast/sheet1_cast.jpg`, `sheet2_lead.jpg`, `sheet3_inworld.jpg`.
- Angle: the red viewing platform (Curzon Mandap) outside the north wall. Documented core: non-Hindus may not enter; in 1900 the Bengal government gave Rs 400 a year for repairs and withdrew it about 1903 because European officers were refused entry to inspect (Sutton, Modern Asian Studies 2013). Only two tiny explainer Shorts existed.
- Must stay "the story goes": that Curzon was turned away or ordered the platform (the on-site sign pairs 1925 with a Viceroy who left in 1905 and died March 1925). Tower is 45.11 m by survey, not 180 ft. No sanctum, no filming inside, no comic priests.
- Opening is place-first (aerial, then dive to the Officer by about 1.7 s), per [[shorts-opening-place-first]].
- Cast (9): Officer (lead), Clerk, Gatekeeper, two visitors of today, flower seller, man with pot, older woman, boy. Known faults at the gate: Officer's tunic is a padded jacket (puffy), waxy faces, stiff tube cloth, flower seller's modern bob, boy's T-shirt.
- Set first pass from survey figures (1,097 objects, 100 shrines); still no trees (must be BlenderKit), plain ground, thin town.

User on the corrected sheets (2026-11-14): "cast look fantastic". So realistic MPFB humans with fitted period costume (built by an agent from `vkit.py`, then five named faults fixed) is a proven, liked cast route for Blender shorts.

**Why:** first real use of [[zackd-3d-shorts-skill]]; the user's channel format is [[shorts-format-why-india]].

**State 2026-11-14 17:15:** cast approved after five fixes (tunic, faces, folds, flower seller hair, boy shirt); voice default pace 0.875 (41.67 s);
one continuous camera, 1252 Blender frames + 78-frame end card = 1330 frames (44.3 s). `blender/short.py` builds it from `out/set.blend`;
final render of `out/short_render.blend` to `render/frames/` (resumable) at 2K, 32 samples, ~8-16 s a frame; then `python3 finish.py`
(captions + end card + mix) -> `lingaraj_2k.mp4` + `lingaraj_720p_share.mp4`. Audio: `audio/lingaraj_audio.py` (-14 LUFS, original score + library SFX).
End-card photo verified on Commons (Krushna C Mahapatra, CC BY-SA 4.0); headline verified from OdishaTV page. Still to do: score_short.py, motion_check.py, full-size frame check, deliver.

**How to apply:** after render: finish.py, score + motion gates, check one frame per beat at full size, deliver with YOUTUBE.md.

Lessons from this session (also written into the skill's troubleshooting): a character keyed hidden while its feet-to-floor lift is measured lands at z = -1e9; hiding off-screen characters halves render sync; the Mac was shared with another session's renders (swap 13/14 GB).
Earlier lessons: Blender's own Python has no Pillow (compose sheets with the system Python); a subject looking at a landmark cannot show face and landmark in one frame, so shoot the face from the landmark's side; work out bearings from the camera so extras stand in the gaps between leads.

Related: [[piplantri-short]], [[character-approval-gate]], [[konark-short]].

**v1 result 2026-11-14 ~19:30:** 13/24 + motion FAIL (44 %, mean 4.00). Misses: saturation 0.246, line density, tail, % voiced, hook transients,
all four ART checks. Causes: camera swings that showed only sky, plain gradient sky, untextured stone/ground, pale AgX + haze, static dialogue holds.
v1 kept as `lingaraj_2k.mp4`, frames in `render/frames_v1/`, scripts `blender/temple_v1.py`, `short_v1.py`, `finish_v1.py`.

**v2 (started 19:50):** `blender/look.py` (CC0 Poly Haven photo textures projected in world space, `sunflowers_puresky` HDRI, painted houses,
striped awnings, bunting with a Wave modifier), set `out/set_v2.blend`; `short.py` new CAM_KEYS (no sky-only swings, arcs on dialogue, low
flight through shrines), lane walkers; `grade/grade.py` finishing grade applied in `finish.py` (stills: detail 31, richness 4.22, value range 0.78,
edges 0.084; flat 0.14 was the remaining miss, all blue sky); narrated tag "That's the real platform. Go on, take a peek." spliced by
`voice_vs/splice_tag.py` (seed 512, -0.8 st), video 1311 frames; two hook hits added; mix re-done (-14.02 LUFS).
2K render from `out/short_render_v2.blend` queued behind `~/shorts-night/lock.sh blender` (another session renders piplantri s01.py; swap was full).
Check motion per chunk with `chunk_motion.sh`. Then `finish.py`, score_short, motion_check, full-size frame check, deliver, commit skill updates.

**v2 DONE 2026-11-14 22:40:** `lingaraj_2k.mp4` (43.7 s, 1311 frames) + `lingaraj_720p_share.mp4` (sent). Score 22/24 (misses only voice over bed 10.4,
pitch 142.9); motion 18 % low, mean 6.18. ART: detail 55, richness 4.28, flat 0.062, value range 0.82; saturation 0.45; brightness passed after
adding gain 1.2 to the grade (first finish read 0.454). Hook hits needed louder broadband hits 3 frames before "peeked"/"wall" (onset strength is
normalised to the loudest hit in the whole mix). Faults fixed at full size before delivery: sky-only whips, red wall-top blur, white "frosty" trees
(EEVEE motion blur vs HDRI, blur now off), horizon band (ground 200 km, haze = sky horizon colour), clipped counter and sign, arrow hidden behind
officer, camera over the clerk's hat, tiny X marks, officers out of frame on "gone". Known small faults left: shrine hides the tower on the word
"Lingaraj" (0.5 s), shadow of the floating X on the door. v1 frames in `render/frames_v1/` (4.9 GB, deletable). Skill commit 9c05e0c pushed.
Render took ~62 min at 4.2-6.3 s/frame once the other session (cartoon-f9) released the shared lock; per-chunk motion checks while rendering
(`chunk_motion.sh`) caught weak seconds early.

**v3 (user 2026-11-14: "screen blinks", "make the flag wave", "add more people"; then "yes, pls consider moving to colab"):**
blink = ground, not light: a 200 km plane (sun shadow flickered on alternate frames) and then a 128-gon disc (lane lost its depth test on Metal);
fixed by a 4 km box + four far rectangles, none casting shadows, checked by a whole-video brightness-alternation scan. Flag: in-plane Wave
(`use_normal False`) + rotation-Z sway driver, verified with a fixed camera. Crowd: cast sets 3-5 recoloured (Hue/Sat on clothing materials),
walkers in the opening and the second courtyard, set 5 static. Final 1252 frames rendered on Colab L4 from a packed .blend (2026-11-15),
JPEG q95 into `colab_push/frames`, read by `finish.py` `frame_path()`. Old frame folders `render/frames_old`, `colab/frames_old`, `render/frames_v2a` are superseded.
Found after the Colab render (2026-11-15): in the opening aerial the court paving, lawn and red lane popped in at frames 26-28 (depth fight,
near clip 0.05 m vs layers 3-6 cm apart, seen from 150 m). Fixed by `blender/clip_fix.py` (near clip keyed to 1/4 of nearest bbox distance,
max 10 m, frames 1-48; called from `short.py` build) and frames 1-52 re-rendered on the Mac. Brightness-flip count v2 -> v3: gate 20 -> 0,
"stood" overhead 21 -> 0, whole video 130 -> 26 (rest are camera whips that v2 also had: 100-107, 851-858, 1104-1107).

**v3 DONE 2026-11-15 04:05:** 22/24 (misses only bed 10.4 + pitch 142.9), motion PASS 20 % low, mean 6.18; 720p share sent. Skill commit e32a75a pushed.
Previous v3 outputs (subtle flag, aerial pop) kept in `prev_v3a/`.
2026-11-15 ~09:20: superseded frames and backups deleted at the user's request (frames_v2a, frames_old x2, prev_v3a, pre-clip-fix .blend + .blend1, frames_pre_clipfix, frames_fix); kept colab_push/frames (finish source), short_packed.blend, the masters. Build copied into the skill as examples/lingaraj/.
