---
name: legally-dead-film
description: Film 8 "This Whole Village Is Legally Dead" - family comedy, first film-studio run, ~/legally-dead-film, code in src/videos/legal, 480p Hindi draft at producer gate 2026-11-06
metadata:
  type: project
---

"This Whole Village Is Legally Dead": family film, not made for kids, Hindi master (user decision 2026-11-05, their audience speaks Hindi), English master dropped, target about 9:13, `vector-3d`, 1920x1080 30 fps. Started 2026-11-05 as the first test of [[film-studio]]. Fiction loosely inspired by Uttar Pradesh records cases; must not borrow the plot of Kaagaz (2021), whose overlap is not yet checked; no real politician, party, caste or religion.

Folder `~/legally-dead-film/` (BRIEF, PACKAGING, STORY, RETENTION_MAP, characters/, thumbnail_draft.jpg). Cast code `src/videos/legal/people.ts` and `LegalSheet.tsx` in the Remotion project `elephants-bees`, with crowd extras m1-m4 and w1-w4 so the village is not clones of named cast.

**Why:** nothing may be staged or rendered until the user clearly approves story and cast together, see [[character-approval-gate]].
**How to apply:** check the gate state before doing any stage 4+ work. User approved story and cast on 2026-11-05 ("approved. Hindi"), so stages 4-10 run without asking until the 480p draft gate. At approval: plan 9:13, 153 shots, 123 lines, Bobby and Mohan cut from screen, Bansi magenta to clear Chacha Chaudhary, ALIVE ink green so nothing reads as blood. Gulab still needs glasses planted for L096 at storyboard. After this film publishes, compare its retention with the 53-59 s baseline.

Motion engine lives in src/videos/legal/film/ (README, tools/qa.mjs): Canvas2D driven by the plan, 55 fps at 1080p, so full re-renders take minutes. Title is ये पूरा गाँव सरकारी मुर्दा है, stamp मुर्दा (मृत and मौत both risk मूत, so L002 was rewritten), ALIVE is ज़िंदा in green ink, captions burned-in Hindi as one global layer. Length 8:43.3 on real Maya takes. 480p draft is the next producer gate. Nobody has heard the voices: ask the producer to check L003, L004, L010, L017, L060, L072 by ear.



State 2026-11-06: 480p Hindi draft at the producer gate, draft/film_480p.mp4, score 15/16. Producer said the Hindi voice does not sound good, asked for English, then said to continue with Hindi for now. Retakes are batched from their ear notes (L012 first). Hindi backup and English conversion notes: LINES_EN and SCREEN_TEXT keys in make_plan.py hold the English; about 150 beat cues name Hindi words, so an English version needs a word map, captions and repainted signs. 1080p waits for a clear yes. See [[film-review-time-limit]].
