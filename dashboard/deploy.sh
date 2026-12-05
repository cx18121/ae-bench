#!/usr/bin/env bash
# Export a fresh AEBench snapshot and deploy it to https://aebench.vercel.app (public production).
#
#   dashboard/deploy.sh               # once
#   dashboard/deploy.sh --every 120   # again and again, 2 minutes after each deploy finishes
#
# Runs on this machine because the data comes from the logged-in `valk` CLI and the run outputs saved under
# run-output/, which Vercel's build servers can't reach. dashboard/pre-push-hook.sh runs it after every push
# to main; see dashboard/README.md for how to install the hook.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"

# dashboard/deploy.sh --every 120: deploy over and over, waiting that many seconds after each one finishes
if [ "${1:-}" = "--every" ]; then
  gap="${2:-120}"
  while true; do
    "$0" || echo "== $(date '+%H:%M:%S') deploy failed (exit $?)"
    echo "== next deploy in ${gap}s"
    sleep "$gap"
  done
fi
LOCK="$ROOT/run-output/.deploy.lock"
mkdir -p "$ROOT/run-output"

# one deploy at a time; a lock left by a killed deploy expires after 30 minutes
find "$LOCK" -maxdepth 0 -mmin +30 -exec rmdir {} \; 2>/dev/null || true
if ! mkdir "$LOCK" 2>/dev/null; then
  echo "Another deploy is running (lock: $LOCK). Skipping this one."
  exit 0
fi
trap 'rmdir "$LOCK" 2>/dev/null || true' EXIT

echo "== $(date '+%Y-%m-%d %H:%M:%S') exporting the snapshot"
cd "$ROOT"
python3 dashboard/export.py

echo "== $(date '+%Y-%m-%d %H:%M:%S') deploying to production"
cd "$ROOT/run-output/aebench"
npx --yes vercel@latest deploy --prod --archive=tgz --yes < /dev/null

echo "== $(date '+%Y-%m-%d %H:%M:%S') done: https://aebench.vercel.app"
