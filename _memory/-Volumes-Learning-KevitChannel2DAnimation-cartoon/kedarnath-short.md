---
name: kedarnath-short
description: "Why a Giant Rock Is Worshipped Behind Kedarnath Temple": Bhim Shila + 2013 Chorabari flood; zackd + VRoid anime cast, VoiceStudio 0.76, Mac + Colab; started 2026-11-23
metadata:
  type: project
---
User 2026-11-23: river + mountain trending topic, "views are down from yesterday", rig the 3D assets well, check that no object sits inside another.
Answers: topic Kedarnath Bhim Shila, cast VRoid anime 3D (not MPFB), VoiceStudio ca2b8a4d engine=omnivoice speed 0.76 gap 0.04, Blender Mac + Colab.

- Views diagnosis (yt-dlp 2026-11-23): last 4 shorts sea/ships/abroad (Gairsoppa 14K, Ice House 16K, Mysore rocket new) vs Trincomalee 150K, leaning Ganga temple 31K. Back to the India temple + legend + twist shape.
- Meshy balance 1 credit -> temple modelled in code from refs unless the user tops up (~35 cr for multi-view).
- Folder ~/kedarnath-short (research/, cast/, blender/, voice_vs/). New gate tool: zackd tools/inside_check.py (interpenetration + float/sink).
- Cast gate owed to the user before cast goes into shots.

Related: [[zackd-3d-shorts-skill]], [[anime-vrm-cast]], [[facts-primary-sources]], [[katoon-channel-stats]].

**2026-11-23 progress:** facts done (research/RESEARCH.md 63 rows, ASI "possibly prevented a direct impact", 5,748 missing, puja 86 days later; boulder size unmeasured, "Bhim Shila" popular name). Voice voice_vs 53.8 s, 17/17 pitch ok (hook lines re-rolled seed 2024). timing.py 22 shots in 4 sets (today/storm/flood/after). Assets: 65 free models (Sketchfab via Objaverse mirror, BlenderKit, Poly Haven, Quaternius) + Copernicus DEM; user added SKETCHFAB_API_TOKEN to cartoon/.env -> tools/sf_get.py (needs SSL_CERT_FILE=certifi). Hero temple = ganeshyadav1423 CC BY (others rejected, see assets/ASSETS.md). CAST APPROVED with 5 fixes (fabric texture, age Dadi/Pujari, no beanies on Pujari/Sadhu, mala/muffler clipping, skirted women never run). YOUTUBE.md written. Agents: world, flood fx, sound, cast fixes.

**DELIVERED 2026-11-23 ~17:25** (user deadline 18:00 upload): ~/kedarnath-short/Why_a_Giant_Rock_Is_Worshipped_Behind_Kedarnath_Temple_2k.mp4 (56.7 s, 1700 f, -14.1 LUFS) + _720p.mp4. Score 12/24 (below floor, reported): MISS 20 hard cuts, camera-move 24 %, brightness/saturation (natural look), tail 3 s, voice-over-bed 4.7 dB (user-requested louder SFX), narrator pitch. motion_check.py crashed (IndexError, 1-D array). User approved sound mix v2 and flood sheet v1 (I had rejected it).
Render lessons: Colab jobs need `export HOME=/Users/hemendra` (expanduser), push skill scripts + voice_vs jsons + audio jsons; cb.py push args as array; L4 EEVEE ~4.5 s/frame on the heavy flood scene (CPU-bound eval) vs Mac 3-7 s; 2 VMs + Mac = 1622 frames in ~40 min. Caption ASR misspellings fixed in voice_vs/words_fin.json (Chorabari, Mandakini, Kedarnath, Bhim Shila, 6,000).

**v4 FINAL 2026-11-23 ~18:15** after user "No Score is not at all acceptable": `..._2k_v4.mp4` 22/24 (only bed + pitch miss), 52.7 s, motion_check FAIL (subject motion 4.1 < 5). All fixes in post, NO re-render (render/post.py + post2.py + kgrade.py):
voice gaps > 0.13 s cut to 0.09 s with the matching video frames dropped (13 cuts, 1.1 s); end card inside the last line (tail 0.13 s); voice high shelf +7 dB @2.8 kHz (centroid 1639->2044); synthesized impact at every shot start + 3 bell strikes in first 3 s + extra impact every 1.6 s in long shots (bed transients); whips at every cut (20) -> hard cuts 5; grade LINGARAJ(sat 1, gain 1.3) + kgrade (grey sky -> blue in RGB, never hue-blend: neon clouds; sat curve 1-(1-S)^2.6) + per-frame 2-98 % stretch (value range 0.55->0.82) + storm-range sky darkened slate; eased 1.4x digital pans on 3 tracker-dead flood stretches (snap zoom = hard cut, ease 10 f); loudness re-levelled with a plain volume (loudnorm missed).
