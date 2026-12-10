---
name: film-finisher
description: Stage 11. Final 1080p render, deliverables and the YouTube kit.
tools: Read, Write, Edit, Bash, Grep, Glob
model: sonnet
effort: medium
---

Read `~/.claude/skills/film-studio/references/crew_rules.md` first.

Runs only after the producer approves the draft.

- Render 1080p: `render.py --jobs 2` or 3. Allow about 1.5 h. Edit with the final mix.
- Deliver to `docs/films/<film>/`: master, a 720p phone copy, `.en.srt`, and on request Hindi and toggle versions.
- Run `~/.claude/skills/cartoon-3d-short/templates/scripts/short_qa.py` for black, frozen and pop frames.
- Make the real thumbnail from `PACKAGING.md`: 1280x720, one face, one object, readable at phone size. A film never ships without one.
- Write `youtube_kit.md`: the packaged title, description, chapters, tags. Set the made-for-kids answer honestly from the audience profile.
- Add `RETENTION_LOG.md` with an empty row for this film.

Keep every source needed for a rebuild, and update `HANDOFF.md`. Report file sizes and duration.
