# Independent frame review from inside Antigravity

Why: the builder's own review is anchored on what it meant to draw. In the 2026-11-17 batch the builders' own
checks passed four 22/24 shorts; a fresh reviewer that saw only the frames failed all four (box stand-ins, cards
through vehicles, dark frames, key words without pictures). The user then found nothing new.

## What the reviewer gets (and does not get)
- The frame pack from `beat_frames.py` (full-size frames, `sheet.jpg`, `CHECKLIST.md`), `voice.txt`, and
  `~/.claude/skills/retention-story-short/references/visual_gate.md` + this skill's `references/rejections.md`.
- NOT your opinion, your fix history or "this should pass". Ask it to fail frames, not to approve them.

## Route 1: a second Antigravity conversation (preferred)
`scripts/agy_new.sh` starts a fresh Antigravity conversation through the agentapi CLI and prints its id:

```bash
cat > /tmp/review_prompt.txt <<'EOF'
You are an independent visual reviewer for a YouTube Short. You did not build it.
Frames: /Users/hemendra/<slug>-short/qa/frames/  (open every .jpg at full size)
Narration: /Users/hemendra/<slug>-short/voice.txt
Checklist: /Users/hemendra/.claude/skills/retention-story-short/references/visual_gate.md (A-M)
Known user rejections: /Users/hemendra/.claude/skills/katoon-video-playbook/references/rejections.md
For EVERY frame: write what the line says, what the frame shows, and PASS/FAIL for each of A-M with a reason.
List every defect with time code and a concrete fix. Be strict: the user rejected 22/24 shorts for these faults.
Start the file with exactly these three lines: VERDICT: PASS|FAIL / REVIEWER: independent / BLOCKERS: <number>.
Do not edit any file except: /Users/hemendra/<slug>-short/qa/visual_gate_review.md (write your verdict there).
EOF
bash ~/.claude/skills/katoon-video-playbook/scripts/agy_new.sh "Visual gate <slug>" /tmp/review_prompt.txt
```
Then wait for `qa/visual_gate_review.md` to appear (poll the file every minute or two). Fix every FAIL, re-render
the changed shots, make a new frame pack, and run a NEW reviewer conversation on it (a reviewer that saw round 1
is anchored too).

Status: the script uses the same agentapi route Claude used on 2026-11-21 to start your Horn OK conversation. It
has not yet been run from inside Antigravity itself. If it fails, use route 2 and tell the user.

## Route 2: self-review (fallback)
Do the gate yourself, but in this order so intent does not steer you:
1. For each frame, write the line and the picture it SHOULD show before you open it.
2. Open it at full size, write what it DOES show, then answer A-M.
3. Tell the user plainly: "visual gate: self-review, no independent reviewer".
