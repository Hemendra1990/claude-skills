---
name: wagon-short
description: "Short \"Why One Train Wagon Took Almost 4 Years to Arrive\" (wagon 107462, Visakhapatnam 2014 -> Basti July 2018, 'sick' wagon parked in another zone); overnight build 2026-11-13, cast gate waived"
metadata:
  node_type: memory
  type: project
  originSessionId: 84ec7f94-af7a-401a-8400-5282a8c1aaa6
  modified: 2026-11-12T20:24:21.214Z
---

Overnight run 2026-11-13 (user asleep, asked for 4 India "Why" shorts like Howrah; brief ~/shorts-night/BRIEF.md). Built by the wagon builder fork.
DONE 03:32 IST (after three coordinator reviews): ~/lost-wagon-short/Why_One_Train_Wagon_Took_Almost_4_Years_to_Arrive_2K.mp4 (52.0 s, 283 MB) + _phone (73 MB) + _share (19 MB). End card: confetti behind the card, photo/credit/headlines clean, caption below.
Score 22/24 on the 2K (misses: voice over bed, narrator pitch; real camera move 38.5 %); short_qa clean; 4 hard cuts.
Motion gate (~/shorts-night/motion.py on the 2K): 31 % of seconds with subject motion < 3, mean 5.16 (gate <= 38 % and >= 5).
Review fixes: modelled BCNA wagon (ribs carrying the side texture via planar UV so stencils read across them, sliding doors with handles and rails, curved roof with end caps, sprung bogies, CBC couplers, brake wheel, end ladder, faded paint + rust streaks, dusty texture swap); BlenderKit GLB trees/palms/shrubs/grass from public/langur/assets/kit via src/videos/wagon/wkit.ts (delayRender until loaded); night yard crew of 8 + 4 track crossers, signals, lamps, a third line of wagons.
Opening: frame 0 = the waiting man face-on (head ~1/4 width) + NOV 2014 calendar + empty siding, held 2 s; checked at 0/0.5/1/1.5/2 s (qa/final/opening_0-2s.jpg). Unpublished.
Story: an invented waiting man in Basti, the real wagon 107462 (PTI + The News Minute, 28 Jul 2018): booked 10 Nov 2014, 1,326 km, normal 42 h 13 min,
arrived 25 Jul 2018 (1,353 days); railway: a "sick" wagon is sent to a yard, found parked at a station under Northern Railway. Payoff: "It was on sick leave."
Facts, not-used list and sources: ~/lost-wagon-short/SCRIPT.md. Narrator ca2b8a4d seed 512 speed 0.95 gap 0.035, 203 words, 52.0 s.

Folder ~/lost-wagon-short (SCRIPT.md, shots.md, YOUTUBE.md, voice_vs/, gen_timeline.py, audio/wagon_audio.py "Platform Number One" D major + D minor waiting theme, qa/).
Code elephants-bees src/videos/wagon (own entry src/wagon-entry.tsx; scripts/wagon-stills.mjs; bundle with scripts/night-bundle.mjs):
wworld.ts (one railway along x: Basti platform with canopy, calendar pillar, parcel office, footbridge, shop street, siding + buffer stop;
river truss bridge; junction sick lines + shed + NORTHERN RAILWAY gate; Visakhapatnam port; rake/loco/hero wagon with dust, weeds, SICK chalk,
thermometer, sneeze puff, nest; ghost wagon; rain, Diwali diyas/bulbs/fireworks), wstory.ts, WagonShort.tsx (HTML badges, zoom bubbles, end card),
WagonSheet.tsx, cast.ts (spy kit + face2 heads via Look.faceKit, railway cast, gflag/letter/letters props).

Lessons:
- faster-whisper 1.2.1 + av 19 breaks on `metadata_errors`: patch av.open before importing WhisperModel; old make_voice copies point at a missing asr-venv.
- Voice brightness needs the 2.6 kHz +3.5 dB EQ (voice_eq.wav): plain voice.wav scored 1529 Hz (miss).
- A white flash on a cut doubles the scorer's cut count (on + off frames). Light switches (monsoon/Diwali) need >= 10-frame ramps.
- Sky-to-sky join (crane up into the sky, open the next place on the sky and tilt down) is not detected as a cut.
- A platform canopy shadows the wagon sides seen from the platform: turn off its castShadow.
- Optical flow median went 0.90 -> 2.12 with a lateral camera slide, but the slide (parallax) dropped "% frames in real camera move" 43 -> 26 on the 2K. A pan (look target swings ±0.1 x distance, period ~85 f, slide only 0.035 x) kept 44.9 % real moves and flow 1.80.
- A crane up from under the platform canopy flies through the roof: route it out over the tracks first. Hide actors within 1.3 m of the lens (now in WagonShort.tsx).
- On a camera looking +z, +x is screen left (again): place props by checking a test still, not by reasoning.
- Geometric ribs in front of a stencilled side chop the letters: give the ribs the side texture with planar UVs.
- Subject motion vs "% frames in real camera move" trade off: big moving subjects (passing trains, a time-lapse crowd, dancers near the lens) make the scorer's RANSAC camera fit fail (< 45 % inliers). Keep a pure pan (no slide) and put subject motion where the camera is not moving; measure both per second (fit-fail share shows where). Moving subjects that helped: an express passing behind him in the hook, watch-checks/pacing/dancing pose tracks, jumping staff, strutting pigeon, walking yard crew, confetti kept 4-7 m from the lens, HTML confetti over the end card.
- ~/shorts-night/motion_last.json is shared by all builders: compute per-second numbers yourself.
- Coordinator rejects faceted cone/blob trees and flat box wagons: model the hero object like its real photo.
Related: [[shorts-first-2-seconds]], [[shorts-format-why-india]], [[spy-pigeon-short]], [[howrah-bridge-short]].
