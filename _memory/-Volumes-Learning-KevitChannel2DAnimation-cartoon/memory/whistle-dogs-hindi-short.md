---
name: whistle-dogs-hindi-short
description: "Narrator Deepak 6c838cac @0.85. First HINDI retention short (2026-11-07), Galton's walking-stick whistle + lazy Bern dogs, Twinkle-Hindi voice, open-world brief; cast+voice approved 2026-11-07, building"
metadata:
  node_type: memory
  type: project
  originSessionId: 79b684ab-3abe-4fef-94e1-27c043eda679
  modified: 2026-11-07T06:12:21.437Z
---

User brief 2026-11-07: "absolutely fun facts not present in YouTube, Open world 3D environment, Hindi narration, use Twinkle-Hindi voice".

Topic: Galton, *Inquiries into Human Faculty* (1883): whistle in a walking-stick with a rubber bulb, tested at London zoo, cats best, frightened a pony in a field, little dogs turned but at Berne big dogs "lying idly" never did; elderly self-satisfied people indignant. Payoff: Heffner 1983 (exactly 100 years later) found Chihuahua to St Bernard hear about the same; Galton's own caveat "hear but do not heed". 0 YouTube videos on the story; dog-whistle shorts are evergreen (11M-21M). Galton NOT named in voice (eugenics). Facts: ~/hindi-fact-short/SCRIPT.md.

Voice: VoiceStudio Twinkle-Hindi-Normal `dd521a36` (clone, f0 ~221 Hz, stable). At speed 1.12 ASR heard slurring (शहर→शेर); speed 1.0 is clear at ~3.3 w/s. Hindi ASR must use faster-whisper `large-v3-turbo` (small is useless for Hindi) plus lenient Devanagari matching (nukta, anusvara, vowel length, यह/ये) — patched copy in voice_vs/make_voice.py.

2026-11-07 user rejected Twinkle after hearing the full take ("Voice does not look good, use another Hindi Narrator"). Reel of 8 other VoiceStudio Hindi voices (Dev, Captain Arjun, Inspector Deepak, Pintu, Foreman Gopal, Pooja, Bapi, Sabya) in ~/hindi-fact-short/voice_reel; user picked Inspector Deepak. Locked clone `6c838cac` "Shorts Narrator Deepak Locked (HI)" (~148 Hz, stable). Clone reads fast: speed 1.0 = 4.2 w/s slurred, use speed 0.85 (56.2 s, 3.68 w/s). Maya was disliked on film 8. Design voices must be locked into a clone after the pick (speaker re-rolls).

Build (cast+voice approved 2026-11-07): open world in one three.js map (town.ts: zoo x0, wall+cat x19, field x31, Victorian street x63, hill+river x80-86, Bern arcades x92-126 + clock tower + Alps backdrop, 1983 lab x160); story.ts one camera path, 2 flash jumps (lab and back); cast.ts adds a 1400-wide card for the sahab (cane tip clipped on the 800 card) and `beast()` cards fitted to real height. Captions use script words mapped onto ASR timings (gen_timeline.py) so ASR misspellings never show; Kohinoor Devanagari font. Audio audio/whistle_audio.py (G-major strut, E-minor music box at Bern dusk). Gotchas: camera dives must not pass through buildings; golden/dusk light gives long blue card shadows, so actor shadows are off when dusk > 0.3.

DONE 2026-11-07: ~/hindi-fact-short/Bern_Ke_Aalsi_Kutte_2K.mp4 (56.5 s, 21/24; misses voice-over-bed by design, Deepak pitch/brightness), phone copy 24 MB, YOUTUBE.md. Camera-move share needed drift scaled by distance (tr = dist*0.1), damped on shots closer than 2.6 m so readable props stay in frame.

English version 2026-11-07 (user: Hindi not reaching): ~/hindi-fact-short/en/The_Dogs_Who_Heard_Everything_2K.mp4, 54.7 s, 21/24 (misses: 4 voice gaps > 150 ms, voice over bed by design, pitch). Code src/videos/whistle_en (Root comp WhistleShortEN); en/gen_timeline.py maps English phrases onto the same beat keys (dict order must follow word order), en/audio/whistle_audio.py.

Code: elephants-bees src/videos/whistle (kit.ts, people.ts sahab/buzurg/girl/boy/researcher, beasts.ts lion/cat/pony/terrier/chihuahua/bigdog/bigdogSit with `ear` prick param, WhistleSheet comp). Sheets in ~/hindi-fact-short/characters. Related: [[retention-story-short-skill]], [[character-approval-gate]], [[film-voice-speed]].
