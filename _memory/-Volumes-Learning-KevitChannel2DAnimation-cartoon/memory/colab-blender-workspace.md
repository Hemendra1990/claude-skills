---
name: colab-blender-workspace
description: "Colab Pro+ Blender workspace set up 2026-11-13: official colab CLI signed in, skill colab-blender (cb.py), L4 default; measured speeds vs M5; key gotchas"
metadata:
  node_type: memory
  type: project
  originSessionId: 22a0422e-c3f4-4345-8d8a-515dc8f7e203
  modified: 2026-11-13T12:16:27.047Z
---

Set up 2026-11-13 at the user's request ("setup our workspace in google colab for faster generation of the blender assets and minimise the pressure in my local machine ... use claude_in_chrome").

- Account hemendra7011@gmail.com is on Colab **Pro+**, with 987 compute units on 2026-11-13. Google's official `colab` CLI 0.8.0 is installed with `uv tool install google-colab-cli`. The user signed it in themselves (OAuth copy-paste flow, token in the keychain). Chrome was used to check the account. The Colab home page advertised the CLI, the API and an MCP server.
- Skill `~/.claude/skills/colab-blender/` (`scripts/cb.py`): `up` / `push` / `serve` / `py` / `bl` / `sh` / `bg` / `log` / `pull` / `down`. Folders are mirrored at the same absolute paths, and a VM Blender server speaks the bl.py socket protocol, so the Himalaya SDF `make_creature.py ibex` ran unchanged in 39 s with identical geometry.
- Speeds, warm 1080p frame: M5 Cycles 13.6 s and Eevee 3.7 s; **L4** Cycles 8.9 s and Eevee 0.6 s (~1.9 CU/hr, 12 CPU, 53 GB); T4 Cycles 44.9 s, slower than the Mac (~1.15 CU/hr). The L4 is the default.
- Gotchas: register NVIDIA EGL with glvnd, or Eevee runs in software; the `colab exec` client can hang, so use the `__CB_RC__` marker; idle VMs are reclaimed (a T4 within ~25 min) and lose `/content`; transfers run ~2 MB/s; BlenderKit needs the user's key, so it is not set up on the VM.
- Not committed yet: the claude-skills repo has the new skill, a `.gitignore` whitelist entry and five SKILL.md edits uncommitted.

- 2026-11-13 Hawa Mahal short: palace, Pink City town and 10 vehicles built on the L4 (cb.py job). At delivery an L4 `kevit-blender` session
  was listed as active although it had been stopped at the cast gate: always run `colab sessions` at the very end and stop anything left.

**How to apply:** when the user picks Colab ([[blender-host-question]]), read the colab-blender SKILL.md, `cb.py up`, push, run, pull results at once, then `cb.py down`. Related: [[blender-blenderkit-pipeline]], [[himalaya-short]].
- 2026-11-14 Piplantri: `colab exec` calls hung for 10+ min (kernel left BUSY). cb.py now has an exec watchdog, idempotent job start with retry,
  and `colab restart-kernel` after two misses (setsid jobs survive). The user then said "colab is busy... you can try locally": when Colab
  stalls, fall back to the local Blender instead of waiting.
