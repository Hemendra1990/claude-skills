# Model pipeline for channel videos

Goal: the best video per unit of plan usage. Spend Fable and Opus on the decisions that compound (story, script, quality gates). Spend Sonnet on volume (research, code, renders, audio, frame loops).

## Who runs what

| Work | Model | Runs in |
|---|---|---|
| Orchestration, research, building, rendering, voice, sound, editing | Sonnet (default `model` in `~/.claude/settings.json`) | main session |
| Story, script, hook, beat plan | Fable | `video-writer` agent; film-studio: `film-story-writer` (Fable) + `film-scriptwriter` (Opus); history-doc-long: `doc-story-architect` (Fable) |
| Script gate and pre-upload gate | Opus | `video-judge` agent; film-studio and history-doc-long use their own reviewers |
| Crew agents (`film-*`, `doc-*`) | set per agent by `model:` and `effort:` in `~/.claude/agents/*.md` | subagents |

Source copies of the crew live in `~/.claude/skills/film-studio/agents/` and `~/.claude/skills/_agents/`; keep `model:`/`effort:` the same in all copies or `install_agents.sh` will undo a change.

## Starting a short

When the user asks for a new short without naming a skill ("make a short", "a short on X", "give me a topic"), start with the `short` skill. It asks the topic and the kind of short, then hands off to the right shorts skill.

## Single-director skills (shorts, cartoon-3d-long, cartoon-3d-film, anime-3d-film, stickman-long)

1. Main session researches and saves facts to the project's facts file.
2. Spawn `video-writer` with the skill's script rules, the facts path, the output path and the skill's script linter, if it has one for this video type (the Universe route has none). It writes the script.
3. Spawn `video-judge` on the script before any voice or render. At most 2 rewrite rounds through `video-writer`, then the producer decides.
4. Build, voice and render in the main session.
5. Spawn `video-judge` once on the finished video before upload.

Skill gates and scorers cover the intermediate renders; do not add judge runs there.

When a skill says to spawn `general-purpose` in place of a missing agent, pass the `model` and `effort` from that agent's frontmatter.

## Budget guard

Before stage 1 of a new video, and before each Fable or Opus spawn, read plan usage (`mcp__ccd_session_mgmt__get_usage` in the desktop app, `/usage` in the CLI). Pick the mode and state it in one line whenever it changes:

- **Normal**: weekly all-models below 85% and weekly Fable below 80%. Use the routing above.
- **Tight**: weekly all-models 85% or more, or weekly Fable 80% or more. Spawn Fable agents with `model: "opus"`. Spawn Opus reviewers with `model: "sonnet"`, except the story, script, retention-doctor, edit and originality reviewers and `video-judge`.
- **Critical**: weekly all-models 95% or more. Spawn every agent with `model: "sonnet"` and `effort: "medium"`, skip optional reviews, and tell the producer which gates were skipped.

## Token hygiene

- Agents write results to files and report back in a few lines with paths; never paste scripts, JSON or logs into the reply.
- Look at video through a contact sheet (at most 12 frames at 480p) first; open full-size frames only where something is flagged.
- One review per stage; do not re-review an unchanged file.
- Read large files by line range or grep, and do not re-read what is already summarized.
- Run long renders in the background and wait for the notice instead of polling.
