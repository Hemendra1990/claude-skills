---
name: agent-effort-high
description: "User rule 2026-11-21 - spawn subagents with effort \"high\", not xhigh; user is running out of tokens"
metadata:
  node_type: memory
  type: feedback
  originSessionId: d5ec1874-7252-48e9-98c5-b3766456f83f
  modified: 2026-11-21T09:07:11.451Z
---

User 2026-11-21 (Trincomalee short, 5-6 parallel builders): "please update agents to use high effort instead of xhigh as I am running out of token". Also set /effort high as their default.

**Why:** parallel builder agents at xhigh burned ~500-600k tokens each.
**How to apply:** pass `effort: "high"` on every Agent call; fewer agents, lean briefs ("fewest tool calls, report under 15 lines"); do small fixes myself instead of spawning. Running agents cannot be changed mid-run. Related: [[trincomalee-short]].

**Update 2026-12-02 (rasagola short):** user said "please switch the model to Opus Extra High for all the agents". Newer instruction wins: spawn every agent with `model: "opus"` and `effort: "xhigh"` until the user says otherwise. Running agents cannot change model: ask them to stop and write a HANDOFF file (file map, layout, per-shot blocks, traps, open jobs), then launch fresh Opus agents from that file.
