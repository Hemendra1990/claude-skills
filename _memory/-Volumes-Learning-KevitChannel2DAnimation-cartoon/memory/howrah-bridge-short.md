---
name: howrah-bridge-short
description: "Short \"Why India's Toughest Bridge Wears Raincoats\" (Howrah Bridge, paan spit vs bombers, pigeon critic), DONE 2K 22/24 on 2026-11-10; published, user reported it "going viral" on YouTube the same day"
metadata:
  node_type: memory
  type: project
  originSessionId: 8f768333-dac9-47f2-9dff-5f5b0bed3224
  modified: 2026-11-10T02:27:42.791Z
---

User prompt 2026-11-10: "/cartoon-3d-short Video on Historical Howrah Bridge, make it funnier, make hookable so that retention will be more".
Cast approved the same day ("yes, build it").
Angle (avoids the "no nuts, no bolts, no pillars" clone pile, 75M/15M/6.4M shorts): hook = engineers dress the bridge in raincoats;
bridge as undefeated tough guy (caisson drop logged as an earthquake, secret night opening 1943 with one tram, bombers never damaged it,
1946 census counted 2,997 cows, 2005 ship stuck and bridge open again in 3 h); "Wait." half the steel hoods gone in four years; turn =
paan spit from 500,000 daily walkers; fix = 86 washable fibreglass covers; payoff "It survived an air force. It nearly lost to an after
dinner snack." Mocker = a pigeon ("Missed." / "next" / "a little bit the pigeon", true: droppings corrode too), gets his own raincoat.
English narration. Nobody real depicted.
Outcome: the user published it and said on 2026-11-10 "the Howrah Bridge Video ... is going viral in Youtube now" (view count not seen by me), then
asked for a follow-up on famous places in Kolkata with a better, more eye-catching look ([[kolkata-places-short]]). My reading: the landmark as a
tough guy, a silly true enemy and the pigeon critic are the parts worth repeating.

Folder ~/howrah-bridge-short: SCRIPT.md (trends, facts with sources, not-used list), shots.md, YOUTUBE.md, voice.txt (253 words),
voice_vs/ (64.24 s, ca2b8a4d seed 512 speed 0.97 gap 0.035), gen_timeline.py, audio/howrah_audio.py (G-major plucked march, 220 cues),
characters/ sheets, qa/, Why_Indias_Toughest_Bridge_Wears_Raincoats_2K.mp4 (+_phone 1080p, +_share 720p 23 MB).
Code elephants-bees src/videos/howrah: cast.ts (hedge costume builder + hardhat, peaked cap, hi-vis vest, chew cheek, porter head-load,
props; quad cow and pigeon), world.ts (cartoon bridge 1/3 scale along x: towers x +-72, truss, 86 hangers with feet, setCoats/setSplats/
setRust, tram, traffic, river, banks, Howrah station; lights day/golden/warm/blackout/dim/dusk/dawn/monsoon), extras.ts (build-era caisson,
rivets + bolt, seismograph room, searchlights, bombers, bombs, splashes, census slate, cargo ship, thickness gauge, rain, billboard crowd
of about 1,100 walkers in 1946 and modern sets, paan stall + paan stages, spit arcs, hose), story.ts (word-keyed KEYS/castAt/worldAt),
HowrahShort.tsx. Comps HowrahShort, HowrahSheet, HowrahWorld. Preview at 0.4 scale renders in about 1 min, 2K in about 12 min at concurrency 3 (527 MB).
Final 2K scored 22/24 (misses: voice over bed by the audible-music rule, narrator pitch); short_qa clean (no black, white or frozen frames), -14.1 LUFS.

Lessons:
- Voice: "Howrah" is read as "Howard"; spell it "How-rah". "paan" is read as "pan"; spell it "pahn" in voice_vs/voice.txt and put the
  real spellings back in gen_timeline.py (FIX map; also rejoins "26 ,000").
- Side on a card: screen right = (-fz, 0, fx) for forward f. Work out lateral offset = dot(rel, right) and depth = dot(rel, f) before
  placing anyone; a portrait frame's half-width is only about 0.29 x depth at fov 54. This would have saved four staging rounds.
- IK `at` x is screen x (left hand needs negative x).
- Hanger feet block the view from the footpath; shoot diagonally along the row or from the roadway.
- A smooth cone cover reads as a traffic cone; a square A-line coat with placket, pockets and buttons reads as a raincoat. Coats that
  slide down the hanger read as "being dressed" better than a scale pop.
- Billboard crowd needs a clear zone that follows the camera (r 7.5 on its footpath) or a walker fills the lens.
- A diagram gauge must be unlit, stacked vertically, and about 0.9 m tall at 3 m; the first one filled the frame.
- Three 8-frame whip pans scored as 7 hard cuts. Orbit the subject until the next target is behind it, then tilt (22/24 after).
- Looking toward a low sun over the water gives a blown white hotspot; put the time-lapse sun behind the camera (preset "warm").
- Hook transients: librosa onsets are normalised to the loudest hit in the film, so hook hits need about -3 LU and an exemption from
  the per-word SFX duck in the first 3 s to register (1 -> 3 hits).
- Night and dim scenes pulled mean brightness to 0.512; brighter blackout/dim presets plus brightness +0.035 and contrast 0.27 passed.

Related: [[retention-story-short-skill]], [[character-approval-gate]], [[shorts-crowded-background]], [[shorts-show-every-line]], [[great-hedge-short]].

Retention (user, YouTube Studio, 2026-11-13): 20 % swiped away at the start, our best measured opening (Sydney 41 %). Its opening is the model: [[shorts-first-2-seconds]].
