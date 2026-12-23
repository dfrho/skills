# github-repo-protect

Protects a GitHub repository's default branch with a ruleset and tidies basic repo settings, all through the `gh` CLI.

## Use it when

- GitHub shows the "Your main branch isn't protected" banner.
- You want to block force pushes or deletion of `main`.
- You want to require pull requests or passing status checks before merging.
- A repo is marked as a template and should not be.
- You are making a repo public and want sensible safety defaults.

## What you get

- A ruleset named `protect-default-branch` that blocks force pushes and deletion of the default branch. It costs nothing day to day: you push and merge as before.
- Stricter rules only if you ask, each with its trade-off explained first.
- A short report: what was already there, what changed, the rules now in force and how to undo it.

The ruleset targets the default branch by reference, not by name, so it keeps working if the branch is renamed.

## How it works

1. **Reads the current state** of the repo: default branch, template flag, visibility, your admin rights, existing rulesets and classic branch protection. If something already protects the branch, it asks before adding more.
2. **Confirms** what it will create, then runs the bundled script. The script creates the ruleset or updates it in place, so it is safe to run again.
3. **Verifies** by reading back the rules in force on the branch.

| Option | Effect | Trade-off |
| --- | --- | --- |
| (none) | Block force pushes and deletion | None in normal use |
| `--require-pr` | Changes must come through a pull request | Direct pushes to the default branch stop working |
| `--approvals N` | With `--require-pr`, require N approvals | A solo owner cannot approve their own PR |
| `--require-check NAME` | A named status check must pass | A wrong name blocks every merge |
| `--name NAME` | Ruleset name | |

You can also run the script yourself:

```bash
bash scripts/protect_default_branch.sh OWNER/REPO
bash scripts/protect_default_branch.sh OWNER/REPO --require-pr --require-check build
```

## Requirements

- The GitHub CLI (`gh`), installed and signed in (`gh auth login`) with admin rights on the repository.
- Bash, for the bundled script.
- A public repository, or a paid plan for private ones. GitHub does not enforce rulesets on private repos on the free plan.

## Install

The skill is the folder. Copy the whole `github-repo-protect/` folder, with `SKILL.md` at its top level and `scripts/` beside it, to one of these places.

**Claude Code, for you on every project**

macOS and Linux:

```bash
git clone https://github.com/dfrho/skills.git
mkdir -p ~/.claude/skills
cp -R skills/security/github-repo-protect ~/.claude/skills/
```

Windows (PowerShell; the script needs Bash, such as Git Bash or WSL):

```powershell
git clone https://github.com/dfrho/skills.git
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills"
Copy-Item -Recurse skills\security\github-repo-protect "$env:USERPROFILE\.claude\skills\"
```

The `.claude` folder is hidden. To open it, run `open ~/.claude/skills` on macOS (or press Cmd+Shift+. in Finder), `xdg-open ~/.claude/skills` on Linux, or `explorer "$env:USERPROFILE\.claude\skills"` on Windows (or turn on View, Show, Hidden items in File Explorer).

**Claude Code, for one project, shared with your team through git**

From the project's root folder:

```bash
mkdir -p .claude/skills
cp -R /path/to/skills/security/github-repo-protect .claude/skills/
git add .claude/skills/github-repo-protect
```

**Check it worked**

The file should sit at `.claude/skills/github-repo-protect/SKILL.md`, not one folder deeper. Start a new Claude Code session, then type `/github-repo-protect` or ask "what skills do you have?" Run `gh auth status` to confirm the CLI is signed in.

**Other tools**

- Codex and ChatGPT desktop: copy the folder into `.agents/skills/` in your repository. The tool must be able to run `gh` and Bash.

## Files

| File | What it is |
| --- | --- |
| `SKILL.md` | The read, confirm, write and verify steps |
| `scripts/protect_default_branch.sh` | Creates or updates the ruleset. Run it with `bash`, so no `chmod` is needed |

## Limits

- It never changes a repo's visibility as a side effect. That only happens if you ask for it by name, and it confirms first.
- To undo, delete the ruleset: `gh api repos/OWNER/REPO/rulesets/ID --method DELETE`. To pause it instead, set its enforcement to disabled in Settings, Rules, Rulesets.

## License

MIT. See [LICENSE](../../LICENSE).
