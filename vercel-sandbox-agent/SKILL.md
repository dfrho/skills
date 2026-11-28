---
name: "vercel-sandbox-agent"
description: "Run Claude Code or a scripted agent task inside a Vercel Sandbox so unattended work cannot touch local files or credentials. Use when asked to sandbox an agent, run auto mode safely, or set up Vercel Sandbox."
license: MIT
metadata:
  author: dfrho
  version: "1.0"
---

# Vercel Sandbox for coding agents

Goal: agent work runs on a disposable Vercel cloud machine, not the user's laptop. Local files, `.env` files, `~/.ssh` and other credentials stay out of reach. Code reaches production only through the user's existing review gate: agent pushes a branch, Vercel builds a Preview, the user reviews and merges.

## Before you start

1. Confirm the user has a Vercel account, the project is linked (`vercel link`), and the repo is on GitHub.
2. Ask which mode they want if it is not clear:
   - **Interactive**: the user works with Claude Code inside the sandbox (default for first-time setup).
   - **Scripted**: a script creates a sandbox, runs a task with `claude -p`, pushes a branch, and stops.
3. Check the current Vercel Sandbox docs (https://vercel.com/docs/sandbox) before relying on any flag below. The product changes often; if a command fails, look it up rather than guessing.

## Interactive mode

1. Start an agent in a fresh sandbox (Sandbox CLI 4.8.0 or later):
   ```bash
   npx sandbox@latest create claude
   ```
   If the CLI cannot detect team or project, add `--name <name> --scope <team> --project <project>`.
2. Local files are NOT uploaded. Inside the sandbox, clone the repo from GitHub.
3. Work on a new branch. Never push to `main`.
4. Push the branch and tell the user the branch name so they can review the Vercel Preview and merge themselves.

## Scripted mode

1. Install the SDK and pull credentials:
   ```bash
   npm i @vercel/sandbox
   vercel link
   vercel env pull
   ```
2. Create the sandbox from the repo with a git source (`type: 'git'`, `url`, `username: 'x-access-token'`, `password` from an environment variable, `depth: 1`).
3. Set `timeout` explicitly. The default is only 5 minutes; use 30 minutes or more for real agent work.
4. Run setup (`npm install`), then the task, then push a branch.
5. Always call `sandbox.stop()` in a `finally` block.
6. Test the script on one small task before running it at scale.

## Security rules (always apply)

- **Never put long-lived secrets in the sandbox.** Prefer credential brokering: a network policy rule that injects the GitHub token into requests to `*.github.com`, so the token never exists inside the sandbox.
- If brokering is not used, require a fine-grained GitHub token scoped to the single repo, with only contents and pull request permissions.
- **Tighten the network policy.** The default is allow-all. Allow only the domains the task needs (for example GitHub, the npm registry, the model endpoint), or start from deny-all.
- Set `persistent: false` when the user wants truly throwaway runs; persistence is on by default.
- Never print, log or commit tokens. Never disable branch protection.
- The agent never merges. Merging stays with the human reviewer.

## Finish

Report to the user:
- the sandbox name and whether it was stopped
- the branch pushed and a one-line summary of the change
- anything that failed and the exact error
- any default you could not tighten, with the reason

## Known gaps

- Pricing is not covered here; point the user to Vercel's Sandbox pricing page before long sessions.
- Some features (agent CLI shortcut, credential brokering) are recent; confirm against the docs if behavior differs.