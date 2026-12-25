#!/usr/bin/env bash
# SessionStart hook: on a Claude Code cloud machine, install the render tools. Does nothing on your own computer.
[ "${CLAUDE_CODE_REMOTE:-}" = "true" ] || exit 0
cd "$CLAUDE_PROJECT_DIR" || exit 0
if bash scripts/setup.sh > /tmp/media-setup.log 2>&1; then
  tail -1 /tmp/media-setup.log
else
  echo "Render setup failed; see /tmp/media-setup.log (run: npm run setup)"
fi
exit 0
