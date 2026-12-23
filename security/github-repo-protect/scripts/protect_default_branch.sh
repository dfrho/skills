#!/usr/bin/env bash
# Create (or update in place) a ruleset protecting a repo's default branch.
#
# Usage: protect_default_branch.sh OWNER/REPO [--require-pr] [--approvals N]
#                                  [--require-check NAME]... [--name NAME]
#
# Always blocks force pushes and deletion. Needs gh, signed in with admin rights.
set -euo pipefail

usage() {
  sed -n '2,7p' "$0" | sed 's/^# \{0,1\}//'
  exit "${1:-1}"
}

[ $# -ge 1 ] || usage
case "$1" in -h|--help) usage 0 ;; esac

repo="$1"; shift
name="protect-default-branch"
require_pr=0
approvals=0
checks=()

while [ $# -gt 0 ]; do
  case "$1" in
    --require-pr) require_pr=1 ;;
    --approvals) approvals="${2:?--approvals needs a number}"; shift ;;
    --require-check) checks+=("${2:?--require-check needs a name}"); shift ;;
    --name) name="${2:?--name needs a value}"; shift ;;
    -h|--help) usage 0 ;;
    *) echo "Unknown option: $1" >&2; usage ;;
  esac
  shift
done

case "$repo" in */*) ;; *) echo "Repository must be OWNER/REPO, got: $repo" >&2; exit 1 ;; esac
case "$approvals" in ''|*[!0-9]*) echo "--approvals must be a whole number" >&2; exit 1 ;; esac

# JSON-escape a string (backslash and double quote are the only risks in names).
esc() { printf '%s' "$1" | sed 's/\\/\\\\/g; s/"/\\"/g'; }

rules='{"type":"deletion"},{"type":"non_fast_forward"}'

if [ "$require_pr" -eq 1 ]; then
  rules="$rules,{\"type\":\"pull_request\",\"parameters\":{\"required_approving_review_count\":$approvals,\"dismiss_stale_reviews_on_push\":false,\"require_code_owner_review\":false,\"require_last_push_approval\":false,\"required_review_thread_resolution\":false}}"
fi

if [ "${#checks[@]}" -gt 0 ]; then
  list=""
  for c in "${checks[@]}"; do
    list="$list${list:+,}{\"context\":\"$(esc "$c")\"}"
  done
  rules="$rules,{\"type\":\"required_status_checks\",\"parameters\":{\"strict_required_status_checks_policy\":false,\"required_status_checks\":[$list]}}"
fi

body="{\"name\":\"$(esc "$name")\",\"target\":\"branch\",\"enforcement\":\"active\",\"conditions\":{\"ref_name\":{\"include\":[\"~DEFAULT_BRANCH\"],\"exclude\":[]}},\"rules\":[$rules]}"

# Reuse a ruleset of the same name so reruns update instead of duplicating.
existing="$(gh api "repos/$repo/rulesets" --jq ".[] | select(.name == \"$(esc "$name")\") | .id" | head -n 1)"

if [ -n "$existing" ]; then
  echo "Updating ruleset \"$name\" (id $existing) on $repo"
  printf '%s' "$body" | gh api "repos/$repo/rulesets/$existing" --method PUT --input - \
    --jq '{id, name, enforcement, rules: [.rules[].type]}'
else
  echo "Creating ruleset \"$name\" on $repo"
  printf '%s' "$body" | gh api "repos/$repo/rulesets" --method POST --input - \
    --jq '{id, name, enforcement, rules: [.rules[].type]}'
fi
