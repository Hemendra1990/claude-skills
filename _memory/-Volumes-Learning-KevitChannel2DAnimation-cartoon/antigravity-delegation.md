---
name: antigravity-delegation
description: "How to hand a task to Google Antigravity (agentapi CLI, LS address + CSRF from daemon file, skill sync script); first used for the Horn OK Please short 2026-11-21"
metadata:
  node_type: memory
  type: reference
  originSessionId: 56d39b88-8c30-443e-a9a4-38ffd938e97f
  modified: 2026-11-21T01:42:22.934Z
---

When the user says "delegate to Antigravity", this route worked on 2026-11-21 with Antigravity 2.33.0 installed at /Applications/Antigravity.app:

1. **Sync skills:** `python3 ~/.gemini/config/sync_claude_skills.py`. This is the user's own script. It copies ~/.claude/skills, plugin skills and the film-* agents into `~/.gemini/config/skills` and `agents`. The Antigravity copies were stale since 16 Nov and had no colab-blender.
2. **Write the brief to a file**, e.g. `~/<slug>-short/HANDOFF.md`.
   - Antigravity has no Claude memory, so copy the user rules into the brief and list the memory files to read by absolute path.
   - State which skills to read, the gates, the questions to ask first, and the boundaries.
3. **Start the conversation:**
   - The CLI is `~/.gemini/antigravity/bin/agentapi`, a wrapper for `language_server agentapi`.
   - It needs `ANTIGRAVITY_LS_ADDRESS=127.0.0.1:<httpPort>` and `ANTIGRAVITY_CSRF_TOKEN=<csrfToken>`, both read from `~/.gemini/antigravity/daemon/hub_*.json`. Never print the token.
   - Without them it fails with "ANTIGRAVITY_LS_ADDRESS is not set". Check `curl http://$ADDR/healthz` first.
   - Command: `agentapi new-conversation --model=pro --title="..." "$(cat prompt.txt)"`. It returns a conversationId.
   - Also available: `get-conversation-metadata <id>`, and `send-message <conversationId> <content>`. send-message worked 2026-11-21 for passing corrections or answers into a running conversation.
   - The port and token change whenever Antigravity restarts (it restarted about a minute after the launch). Glob `hub_*.json` fresh before every call.
   - This terminal session has no computer-use tools, so it cannot drive the Antigravity UI. The user asked for that; the answer was to relay through send-message.
   - In briefs, write the ElevenLabs credits command as `~/.cache/retention-short-venv/bin/python .../eleven_tts.py credits`. System python3 has no `elevenlabs` module, and Antigravity failed on it.
4. **Check progress:** the transcript is in `~/.gemini/antigravity/conversations/<id>.db(-wal)`, and `strings` on it shows tool calls. Artifacts go to `~/.gemini/antigravity/brain/<id>/`.
   - The new conversation has no workspace (workspaceUris empty), but it read absolute paths fine.
   - The user answers its questions inside the Antigravity app, not here.

Related: [[hornok-short]], [[four-shorts-2026-11-17]].
