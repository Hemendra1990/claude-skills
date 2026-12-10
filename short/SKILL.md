---
name: short
description: One-word start for every new YouTube Short. The user types /short with a topic, or with nothing and Claude suggests topics; this skill asks which kind of short to make, then hands off to the right shorts skill (cartoon-3d-short-v2, zackd-3d-shorts, zelva-shorts-3d, inkcel-3d-short, retention-story-short, cartoon-3d-short) with the answers and the model pipeline already filled in, so the user never has to remember skill names or long prompts. Use whenever the user says /short, "make a short", "new short", "a short on X", "give me a short idea", "think of a topic", or asks for a short without naming a skill. Long films use film-studio, cartoon-3d-long or history-doc-long.
---

# /short: start any short from one word

The user remembers only `/short`. Everything else is asked here, in as few rounds as possible, then the chosen shorts skill takes over and asks only what is still open.

## Step 1: Budget mode

Read plan usage (`mcp__ccd_session_mgmt__get_usage` in the desktop app, `/usage` in the CLI). Pick Normal, Tight or Critical with the thresholds in the project `CLAUDE.md` (Budget guard) and say it in one line, e.g. "Usage: weekly 75%, Fable 57%: Normal mode."

## Step 2: Topic

- The user gave a topic: use it as given and go to step 3.
- No topic, or "you pick", "think of a topic", "give me ideas": run
  `python3 ~/.claude/skills/short/scripts/topic_ideas.py`
  It prints unused top picks from the 4000-question sheet (four categories), the state-vs-state candidates from the latest research file, and the shorts already made. Choose the 4 strongest: specific, visual, a surprising answer, one strong picture in the first second, and not already made. Mix categories, and include one state-vs-state rivalry when one is available. Ask with one AskUserQuestion, "Which topic should we make?", each option a short title with a one-line reason in its description. The user can type their own through "Other".

## Step 3: Kind of short

One AskUserQuestion call with two questions. Always ask Q1, even when the request says "Whyalaya" or seems to name a type: the user decides the type, never the request's wording or a brief (user rule 2026-12-05, after a Universe short was built when they wanted characters). Mark the best fit for the topic "(Recommended)" and put it first: a rivalry between two states gives Hybrid, a "how/why does it work" topic gives the single-style explainer, a person's true story gives the hero story.

**Q1 "What kind of short?"**
1. Cartoon state-vs-state: colourful hybrid world, every character style (for "two states fighting over X")
2. Cartoon story or explainer in one character style (Moscow recipe)
3. Universe 3D world, ice-ship style: no human characters (glass creatures and 3D words), the heaviest, about 1.5 h of rendering
4. Another style: realistic 3D, hero story, old inked cartoon, twist story

**Q2 "Answer the setup questions or use defaults?"**
1. Ask me (Recommended): the skill asks look, voice and render choices in one round
2. Use defaults: fastest, no more questions until the cast or preview check

If Q1 is option 4, ask one more question, "Which style?":
1. Realistic 3D explainer, Zack D style (`zackd-3d-shorts`)
2. True hero story, inked flat colour, narrator plus characters (`zelva-shorts-3d`)
3. Old hand-inked cartoon cel (`inkcel-3d-short`)
4. Twist-ending story, Ricks Clips style (`retention-story-short`)
"Other" covers the classic bridge-video style (`cartoon-3d-short`).

## Step 4: Hand off

| Choice | Skill | Type line |
|---|---|---|
| 1 | `cartoon-3d-short-v2` | `Type: Hybrid colourful state-vs-state.` |
| 2 | `cartoon-3d-short-v2` | `Type: Single-style story short.` or `Type: Single-style explainer/mechanism short.`: pick by topic and say which |
| 3 | `cartoon-3d-short-v2` | `Type: Universe 3D world short (Sonnet Ice video style).` |
| 4 | the style's skill | none |

Append the topic to `/Volumes/Learning/KevitChannel2DAnimation/Videos/Shorts/topics_used.txt` as `<YYYY-MM-DD>\t<topic>` so it is not suggested again.

Show the brief in one short block, then call the Skill tool with that skill and the brief as `args`:

```
Topic: <topic>
<Type line, if any>
<If Q2 = defaults: dont ask question>
Already answered through /short: topic and video type. Ask only the remaining opening questions, together in one AskUserQuestion call.
Model pipeline (project CLAUDE.md): research in this session and save it to the facts file; video-writer (Fable) writes the script from it; video-judge (Opus) checks the script before any voice or render, and the final video before upload; build, voice and render in this session on Sonnet. Budget mode: <mode>.
```

From here the chosen skill runs as usual. Do not repeat its steps or its rules here.
