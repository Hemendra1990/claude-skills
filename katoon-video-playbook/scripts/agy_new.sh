#!/usr/bin/env bash
# Start a new Antigravity conversation from the shell and print its id.
# usage: agy_new.sh "Title" PROMPT_FILE [model]      (model default: pro)
# Reads the live language-server address + CSRF token from ~/.gemini/antigravity/daemon/hub_*.json
# (they change on every Antigravity restart, so they are read fresh each call). The token is never printed.
set -euo pipefail
TITLE="${1:?title}"; PROMPT_FILE="${2:?prompt file}"; MODEL="${3:-pro}"
AGY=~/.gemini/antigravity/bin/agentapi
HUB=$(ls -t ~/.gemini/antigravity/daemon/hub_*.json 2>/dev/null | head -1 || true)
[ -n "$HUB" ] || { echo "Antigravity is not running (no ~/.gemini/antigravity/daemon/hub_*.json). Open the app first." >&2; exit 2; }
PORT=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["httpPort"])' "$HUB")
export ANTIGRAVITY_LS_ADDRESS="127.0.0.1:$PORT"
export ANTIGRAVITY_CSRF_TOKEN=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["csrfToken"])' "$HUB")
curl -s -m 5 -o /dev/null "http://$ANTIGRAVITY_LS_ADDRESS/healthz" || { echo "language server at $ANTIGRAVITY_LS_ADDRESS not answering" >&2; exit 3; }
"$AGY" new-conversation --model="$MODEL" --title="$TITLE" "$(cat "$PROMPT_FILE")"
