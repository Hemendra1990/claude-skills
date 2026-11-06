---
name: mem-audit
description: Audit RAM on this Mac — what's eating memory, slow Mac or heavy swap, too many Chrome processes, stray Playwright/automation browsers left by Claude sessions. Runs a read-only script, then ranks fixes by memory freed.
---

# mem-audit

## Steps

1. Run `python3 ~/.claude/skills/mem-audit/scripts/mem_audit.py` (read-only, ~1s). `--top N` widens the lists. Done when you have its output — no hand-rolled `ps`/`top` pipelines first.
2. Attribute every entry above ~500 MB in "Per-app totals" to a cause, using the reference below. Done when each big hog has a named cause and a fix.
3. Report a table ranked by MB freed: hog, cause, fix, who acts (user click vs. command). Lead with the one-line answer to what the user asked.
4. Act only on what the user confirms. Ending a process is the user's call: an automation browser belongs to another Claude session's work, and a dev server may hold unsaved state.

## Reading the output

**Memory numbers** are `top` MEM (physical footprint incl. compressed) — what Activity Monitor shows. `ps` RSS reads far lower on macOS; quote the script's numbers.

**System**: pressure shows as tiny "unused", multi-GB "compressor", and swap `used` near `total`. That is the "Mac is slow" signal.

**Browser instances** — one row per browser main process:
- `owner: YOU` — the user's own browser. Many processes is normal: one per tab/site, extension, GPU, network, storage. Fix the heaviest renderers, not the count.
- `owner: AUTOMATION via playwright-mcp <- Claude session pid N (cwd …)` — a browser Playwright MCP launched for that Claude session. It stays open until that session exits or calls `browser_close`, even when idle. Name the session by its cwd so the user knows which terminal it is. `THIS SESSION` marks the current one.
- `no Claude ancestor` — orphaned automation browser; its owner is gone, so it is the safest kill.
- Killing an automation browser's main pid (its whole tree exits) loses that session's page state; if that session's next browser call errors, the user restarts the server with `/mcp`.
- Restarting the user's Chrome leaves automation browsers untouched: separate processes, separate `--user-data-dir`. Restart through `chrome://restart` or Cmd+Q in the user's own window; AppleScript `quit` targets the app by bundle and may hit every instance.

**Chrome settings**: `UPDATE PENDING` means the installed version differs from the running one — `chrome://restart` applies it, restores tabs, and frees long-uptime bloat. Two open profiles each run their own extensions and workers.

**Dev servers** (`next-server`, `vite`, `node` with a cwd): long-running dev servers grow; restarting frees it all. A `--max-old-space-size` on the parent is the ceiling it may grow to.

**`com.apple.Virtualization.VirtualMachine`**: Linux VM behind Docker Desktop / OrbStack / Lima. Its size is the VM's memory limit — lower it in that app's Resources settings, or quit the app.

## Chrome fixes the user performs

Chrome settings are only changeable from the UI while it runs (it rewrites `Preferences` on exit), so hand the user these:

- **Shift+Esc** — Chrome Task Manager; sort by Memory to name the heavy tab behind a renderer pid.
- **`chrome://discards`** — "Urgent discard" frees an idle tab's memory and keeps the tab.
- **`chrome://settings/performance`** — Memory Saver on, savings level Maximum.
- **`chrome://extensions`** — remove what is unused; each background extension costs a process.

Future Playwright browsers run lighter with `--headless` in the Playwright MCP args. The plugin's `.mcp.json` lives in the plugin cache and resets on update, so the durable place is a user-level MCP entry.
