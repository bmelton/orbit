#!/bin/sh
# Claude Code PreToolUse hook: block commits and pull requests that carry Claude attribution.
# Reads the tool call as JSON on stdin; exit 2 blocks the call and shows the message to Claude.
input=$(cat)
printf '%s' "$input" | grep -qE 'git[^|;&]*[[:space:]]commit|gh[[:space:]]+pr[[:space:]]+(create|edit)' || exit 0
printf '%s' "$input" | grep -qiE 'co-authored-by:[^"]*(claude|anthropic)|generated with \[?claude code|claude-session:|claude\.ai/code/session_' || exit 0
echo "Blocked by this repo's no-attribution rule: remove the Co-Authored-By Claude line, any 'Generated with Claude Code' line and any claude.ai session link from the commit or pull request text, then run it again." >&2
exit 2
