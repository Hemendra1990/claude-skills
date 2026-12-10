# Anti-slop and originality (Gate 7, and every agent's standing rule)

YouTube's YPP "inauthentic content" rule (July 2025) withholds money from mass-produced or repetitive videos. It does not ban AI.
A human reviewer looks at the channel, so every video must read as authored: researched, argued, built and edited by people
who care. Slop is anything a viewer could have got from any other channel with the topic name swapped.

## Hard rules (FAIL the gate)
1. **No stock AI narration phrases.** `originality_check.py` scans for them (delve, tapestry, "in a world where", "little did
   they know", "buckle up", "let's dive in", "stands as a testament", "embark on a journey", "the rest is history",
   "you won't believe", "in conclusion" ...). More than 2 hits = FAIL. Write like a person: concrete nouns, numbers with sources,
   short sentences, one idea each.
2. **No reused narration.** Under 4 % of 8-word shingles shared with any earlier script in `channel_log.json`.
3. **No recycled shots.** Under 3 % of sampled frames near-identical (17x16 dHash, low-detail frames skipped) to any earlier video. Calibrated 2026-11-25: unrelated film 0.6 %, a re-cut of the same footage 4.7 %. Reusing a Blender set is fine only if it
   is re-lit, re-dressed and re-shot from new angles.
4. **Every claim has a source** in FACTS.md, and the description lists primary sources first.
5. **AI disclosure is accurate:** narration voice (ElevenLabs / VoiceStudio), any Flow-generated shot, any generated music/SFX.
   Realistic altered or synthetic footage of real events or people also needs YouTube's "altered or synthetic content" checkbox.
6. **No duplicate topics.** Check `channel_log.json`, the Shorts list and the memory folder before Gate 0 passes.
7. **No fake documents, fake quotes or invented people.** Reconstructions are labelled RECONSTRUCTION.

## Look and feel (the reviewer judges these; WARN, fix before render)
- No AI-image sheen: waxy skin, melted hands, warped text, symmetrical "too perfect" faces, glowing rim on everything.
- No floaty camera with nothing motivating it. Every move has a reason (reveal, follow, compare, emphasise).
- No identical shot rhythm: vary shot length (3-20 s) and shot size (wide / medium / insert / macro / map / archive).
- No wall-to-wall music. Silence and room tone are part of the film.
- No generic thumbnails (yellow arrow + shocked face + red circle). One strong image of OUR render or archive, 2-4 words.
- No clickbait the film does not pay off in the first 90 s and fully by the end.

## Style rotation (respect the reviewer's "repetitive" test)
`channel_log.json` stores each video's style signature: narrator, grade, music source, look. The checker WARNs when the new film
matches the last upload on every axis. Rotate at least one of: grade (night/day, warm/cool), narrator (British/American, male/female),
look (archive-led / CG-led / map-led), title opening ("Why ...", "The ...", "How ...", a statement).

## What makes us not-slop (say it in the description, show it in the film)
- Our own 3D reconstructions and exploded views of the real object, built from plans and photos.
- Primary sources quoted on screen with citations.
- An argument: a question, evidence, a turn, a conclusion. Not a list of facts.
- A fair treatment of the people in it (no cartoon villains), and the uncertainty stated where it exists.
