#!/bin/bash
# daily-reminder.sh — runs rp due --report and shows a macOS notification.
# Invoked by launchd at 9:00 AM daily.
set -e

DIR="$(cd "$(dirname "$0")" && pwd)"
REPORT_DIR="$DIR/../reports"
TODAY=$(date +%Y-%m-%d)

# Run the due check (with LLM suggestions if ANTHROPIC_API_KEY is set)
"$DIR/rp" due --report --suggest >/dev/null 2>&1 || true

REPORT="$REPORT_DIR/daily-$TODAY.md"

if [ ! -f "$REPORT" ]; then
  exit 0
fi

# Count overdue people from the report (line starting with `[`)
COUNT=$(grep -cE '^\[[SABC]\]' "$REPORT" 2>/dev/null) || COUNT=0

if [ "$COUNT" -eq 0 ]; then
  TITLE="ResourcePool"
  MSG="今天没有人脉到期 ✨"
else
  TITLE="ResourcePool — 今日 $COUNT 人待触达"
  MSG="查看 reports/daily-$TODAY.md"
fi

osascript -e "display notification \"$MSG\" with title \"$TITLE\""
