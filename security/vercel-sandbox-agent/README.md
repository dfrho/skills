# vercel-sandbox-agent

Runs Claude Code, or a scripted agent task, inside a disposable Vercel Sandbox, so unattended work cannot touch your local files, `.env` files, SSH keys or other credentials. Code reaches production only through your normal review: the agent pushes a branch, Vercel builds a Preview, and you review and merge.

## Use it when

- You want to sandbox a coding agent.
- You want to run Claude Code in auto mode without risking your laptop.
- You are setting up Vercel Sandbox for agent work.

## What you get

- An agent working on a fresh cloud machine, on a new branch, never on `main`.
- A pushed branch for you to review on its Vercel Preview.
- A report: the sandbox name and whether it was stopped, the branch and a one-line summary of the change, any errors, and any default it could not tighten.

## Two modes

**Interactive** (the default for a first setup). You work with Claude Code inside the sandbox:

```bash
npx sandbox@latest create claude
```

Local files are not uploaded; the agent clones the repo from GitHub inside the sandbox.

**Scripted.** A script uses the `@vercel/sandbox` SDK to create a sandbox from the repo, run setup and a task with `claude -p`, push a branch and stop the sandbox in a `finally` block. It sets the timeout explicitly (the default is 5 minutes; real agent work needs 30 or more) and is tested on one small task before running at scale.

## Security rules it applies

- No long-lived secrets in the sandbox. It prefers credential brokering, where a network policy injects the GitHub token into requests to GitHub so the token never exists inside the sandbox. Otherwise it requires a fine-grained token scoped to the one repo, with only contents and pull request permissions.
- A tightened network policy: only the domains the task needs, instead of the allow-all default.
- `persistent: false` when you want truly throwaway runs.
- Never prints, logs or commits tokens, and never disables branch protection.
- The agent never merges. Merging stays with you.

## Requirements

- A Vercel account, with the project linked (`vercel link`).
- The repository on GitHub.
- Node.js and `npx`. Interactive mode needs Sandbox CLI 4.8.0 or later.
- For scripted mode: `@vercel/sandbox` installed and credentials pulled with `vercel env pull`.

## Install

The skill is the folder. Copy the whole `vercel-sandbox-agent/` folder, with `SKILL.md` at its top level, to one of these places.

**Claude Code, for you on every project**

macOS and Linux:

```bash
git clone https://github.com/dfrho/skills.git
mkdir -p ~/.claude/skills
cp -R skills/security/vercel-sandbox-agent ~/.claude/skills/
```

Windows (PowerShell):

```powershell
git clone https://github.com/dfrho/skills.git
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills"
Copy-Item -Recurse skills\security\vercel-sandbox-agent "$env:USERPROFILE\.claude\skills\"
```

The `.claude` folder is hidden. To open it, run `open ~/.claude/skills` on macOS (or press Cmd+Shift+. in Finder), `xdg-open ~/.claude/skills` on Linux, or `explorer "$env:USERPROFILE\.claude\skills"` on Windows (or turn on View, Show, Hidden items in File Explorer).

**Claude Code, for one project, shared with your team through git**

From the project's root folder:

```bash
mkdir -p .claude/skills
cp -R /path/to/skills/security/vercel-sandbox-agent .claude/skills/
git add .claude/skills/vercel-sandbox-agent
```

**Check it worked**

The file should sit at `.claude/skills/vercel-sandbox-agent/SKILL.md`, not one folder deeper. Start a new Claude Code session, then type `/vercel-sandbox-agent` or ask "what skills do you have?"

**Other tools**

- Codex and ChatGPT desktop: copy the folder into `.agents/skills/` in your repository. The tool must be able to run `npx` and the Vercel CLI.

## Files

| File | What it is |
| --- | --- |
| `SKILL.md` | Both modes, the security rules and the report format |

## Limits

- Pricing is not covered. Check Vercel's Sandbox pricing before long sessions.
- Vercel Sandbox changes often, and some features (the agent CLI shortcut, credential brokering) are recent. The skill checks the [Vercel Sandbox docs](https://vercel.com/docs/sandbox) before relying on a flag.

## License

MIT. See [LICENSE](../../LICENSE).
