#!/usr/bin/env bash
input=$(cat)

user=$(whoami)
host=$(hostname -s)
cwd=$(echo "$input" | jq -r '.workspace.current_dir // .cwd // ""')
model=$(echo "$input" | jq -r '.model.display_name // ""')
used=$(echo "$input" | jq -r '.context_window.used_percentage // empty')

# Build directory part: shorten home prefix to ~
home="$HOME"
short_cwd="${cwd/#$home/~}"

# Build context usage indicator
ctx_part=""
if [ -n "$used" ]; then
  ctx_part=" ctx:$(printf '%.0f' "$used")%%"
fi

# Build model part
model_part=""
if [ -n "$model" ]; then
  model_part=" [$model]"
fi

printf "\033[2m%s@%s:%s%s%s\033[0m" "$user" "$host" "$short_cwd" "$model_part" "$ctx_part"
