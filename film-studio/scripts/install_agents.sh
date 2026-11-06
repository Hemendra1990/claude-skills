#!/bin/zsh
# Copies the film crew into ~/.claude/agents. Safe to re-run. A new Claude Code session picks them up.
H=${0:A:h}/../agents; mkdir -p ~/.claude/agents; cp $H/film-*.md ~/.claude/agents/; ls ~/.claude/agents/film-*.md | wc -l
