# Story structure for a 5-10 minute video

A short holds one twist for 60 s. A long video is five or six of those, chained so that leaving always costs the answer to a
question the viewer already cares about. Our own long films lost most viewers inside the first minute (53-59 s average on 10 min),
so the first minute is planned before anything else: read `retention-long-video/references/first_minute.md` in full first.

## Order of work
1. **Packaging first.** Title (curiosity gap, true; "Why ..." and "The X That Y" work best), thumbnail picture, and the
   first 60 seconds of script. The thumbnail's moment must be on screen in the first 15 s.
2. **Chapter outline.** 4-6 chapters of 60-120 s. Each chapter is a mini-short with its own hook line, escalation, turn and payoff,
   and its payoff opens the next chapter's question. Join chapters with BUT or THEREFORE, never AND THEN.
3. **Retention map** (one row per 30 s): what is new, which question is open, the picture change, the sound moment
   (`retention-long-video` SKILL.md, The retention map). A blank cell is where people leave.
4. **Expectation ledger:** for each chapter, what the viewer now expects and what happens instead. A real reversal every 60-90 s.
5. **Script** (`script.txt`), then **plan.json**, then `scripts/plan_check.py plan.json general`.

## The shape (8 minutes as an example; scale the times)
| Time | Job |
|---|---|
| 0-5 s | The absurd picture and the question, word one on frame 0 (same hook rules as the shorts: an odd act or a broken rule, no date) |
| 5-60 s | Who, why it matters, first payoff by 30 s, then a bigger question and a stated reason to stay ("But that wasn't the strange part.") |
| 1-2 min | Chapter 1: the world and its rule, the first escalation |
| 2-4 min | Chapters 2-3: escalations, someone mocks, a number climbs, each chapter ends on a new question |
| 4-5.5 min (50-70 %) | The biggest set piece: physical, loud, the most expensive shots |
| 5.5-7 min | The turn ("You see,"): the mechanism through an everyday analogy, an x-ray or diagram view |
| last 10 % | The payoff that flips the setup, short. No moral, no outro, no "subscribe" |

## Narrator and characters
- The narrator carries the story (one steady companion voice, 90 %+ of speech time is fine).
- Character lines are punctuation: a mock, a boast, a reaction, a catchphrase. Up to about one line in five, each 12 words or fewer.
  They should be the quotable lines: viewers repeat dialogue in comments, rarely narration.
- A line is never there to explain what the picture shows.
- Real people: never invent quotes or actions. Give real people only sourced words (or let them act silently), and give spoken
  jokes to an unreal device (the camel, a talking object) or to generic people the story invents. The description says what is invented.
- A recurring mocker (an animal or object with a deadpan face) across chapters builds a world worth returning to.

## Facts at long length
A long video needs 30-60 facts. Same rules as the shorts (`cartoon-3d-short` step 1): every specific on two independent pages,
single-source details go to "Not used", famous twists checked for legend status. Keep `SCRIPT.md` with facts, sources and the
not-used list, and number the facts so each script line can cite one.

## plan.json (what plan_check.py reads)
```json
{"title": "...", "thumbnail": "...", "duration": 480,
 "chapters": [{"n": 1, "title": "The Hedge", "start": 0, "end": 85, "question": "why guard a bush?", "answer_at": 400, "turn": 60}],
 "shots": [{"t0": 0, "t1": 2.6, "line": "Fourteen thousand men", "picture": "drone rises over rows of saluting guards", "move": "drone rise", "thumb": true}]}
```
Write it from the timed voice (`voice/lines.json`), not from guesses: real takes always run longer than planned.
