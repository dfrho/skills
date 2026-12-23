# autonomy-guardrails

Picks how much freedom Claude Code can safely have on a project, then writes the guardrails for that level into the project so they stay in force.

The idea behind it: a higher autonomy level is only worth it when your spec, tests and guardrails can catch what you no longer review line by line.

## Use it when

- You are starting a project, or hardening one, for agentic coding.
- You want to let Claude run unattended (YOLO mode, an overnight loop, parallel agents) and want to know if the project is ready.
- You want a CLAUDE.md that enforces specs, tests and boundaries.
- You want to audit an existing setup, or move it up or down a level.

## What you get

- A recommended level with the reason, and what would unlock the next one.
- Files written into the project and committed with it: hooks in `.claude/hooks/`, `.claude/settings.json`, `.claude/guardrails/config.json`, starter spec files in `docs/spec/` and a guardrails section in `CLAUDE.md`.
- More guardrails at higher levels: tests before every commit and a devcontainer sandbox (Level 3), a loop script with an iteration cap (overnight loop), a read-only reviewer agent (Level 6), a sample-first fan-out script and an example PR review workflow (Level 7).
- Optional third-party skills from a list reviewed when this skill was built, installed only if you pick them.

## The levels

| Level | Name | Who verifies |
| --- | --- | --- |
| 1-2 | Review every line | You, per step |
| 3-5 | YOLO, single agent | Test suite and hooks |
| 3L | Ralph loop | Tests per iteration, in a sandbox |
| 6 | Parallel agents | Reviewer agent and analyzers |
| 7 | Agents running agents | Tests as merge gate, a human at merge |

## How it works

1. Reads the repo first: language, test command (and runs it once), CI, formatter, risky paths such as auth or billing, and tracked secret files.
2. Asks four questions: how you want agents to run, the riskiest code they will touch, how strong the tests are, and how far along the spec is.
3. Recommends the lower of the level you want and the level your tests and risk can support. If your answers contradict the repo, the repo wins, unless you override it knowing the gaps.
4. Shows every file it will create or change and waits for a yes.
5. Writes the files, merging into existing ones rather than overwriting.
6. Tests its own hooks with sample commands and runs your tests before saying it is done.

Run it again later to audit for drift (a hook removed, tests now failing) and to climb or drop one level at a time.

## Requirements

- Claude Code. This skill is written for Claude Code only.
- A git repository.
- Python 3 for the hook scripts (standard library only).
- Node.js and `npx`, only if you choose to install the optional third-party skills.
- Docker or another devcontainer host, only if you want to use the sandbox config it writes at Level 3 and up. The skill writes the config; it does not install anything.

## Install

The skill is the folder. Copy the whole `autonomy-guardrails/` folder, with `SKILL.md` at its top level, to one of these places.

**For you, on every project**

macOS and Linux:

```bash
git clone https://github.com/dfrho/skills.git
mkdir -p ~/.claude/skills
cp -R skills/agent-workflow/autonomy-guardrails ~/.claude/skills/
```

Windows (PowerShell):

```powershell
git clone https://github.com/dfrho/skills.git
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills"
Copy-Item -Recurse skills\agent-workflow\autonomy-guardrails "$env:USERPROFILE\.claude\skills\"
```

The `.claude` folder is hidden. To open it, run `open ~/.claude/skills` on macOS (or press Cmd+Shift+. in Finder), `xdg-open ~/.claude/skills` on Linux, or `explorer "$env:USERPROFILE\.claude\skills"` on Windows (or turn on View, Show, Hidden items in File Explorer).

**For one project, shared with your team through git**

From the project's root folder:

```bash
mkdir -p .claude/skills
cp -R /path/to/skills/agent-workflow/autonomy-guardrails .claude/skills/
git add .claude/skills/autonomy-guardrails
```

**Check it worked**

The file should sit at `.claude/skills/autonomy-guardrails/SKILL.md`, not one folder deeper. Start a new Claude Code session, then type `/autonomy-guardrails` or ask "what skills do you have?"

After the skill writes its hooks, restart Claude Code (or run `/hooks`) so they load.

## Files

| File | What it is |
| --- | --- |
| `SKILL.md` | The instructions Claude follows |
| `assets/` | The file templates it fills in and writes into your project |
| `assets/eval-review.pdf` | Eval results for this skill |

## Limits

- The hooks block commands by matching text patterns. They are a safety net, not a security boundary, which is why the unattended levels also get a sandbox.
- The third-party skill list was reviewed in November 2026 at pinned commits. Anything not on it has not been reviewed.
- The example PR review workflow needs an `ANTHROPIC_API_KEY` repository secret, which you add yourself. It can comment on pull requests but cannot merge.

## License

MIT. See [LICENSE](../../LICENSE).
