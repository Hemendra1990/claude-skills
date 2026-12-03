---
name: yt-agent-skills
description: "Installed 2026-11-17 Jake Schincariol's 11 yt-* skills (MIT) into ~/.claude/skills; measured on our shorts, hookscore/title.py carry no signal and contradict lint_script.py, so they must not gate Katoon shorts"
metadata:
  node_type: memory
  type: project
  originSessionId: 8c5e9b04-ab19-4347-bf9d-6f4182fa1efc
  modified: 2026-11-17T17:51:04.914Z
---

User 2026-11-17 asked to install https://github.com/Jakeschincariol/youtube-agent-skill (commit a2feb21) and check whether it fits cartoon-3d-short / retention-story-short / zackd-3d-shorts. All 11 `yt-*` folders were copied into `~/.claude/skills/`. They are untracked in the claude-skills repo and not committed. The code was read first: plain-stdlib Python, no network calls.

What I measured (scripts in the session scratchpad, not kept):
- hookscore.py on the first spoken sentence of 29 published shorts, against views in the 15 Nov sheet: Spearman -0.21 (first 15 s: +0.19). All 29 scored WEAK (26-38) and 26 were "Unclassified". Howrah (314K) got the lowest score.
- It is built that way: ADDRESS is stuck at 26 when the hook has no "you", and verdict = 0.6*mean + 0.4*min, so a third-person story hook can never reach STRONG (at most 70.4, and STRONG needs 72).
- On titles: hookscore +0.44 overall, but "starts with Why" alone gives +0.54. Inside Why titles it was +0.42 with p 0.045 out of about 20 tests, so that is noise. title.py: about 0.
- yt-script says to end on one CTA, write question hooks and time at 150 wpm. Our lint_script.py makes a CTA and a question hook HARD failures, and our pace is about 3.7 w/s.

**Why:** these are tools for on-camera creators who make videos about YouTube advice. Our shorts are third-person cold opens read by a TTS narrator.
**How to apply:** do not gate shorts on hookscore or title.py. retention-story-short owns the hook and script, and zackd-3d-shorts defers to it (SKILL.md:30). What was worth keeping now lives in retention-story-short (see Outcome below).

Trigger collision risk (why they were removed): yt-script fires on "write my next video" or "hook", and yt-package on "title ideas". Related: [[retention-story-short-skill]], [[katoon-channel-stats]], [[zackd-3d-shorts-skill]].

**Outcome 2026-11-17 (user: "go as per your recommendations ... take a backup first"):** all 11 `yt-*` folders deleted (renaming would not stop auto-triggering; the description drives it). Backup before the change: `~/claude-skills-backups/skills-before-yt-cleanup-20261117-232703.tar.gz` (full ~/.claude/skills incl. .git, restore-tested identical). Ported into retention-story-short: `scripts/retention_curve.py` (Studio CSV, 3 s opening, words.json; fixed the original's bug that reads a short's 0-56 s seconds axis as percent), `scripts/outlier_swipe.py` (reads yt-dlp flat-playlist JSON, channel from top level), MIT `LICENSE-youtube-agent-skill.txt`; SKILL.md step 1 + "After publishing" section; script_craft.md search check. yt-chapters also dropped: cartoon-3d-long uses "chapters" for its own story chapters. Not committed to claude-skills.
