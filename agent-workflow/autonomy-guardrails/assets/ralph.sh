#!/usr/bin/env bash
# Ralph Wiggum loop with guardrails: a fresh agent per iteration, one task each,
# hard iteration cap, forced reflection on failure, sandbox only.
set -uo pipefail
MAX_ITERATIONS="${MAX_ITERATIONS:-8}"
MODE="${1:-build}"   # build | plan
LOG_DIR=".claude/guardrails/runs/$(date +%Y%m%d-%H%M%S)"

if [[ -z "${GUARDRAILS_SANDBOX:-}" && ! -f /.dockerenv ]]; then
  echo "Refusing to run outside the sandbox. Open the devcontainer first." >&2
  exit 1
fi
mkdir -p "$LOG_DIR"
for ((i = 1; i <= MAX_ITERATIONS; i++)); do
  echo "== iteration $i/$MAX_ITERATIONS ($MODE)"
  prompt="$(cat "scripts/agent/PROMPT_${MODE}.md")"
  if [[ -f "$LOG_DIR/last_failure.log" ]]; then
    prompt="$prompt

The previous iteration failed. Read $LOG_DIR/last_failure.log first. Answer in REFLECTION.md: what failed, and am I repeating the same approach? Change approach or stop with TASK_FAILED."
  fi
  claude -p "$prompt" --dangerously-skip-permissions > "$LOG_DIR/iter_$i.log" 2>&1
  if grep -q "ALL_TASKS_DONE" "$LOG_DIR/iter_$i.log"; then echo "Plan complete."; break; fi
  if grep -q "TASK_FAILED" "$LOG_DIR/iter_$i.log"; then
    cp "$LOG_DIR/iter_$i.log" "$LOG_DIR/last_failure.log"
  else
    rm -f "$LOG_DIR/last_failure.log"
  fi
done
echo "Stopped after $i iteration(s). Review $LOG_DIR and REFLECTION.md."
