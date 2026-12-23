# promote-to-hook

Turns a rule you keep repeating into a Claude Code hook, so it runs every time instead of depending on the model remembering a note in CLAUDE.md.

## Use it when

- You ask for an edit and add "always", "every time", "from now on" or "whenever".
- You correct the same thing a second time: formatting, a file that should not be touched, a test run that was skipped.
- Claude is about to repeat the same manual follow-up after an edit.

## What you get

- Your original edit, done first.
- A proposed hook in two or three lines (event, what the command does, which settings file), installed only after you say yes.
- The hook written into the right settings file, merged with what is already there, and tested before it is called done.
- How to see it (`/hooks`) and how to remove it.

If the rule is a matter of judgment or style rather than something a command can do or check, it offers a CLAUDE.md line instead and stops.

## How it works

1. **Does the edit you asked for.**
2. **Decides hook or CLAUDE.md.** Formatting, linting, blocking a path, running a test: a hook. Naming taste, architecture, tone: CLAUDE.md.
3. **Proposes the hook** and waits for confirmation, because hooks run with your full permissions.
4. **Picks the event**: `PostToolUse` to act after a file changes, `PreToolUse` to block something before it happens, `SessionStart` to load context, `Stop` to run tests when Claude finishes.
5. **Picks the settings file**: `.claude/settings.json` by default (committed, so teammates get it), `.claude/settings.local.json` for just you on this project, `~/.claude/settings.json` for every project.
6. **Writes the command**, reading the event JSON with `jq`. Exit code 2 blocks; any other non-zero code does not.
7. **Tests it** with sample input that should trigger and input that should not.

Example of what it writes:

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          { "type": "command", "command": "jq -r '.tool_input.file_path' | xargs npx prettier --write" }
        ]
      }
    ]
  }
}
```

## Requirements

- Claude Code. Hooks are a Claude Code feature, so this skill is Claude Code only.
- `jq`, which most hook commands use to read their input. The skill checks for it and for any tool the hook calls, and gives you the install command if one is missing.

## Install

The skill is the folder. Copy the whole `promote-to-hook/` folder, with `SKILL.md` at its top level, to one of these places.

**For you, on every project**

macOS and Linux:

```bash
git clone https://github.com/dfrho/skills.git
mkdir -p ~/.claude/skills
cp -R skills/agent-workflow/promote-to-hook ~/.claude/skills/
```

Windows (PowerShell):

```powershell
git clone https://github.com/dfrho/skills.git
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills"
Copy-Item -Recurse skills\agent-workflow\promote-to-hook "$env:USERPROFILE\.claude\skills\"
```

The `.claude` folder is hidden. To open it, run `open ~/.claude/skills` on macOS (or press Cmd+Shift+. in Finder), `xdg-open ~/.claude/skills` on Linux, or `explorer "$env:USERPROFILE\.claude\skills"` on Windows (or turn on View, Show, Hidden items in File Explorer).

**For one project, shared with your team through git**

From the project's root folder:

```bash
mkdir -p .claude/skills
cp -R /path/to/skills/agent-workflow/promote-to-hook .claude/skills/
git add .claude/skills/promote-to-hook
```

**Check it worked**

The file should sit at `.claude/skills/promote-to-hook/SKILL.md`, not one folder deeper. Start a new Claude Code session, then type `/promote-to-hook` or ask "what skills do you have?" It also triggers on its own when you say "from now on" about an edit.

After it adds a hook, type `/hooks` to see it. A new session may be needed for the hook to take effect.

## Files

| File | What it is |
| --- | --- |
| `SKILL.md` | The decision steps, event and matcher table, settings file rules and the test step |

## Limits

- It never adds a hook that deletes files, pushes, deploys or calls an external service unless you asked for exactly that.
- It never weakens or removes an existing hook, and never puts secrets in a hook command.
- A slow `PostToolUse` hook slows every edit, so it keeps commands fast.

## License

MIT. See [LICENSE](../../LICENSE).
