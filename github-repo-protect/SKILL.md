---
name: github-repo-protect
description: Protect a GitHub repository's default branch and tidy its basic repo settings using the gh CLI. Use this whenever the user sees GitHub's "Your main branch isn't protected" banner, asks to protect main, block force pushes or branch deletion, add a branch protection rule or ruleset, require pull requests or status checks before merging, or wants a repo to stop being a "template" repository (public but not a public template). Also use it when setting up a new or newly public repo and the user asks for sensible safety defaults, even if they don't say "ruleset" or "branch protection".
license: MIT
metadata:
  author: dfrho
  version: "1.0"
---

# GitHub repo protection

Sets up light, low-friction protection on a repository's default branch with a
GitHub ruleset, and covers the related "Template repository" switch. Everything
goes through the `gh` CLI, so it needs `gh` installed and signed in with admin
rights on the repo.

## Principles

- **Look before changing.** Read the current state first. A repo may already
  have a ruleset or classic branch protection, and adding a second overlapping
  one creates confusing duplicates.
- **Default to the light rule.** Blocking force pushes and deletion costs the
  owner nothing day to day: they can still push and merge exactly as before.
  Stricter rules add friction, so offer them and explain the trade-off rather
  than turning them on unasked.
- **These are account settings, so confirm.** Say what will be created and get
  a yes before running any write, unless the user already asked for exactly
  that change. Reads need no confirmation.
- **Verify, then report.** Read the state back after a write and say what is
  now true.

## Step 1: Read the current state

Work out `OWNER/REPO` from the user's message or from
`gh repo view --json nameWithOwner --jq .nameWithOwner` in the checkout.

```bash
gh api repos/OWNER/REPO --jq '{default_branch, is_template, visibility, admin: .permissions.admin}'
gh api repos/OWNER/REPO/rulesets
gh api repos/OWNER/REPO/branches/BRANCH/protection   # 404 "Branch not protected" is the normal empty answer
```

Things this tells you:

- `admin: false` means the signed-in account cannot change these settings. Stop
  and tell the user who needs to do it.
- A ruleset that already targets the default branch: show what it contains and
  ask whether to change it instead of adding another.
- Classic branch protection present (no 404): the branch is already protected
  the older way. Say so; don't stack a ruleset on top without asking.
- A **private** repo on a free plan cannot enforce rulesets. The API answers
  with a 403 mentioning an upgrade. Tell the user the options: make the repo
  public, or upgrade the plan.

## Step 2: Create the ruleset

Use the bundled script. It creates the ruleset, or updates it in place if one
with the same name already exists, so it is safe to run again.

```bash
bash scripts/protect_default_branch.sh OWNER/REPO
```

Options:

| Flag | Effect | Trade-off to tell the user |
|---|---|---|
| (none) | Block force pushes and deletion of the default branch | None in normal use |
| `--require-pr` | Changes must arrive through a pull request (0 approvals needed) | Direct pushes to the default branch stop working |
| `--approvals N` | With `--require-pr`, require N approving reviews | A solo owner cannot approve their own PR, so use 0 unless there are collaborators |
| `--require-check NAME` | Named status check must pass before merging (repeatable) | Only bites on PR merges, so pair it with `--require-pr`; a wrong name blocks every merge |
| `--name NAME` | Ruleset name (default `protect-default-branch`) | |

To find real check names for `--require-check`, read them off a recent commit
instead of guessing:

```bash
gh api repos/OWNER/REPO/commits/BRANCH/check-runs --jq '.check_runs[].name'
gh api repos/OWNER/REPO/commits/BRANCH/status --jq '.statuses[].context'
```

The ruleset targets `~DEFAULT_BRANCH` rather than a branch name, so it keeps
working if the default branch is ever renamed.

## Step 3: Verify

```bash
gh api repos/OWNER/REPO/rulesets --jq '.[] | {id, name, enforcement}'
gh api repos/OWNER/REPO/rules/branches/BRANCH --jq '.[].type'
```

The second command lists the rules actually in force on the branch. Expect
`deletion` and `non_fast_forward`, plus `pull_request` and
`required_status_checks` if those were requested. The "isn't protected" banner
on the repo page disappears on the next page load.

## Template repository switch

A repo marked as a template shows a "Use this template" button. Turning it off
leaves an ordinary repo; visibility, forks, stars, and open PRs are untouched,
and repos already generated from it are unaffected.

```bash
gh repo view OWNER/REPO --json isTemplate,visibility
gh repo edit OWNER/REPO --template=false
```

Changing visibility itself (`gh repo edit --visibility ...`) is a much bigger
step with real consequences, such as losing stars and watchers when going
private. Never do it as a side effect of this skill; only when the user asks
for it by name, and confirm first.

## Undoing

```bash
gh api repos/OWNER/REPO/rulesets --jq '.[] | {id, name}'
gh api repos/OWNER/REPO/rulesets/ID --method DELETE
```

To pause a ruleset without deleting it, set its enforcement to `disabled` in
Settings → Rules → Rulesets.

## Reporting back

Keep it short: what was already there, what was created or changed (ruleset
name and the rules in force), anything skipped and why, and how to undo it.
