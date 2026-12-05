#!/bin/sh
# Git pre-push hook: when you push main, redeploy the AEBench snapshot to https://aebench.vercel.app.
# The deploy runs in the background, so the push isn't held up; its log goes to run-output/deploy.log.
#
# Install once from the repo root:
#   ln -sf ../../dashboard/pre-push-hook.sh .git/hooks/pre-push

ZERO=0000000000000000000000000000000000000000
while read -r local_ref local_sha remote_ref remote_sha; do
  if [ "$remote_ref" = "refs/heads/main" ] && [ "$local_sha" != "$ZERO" ]; then
    root="$(git rev-parse --show-toplevel)"
    mkdir -p "$root/run-output"
    nohup "$root/dashboard/deploy.sh" < /dev/null > "$root/run-output/deploy.log" 2>&1 &
    echo "AEBench: deploying to https://aebench.vercel.app in the background (log: run-output/deploy.log)" >&2
    break
  fi
done
exit 0
