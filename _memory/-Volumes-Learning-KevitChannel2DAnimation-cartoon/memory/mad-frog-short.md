---
name: mad-frog-short
description: "Short \"A mad frog\" (2026-11-08): frog jockey dives at his bullfrog, fair jumps beat the lab's 1.3 m record (Astley 2013); at cast gate"
metadata:
  type: project
---
User prompt 2026-11-08: "/retention-story-short A mad frog". Read as a frog driven wild by fear. Story: invented jockey Buck dives head first behind his bullfrog at a California county-fair frog jump; a tourist with a rental frog mocks; real mechanism = tendon catapult (Astley & Roberts 2012) + frogs jump hardest when they think a predator is coming (Roberts quote); real numbers: 3,124 fair jumps, 58 % beat the lab max 1.3 m, longest 2.2 m (Brown news 16 Oct 2013). Payoff line: "They were just too polite."

Folder ~/mad-frog-short (SCRIPT.md facts + trend evidence, voice.txt 243 words lint clean, characters/ sheets). Code elephants-bees src/videos/jumpfrog (frogs.ts side-view bullfrogs with jointed legs, people.ts, JumpSheet, JumpSprite, JumpWorld lit fairground test; scripts/jump-sheets.mjs, jump-sprites.mjs).
Cast approved 2026-11-08 ("Yes, build it"). Voice locked (64.4 s). Comp JumpShort (world.ts fair + lab x 60, story.ts, JumpShort.tsx), audio/frog_audio.py. DONE 2026-11-08: ~/mad-frog-short/Why_This_Man_Dives_at_His_Own_Frog_2K.mp4 (+ _phone), 64.3 s, -14 LUFS, score 21/24 (misses: moves per 10 s 2.8, voice over bed by BGM rule, pitch).
Gotchas: a quoted line ("Buddy, ...") made VoiceStudio drop the sentence after the quote: remove quote marks. Whisper splits "1.3" into "1" ".3" and "3,000" into "3" ",000": beat phrases need digit alternatives and captions must merge them; swap in the script's words wherever a line's ASR word count matches.

Overlap: another session made ~/pumpkin-frog-short ("The Frog That Forgot How to Land", frog-jump contest on a boardwalk) the same day, not recorded in memory. Keep this one's world visibly different.
Related: [[retention-story-short-skill]], [[character-approval-gate]], [[shorts-crowded-background]].

Scorer lesson: "% frames in real camera move" counts frames shifting >= 2 px per sample on a 270-px copy, so quintic easing parks too long below threshold. Cubic easing + a small look-point sway lifted it 24.9 -> 38.5 %, but merged moves so "moves per 10 s" fell 5.0 -> 2.8: tune both together.
