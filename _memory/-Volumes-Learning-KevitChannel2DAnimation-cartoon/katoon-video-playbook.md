---
name: katoon-video-playbook
description: "Skill katoon-video-playbook (2026-11-21): Claude's video method + all user rules + rejection catalogue, written for Antigravity; GEMINI.md points to it; keep it updated with new user rules"
metadata:
  type: reference
---

User 2026-11-21: Antigravity videos "not as good as you are creating"; asked for a skill telling Antigravity how Claude makes
videos, to share token load (they mostly use zackd-3d-shorts + cartoon-3d skills there).

- Skill: `~/.claude/skills/katoon-video-playbook/` (SKILL.md, references/rejections.md, independent-review.md,
  report-template.md, scripts/agy_new.sh, antigravity-kickoff.txt). Synced to `~/.gemini/config/skills` with
  `python3 ~/.gemini/config/sync_claude_skills.py`. `~/.gemini/GEMINI.md` (was empty) now tells Antigravity to read it for any video work.
- Evidence it was built on: Antigravity's Horn OK short scored 22/24 but frames broke rules (no face at frame 0, "?" sticker
  bubbles, close-ups of nothing, 1080p only, no REPORT.md). Gap = skipped look-and-fix loop + no memory, not missing skills.
- agy_new.sh (agentapi new-conversation from hub_*.json) tested only on the "not running" path; Antigravity was closed.

**How to apply:** when the user gives a new rule or rejects a video, add it to the playbook's rejections.md / SKILL.md as well as
memory, then re-run the sync script. Not committed to the claude-skills repo yet. Related: [[antigravity-delegation]], [[hornok-short]].
