#!/usr/bin/env bash
# Fan out one scoped agent per file. Runs on a 3-file sample first; pass --all to run everything.
set -uo pipefail
TASK="${TASK:?set TASK, e.g. 'Migrate {} from CommonJS to ESM'}"
LIST_PROMPT="${LIST_PROMPT:?set LIST_PROMPT, e.g. 'List all TypeScript files that still use require()'}"
ALLOWED="${ALLOWED_TOOLS:-Edit,Bash({test command} {})}"
PARALLEL="${PARALLEL:-8}"
OUT=".claude/guardrails/fanout-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$OUT"

claude -p "$LIST_PROMPT. Respond with only a JSON array of paths." --output-format text > "$OUT/files.json"
if [[ "${1:-}" == "--all" ]]; then files=$(python3 -c "import json;print('\n'.join(json.load(open('$OUT/files.json'))))")
else files=$(python3 -c "import json;print('\n'.join(json.load(open('$OUT/files.json'))[:3]))"); echo "Sample run on 3 files. Review, then re-run with --all."; fi

echo "$files" | xargs -P "$PARALLEL" -I{} sh -c \
  "claude -p \"${TASK//\{\}/{}}. Return exactly OK or FAIL: <reason>.\" --allowedTools \"${ALLOWED//\{\}/{}}\" > \"$OUT/\$(echo {} | tr / _).log\" 2>&1"
grep -l "FAIL" "$OUT"/*.log 2>/dev/null | sed 's/^/needs a human: /'
