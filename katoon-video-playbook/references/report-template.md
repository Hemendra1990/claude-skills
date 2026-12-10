# REPORT.md template (write it in the project folder at the end)

```markdown
# <Title> - build report (<date>, Antigravity)

## Deliverables
- 2K: <abs path> (<duration> s, 1440x2560)
- Phone: <abs path>   Share: <abs path> (<MB>)
- YOUTUBE.md: <abs path>

## Answers from the user
Blender host: <Colab / Mac>; voice engine: <ElevenLabs / VoiceStudio, voice id>; pace: <speed, gap, words/s>; cast approved: <date, user's words>

## Gates (as measured on the final 2K)
- score_short.py: <N>/24, misses: <list with values>
- motion_check.py: <share %> of seconds < 3, mean <x>  -> PASS/FAIL
- blink_scan: <result or "n/a (Remotion render)">
- visual gate: <independent (conversation id) / self-review>, rounds: <n>, last verdict: <PASS / open items>

## Facts
Used (with sources) / dropped (and why)

## What went wrong and how it was fixed
- <fault> -> <cause> -> <fix> (round <n>)

## Open problems
- <anything the user may still notice>

## Lessons for the next build
- <one line each, reusable>
```
