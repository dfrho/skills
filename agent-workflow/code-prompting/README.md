# code-prompting

Writes or tightens prompts, task briefs, CLAUDE.md files and skill instructions for coding agents so they stay short, rich in context and verifiable.

Current Claude models do better with a plain request and good context than with long rule lists. This skill applies that to new prompts and to slimming down old ones.

## Use it when

- You are writing a prompt or task brief for coding work.
- Your CLAUDE.md, a skill or a system prompt has grown long and you want it cut without losing project facts.
- You want "done" defined as checks the agent can actually run.
- You are unsure which effort level a task needs.

## What you get

- **A new prompt** in a fixed shape: the request and why, context the model cannot infer, an example of good output, binary "done when" checks, and an invitation to ask questions first.
- **A simplified instruction file**, plus a short list of what was removed and why. Nothing is overwritten until you approve.
- **An effort level** matched to the task, from low (brainstorming, trivial fixes) to max (hard problems worked end to end).

## How it works

For a new prompt, it states the request plainly, adds the context, attaches an example and turns quality words into yes or no checks ("all existing tests pass", "no new dependencies"). It leaves out role assignments, all-caps emphasis and generic "check your work" lines.

For an existing file, it reads the whole thing and asks of each rule: would Claude do this anyway, is it specific to this project, does it state a goal or micro-manage a step? Defaults and micro-management go. Project facts, hard constraints and goals stay, rewritten as context where possible.

It also covers context hygiene: a fresh session for unrelated work, and a handoff summary when a session runs long.

## The prompt template

```text
[What I want, in one or two sentences, and why.]

Context:
- [files, stack, constraints, prior attempts]

Example of what good looks like:
[paste or path]

Done when:
- [ ] [binary check]
- [ ] [binary check]

Ask me if anything is unclear before starting. Report each done check with evidence.
```

## Requirements

None beyond the agent itself. It is written for Claude Code, and the advice applies to any Claude prompt.

## Install

The skill is the folder. Copy the whole `code-prompting/` folder, with `SKILL.md` at its top level, to one of these places.

**Claude Code, for you on every project**

macOS and Linux:

```bash
git clone https://github.com/dfrho/skills.git
mkdir -p ~/.claude/skills
cp -R skills/agent-workflow/code-prompting ~/.claude/skills/
```

Windows (PowerShell):

```powershell
git clone https://github.com/dfrho/skills.git
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills"
Copy-Item -Recurse skills\agent-workflow\code-prompting "$env:USERPROFILE\.claude\skills\"
```

The `.claude` folder is hidden. To open it, run `open ~/.claude/skills` on macOS (or press Cmd+Shift+. in Finder), `xdg-open ~/.claude/skills` on Linux, or `explorer "$env:USERPROFILE\.claude\skills"` on Windows (or turn on View, Show, Hidden items in File Explorer).

**Claude Code, for one project, shared with your team through git**

From the project's root folder:

```bash
mkdir -p .claude/skills
cp -R /path/to/skills/agent-workflow/code-prompting .claude/skills/
git add .claude/skills/code-prompting
```

**Check it worked**

The file should sit at `.claude/skills/code-prompting/SKILL.md`, not one folder deeper. Start a new Claude Code session, then type `/code-prompting` or ask "what skills do you have?"

## Files

| File | What it is |
| --- | --- |
| `SKILL.md` | The guidance and the prompt template |

## Limits

- Higher effort means Claude makes more assumptions on your behalf, so pair it with sharper done criteria.
- For high-stakes work, have a fresh session critique the result against the same checklist, so the work is not grading itself.

## License

MIT. See [LICENSE](../../LICENSE).
