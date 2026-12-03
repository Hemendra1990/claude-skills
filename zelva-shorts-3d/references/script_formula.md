# Script formula (from five transcripts, observed)

Check every draft with `python3 scripts/zelva_lint.py script.txt --seconds N`. The four references that could be
speaker-tagged pass all hard checks.

## Shape
One true story about one person who does something costly for someone else (or pays a debt of honour), told in the
present tense by a calm narrator, with the people in it speaking a few short lines themselves.

| Part | Where | What it does | How the references do it |
|---|---|---|---|
| Hook | 0-4 s, 10-13 words | A person mid-act in a picture that contradicts itself | walks toward the danger while all others run; stands in fire and refuses to jump; cuts a crying child's arm |
| Stakes | sentence 2, by 8 s | A number that makes it matter | 15 kids, 400 sleepers, a child of eight watching, 10 days or millions die, six years old |
| Ground | 8-20 s | Where, when, who, in three short sentences | place and threat first, then "the man walking in is the ..." with his role, never his name |
| Try and fail | 20-45 % | The obvious fix fails, twice if possible | the door will not close, the lever is stuck; the soldiers laugh at the boy |
| Spoken turn | first line by 26 % in 4 of 5 | A character says the choice out loud | a plea, a refusal, a curse, an order: 2-13 words |
| Cost | 45-75 % | What it does to him, shown on the body | burns, blood on fingers, the line of boys getting shorter |
| Result | 75-88 % | It works, stated in under 8 words | "All 15 kids are safe"; the train stops just before the station |
| Turn | 60-90 % | A second fact that re-weights the first | he had done it before; nobody in the carriages ever knew; millions cheer the name without knowing why |
| Last line | final 3-5 s | Name, number or meaning, then stop | the full name as the last sentence (2 of 5), the award, or one sentence of meaning. No sign-off |

## Rules with their evidence
- **Voice at 0.0 s, picture already moving.** 5 of 5. No title, logo or fade.
- **He, not a name.** The lead is "he", "the boy", "the driver", "the principal". Two videos give the name only in the
  last sentence, two never give it, one uses a nickname from the middle. Why it works (inferred): a name asks the viewer
  to recall; a role lets them picture.
- **Present tense** for everything but the name line and the epilogue. `zelva_lint.py` allows 20 % of sentences to slip.
- **Short sentences:** mean 7-10 words, one picture each. Count-style fragments are common ("Two down, four to go.").
- **2.6-2.8 words per second of runtime**, speech on 82-94 % of the time, almost no pause over 0.6 s. This is slower than
  the 3.1-3.7 some of our other formats use and close to our 1999 pace; ask the pace as usual.
- **Characters speak 2-7 lines, 3-15 % of the words.** The narrator never quotes. Lines are shouted, begged or whispered,
  not explained. Longest observed: 13 words.
- **A time jump phrase** in 5 of 5 ("years earlier", "months earlier", "a year later", "today"). It opens act two or the legacy.
- **Flashback frame** in 2 of 5: open on the worst moment, jump back, return to it near 75-85 %.
- **Numbers recur as a spine:** a countdown of enemies, a shrinking line of boys, "twice".
- **85-105 s, 225-291 words.** Longer than our usual 51-58 s. The cap was lifted on 2026-11-13; say the length in the plan.
- **Titles:** a plain claim plus one emoji: "He [did the costly thing] ...", "How He ...", "Why Millions ...". Our own
  rule still applies: "Why [surprising true story]" and India topics where one fits.

## What to keep from the house rules
- Facts from primary sources, error-hunting check before any voice (`facts-primary-sources`). These are real people:
  every number, age, date and award in the script needs a source line in `research/RESEARCH.md`.
- A real death or a child in danger is the subject of every reference. Show the cost without gore: the references stay
  on faces, hands, silhouettes and aftermath. Keep to that.
- Retention levers, comment trigger and end card follow `retention-story-short` unless the user picks the reference's
  bare ending (no card). Ask once, at the plan.
