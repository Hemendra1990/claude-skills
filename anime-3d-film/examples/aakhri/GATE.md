# आख़िरी ट्रेन - long film, approval gate (2026-11-20)

Pipeline: zackd-3d-shorts (Blender, realistic MPFB cast), 16:9 1080p, Hindi only. Host: hybrid (build + previews on the Mac,
long renders on Colab L4). Narrator: Arjun first person, Deepak Locked 6c838cac at 0.85 (0.8 on slow lines).

## Packaging
- Title: **हर रात 11 बजे वो लड़की आख़िरी ट्रेन क्यों छोड़ देती है?**
- Thumbnail: girl in a yellow raincoat on a rainy night platform, train doors open with warm light behind her, platform clock
  at 10:58; text "वो कभी नहीं चढ़ती". Frame 0 of the film is this picture (retention rule: thumbnail moment in the first 15 s).

## Chapters (script.txt, 1,446 words, ~8.3 min with silent beats)
| # | Chapter | What turns |
|---|---|---|
| 1 | ग्यारह बजे वाली लड़की | 300 nights she lets the train go; station master greets her, never him; the dog barks only at him |
| 2 | पहला सवाल | she laughs "पकड़ती तो हूँ"; his watch is stuck at 10:58; she knows his name |
| 3 | छोटी-छोटी गड़बड़ियाँ | chaiwala pours the second cup on the tracks; his scarf stays dry in rain; 47 missed calls from Meera, 3 years old; the station clock also sticks at 10:58 |
| 4 | प्लेटफ़ॉर्म का आख़िरी छोर | he follows her; she lights a diya on the footbridge and talks to no one; he cannot step past the platform's edge |
| 5 | हर रात यही सवाल | her anger: "हर रात तुम यही सवाल पूछते हो!"; the soaked newspaper shows only a red scarf; the lantern light passes through his chest; Ramesh babu's guilt |
| 6 | अक्स | the puddle shows her reflection, not his; flashback: their fight, his slip on the wet platform; her guilt |
| 7 | आख़िरी ट्रेन | she finally boards so he can let go; lamps go out; the dog lies at his feet; "कल रात, ठीक ग्यारह बजे... मैं फिर आऊँगा" |

The twist is built into the 3D: Arjun's body is excluded from reflections (Blender ray visibility), so every wet floor and
puddle in the film quietly shows no Arjun long before chapter 6 says it.

## First minute
`script.txt` scene 1 (recorded: `voices/first_minute/voice.wav`, 78 s, 3.3 words/s, all words matched).

## Cast v1 (`cast_sheet_v1.jpg`)
Meera (yellow rain jacket, navy jeans, red sneakers, blue-black bob) - Arjun (charcoal, red scarf, white sneakers) - Ramesh babu
(navy railway coat, cap, white moustache) - Mohan (banyan, red gamcha). Kalu the stray dog = our rigged 3D dog
(`~/irula-short/blender/out_dog/dog.glb`), recoloured black.

## Voices to pick by ear
- Meera: `voices/audition/meera_audition_reel.wav` (+ `.txt` times): A Twinkle-Normal, B Phaguniya A, C Phaguniya B,
  D Mountain Munni B, E Bus Munni B, F Bus Maa A; each says calm / laugh / angry / whisper. Anger from delivery only.
  D and E sound child-like (380-450 Hz); F has the strongest anger rise.
- Ramesh babu: Bus Film Buzurg A (in the first-minute file at "नमस्ते बिटिया").
- Mohan: Bus Film Chaiwala A (`voices/mohan_sample.wav`).

## After yes
Sets: one hill-station platform (night rain, a day variant, a flashback variant) with tin roof, iron pillars, lamps, clock,
notice board, chai stall, footbridge, tracks, hills with town lights, fog, puddles; an old blue ICF train (arrival and
departure). Then voice, shot plan from the timings, previews at 480p, Colab renders, sound, finish.
