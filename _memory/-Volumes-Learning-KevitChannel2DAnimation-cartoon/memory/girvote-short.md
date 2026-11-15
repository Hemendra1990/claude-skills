---
name: girvote-short
description: "Short \"Why India Built a Polling Booth for One Man\" (Banej booth in Gir forest, ten officials, lion critic, 100 % turnout, the disciple who took over); overnight run 2026-11-13, DONE 2K 22/24 (55.5 s)"
metadata:
  type: project
---

Overnight run 2026-11-13 (user asleep, cast gate waived for this run only; 4 builders in parallel, see ~/shorts-night/BRIEF.md). India "Why" format,
Howrah-like: an Indian authority doing an absurd true thing + a lion critic.
Facts: AFP/Al Jazeera 8 May 2024 (team of 10, two-day trip, sole voter, open till evening, predecessor died 2019), PTI/Business Standard 2019
(2 km rule, no mobile signal, forest radio, 6 pm, 100 %), Scroll/Quartz 2019 (temple by a crocodile stream), ETV Bharat 2026 (disciple Haridas).
Said loosely: "hundreds of lions", no booth start year, no distance. Priests shown with no invented words; the old priest once, as a garlanded photo.

Folder ~/gir-voter-short: SCRIPT.md, voice.txt (218 words), voice_vs/ (ca2b8a4d seed 512 speed 0.97; "Geer" and "Baanedge" in the voice text;
voice_eq.wav = treble +4 dB @ 3 kHz, then 4 silent gaps > 130 ms squeezed to 0.10 s with words/lines retimed), gen_timeline.py (caption fixes:
Gear->Gir, Ban Edge->Banej, "Lions are no lions"->"or"), audio/girvote_audio.py ("Ek Vote" Khamaj march; copied from the Gateway pipeline),
characters/sheet0-1, qa/, shots.md, YOUTUBE.md (ChatGPT thumbnail prompt). End card photo: Rohit Sharma (Rohit14400), Commons, CC BY-SA 4.0.
Code elephants-bees src/videos/girvote (cockatoo cast kit + face2 leads + lion/lioness/chital/peacock/EVM/radio/inkpot; world.ts with GLB trees,
shrubs and boulders from public/mountain/kit, bus and jeep from langur kit, huts from mountainfilm kit; story.ts Hermite camera split into shots
at hard cuts), entry src/girvote-entry.tsx, scripts/girvote-stills.mjs (renderStill batch from the prebuilt bundle).

Lessons:
- Score path 18 -> 22/24: grade gamma 1.32 / sat -0.3 / brightness +0.06 / contrast 0.32 fixed brightness (0.49 -> 0.55) and saturation (0.65 -> 0.46);
  a treble shelf fixed voice brightness (1630 -> 1890 Hz); hook hits = percussive smack/thunk/bam/clap at -1.5 to -2 LU in the first 3 s with every
  later loud hit pulled to -4 (1 -> 5 detected); "voice gaps" counts silences > 150 ms in the separated vocal: squeeze them in voice_eq.wav.
- Frame 0 with a third subject: a lion beside two near faces disappears behind them; put it up on a boulder (GLB boulder top = 0.57-0.6 x scale)
  so its head clears the hats, at about 0.8 of the half-width.
- A Hermite spline between two places swings the camera through the scenery: split SHOTS at every place change instead of keying across.
- Cards near a moving camera (roadside herders, cows) need a crowd clear radius of about 9 m.
Related: [[shorts-first-2-seconds]], [[shorts-format-why-india]], [[howrah-bridge-short]], [[spy-pigeon-short]], [[gateway-india-short]].

DONE 2026-11-13 ~02:00 IST: ~/gir-voter-short/Why_India_Built_a_Polling_Booth_for_One_Man_2K.mp4 (1440x2560, 55.5 s, -14.0 LUFS), _phone, _share (19 MB).
Score 22/24 (misses: voice over bed by the audible-music rule, narrator pitch); 5 hard cuts; frame QA clean; flow median 2.19 px (Howrah 1.05).
Opening: frame 0 = presiding officer with the EVM case + constable, faces large, critic lion on a boulder screen right; one held shot to 2 s (0-2 s change 7.2).

Coordinator review fixes (02:25 re-render, still 22/24, QA clean): the 3D capsule/sphere crocodiles were primitive stand-ins -> vector croc puppet (cast.ts `croc`: snout, nostril bump, slit-pupil eye with lid, scutes, teeth, hinged jaw, waterline band; card waterline 40 units above the feet line, placed at y = water - 0.108 m for h 1.3).
Camera lessons: a stream shot must look the way the next subject lies (crocs moved downstream so the turn to the temple is 36 deg, not 180); flat bank planes read as slabs, removed; hillH buried the stream beyond |z| 22, so the valley is kept flat near x 17; a pan that sweeps a look target across a flagpole puts the pole mid-frame (pole moved); the payoff crane had flown through a tree crown (kept inside the clearing).
