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
5. **Picks the settings file.** Where the hook goes decides who it runs for:

   | You want the hook... | It goes in | Shared? |
   | --- | --- | --- |
   | On this project, for everyone (the default) | `.claude/settings.json` at the project root | Yes. Commit it, and teammates get it when they pull. |
   | On this project, just for you | `.claude/settings.local.json` at the project root | No. The skill also adds it to `.gitignore`, because a file created outside Claude Code's own settings commands is not ignored on its own. |
   | On every project, just for you | `~/.claude/settings.json` (on Windows, `%USERPROFILE%\.claude\settings.json`) | No. It stays on your machine. |

   If the file already exists, the skill adds the hook beside your other settings instead of replacing them. Hooks from these files add up: a project hook does not turn off a personal one, and both run if they match the same event.
6. **Writes the command**, reading the event JSON with `jq`. Exit code 2 blocks; any other non-zero code does not.
7. **Tests it** with sample input that should trigger and input that should not.

**Example: a hook written into `.claude/settings.json` at the project root**

This one formats every file Claude edits or writes on this project, for everyone on the team:

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          { "type": "command", "command": "f=$(jq -r '.tool_input.file_path') && npx prettier --write --ignore-unknown \"$f\"" }
        ]
      }
    ]
  }
}
```

The same block works in `.claude/settings.local.json` (this project, just you) or `~/.claude/settings.json` (every project, just you). Only the file changes.

**When the hook needs a script**

Short commands go straight into `command`. Longer ones go in a script, and the skill makes it executable with `chmod +x` (on macOS and Linux a script without it fails, and the hook blocks nothing).

- **Project hook:** the script goes in `.claude/hooks/` in the project, for example `.claude/hooks/format.sh`. The settings file points at it through `$CLAUDE_PROJECT_DIR`, the project root where the session started, so the path still works after Claude changes folders:

  ```json
  { "type": "command", "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/format.sh" }
  ```

  For a team hook, commit the script with `.claude/settings.json`. For a just-for-you hook, the skill adds the script to `.gitignore` too.

- **Personal hook for every project:** the script goes in your home folder. The skill uses `~/.claude/hooks/`, a convention of this skill rather than a folder Claude Code requires. It points at the script from `~/.claude/settings.json` with `$HOME`, never `$CLAUDE_PROJECT_DIR`, which would point at whatever project you opened:

  ```json
  { "type": "command", "command": "\"$HOME\"/.claude/hooks/format.sh" }
  ```

Hooks in your personal or local settings files do not run in Claude Code cloud sessions. Use `.claude/settings.json` if the hook has to run there.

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
cp -R skills/promote-to-hook ~/.claude/skills/
```

Windows (PowerShell):

```powershell
git clone https://github.com/dfrho/skills.git
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills"
Copy-Item -Recurse skills\promote-to-hook "$env:USERPROFILE\.claude\skills\"
```

The `.claude` folder is hidden. To open it, run `open ~/.claude/skills` on macOS (or press Cmd+Shift+. in Finder), `xdg-open ~/.claude/skills` on Linux, or `explorer "$env:USERPROFILE\.claude\skills"` on Windows (or turn on View, Show, Hidden items in File Explorer).

**For one project, shared with your team through git**

From the project's root folder:

```bash
mkdir -p .claude/skills
cp -R /path/to/skills/promote-to-hook .claude/skills/
git add .claude/skills/promote-to-hook
```

**Check it worked**

The file should sit at `.claude/skills/promote-to-hook/SKILL.md`, not one folder deeper. Start a new Claude Code session, then type `/promote-to-hook` or ask "what skills do you have?" It also triggers on its own when you say "from now on" about an edit.

After it adds a hook:

1. Type `/hooks`, find the event (for example `PostToolUse`) and select the hook. It shows which file the hook came from: project settings, local settings or user settings. If that is not the file you wanted, move the entry.
2. Make an edit that should trigger it and check the result. The hook takes effect in the session you are in. If `/hooks` does not show it after a few seconds, restart Claude Code.
3. If it still does not show up, start Claude Code from the project's root folder, since that is where it reads `.claude/settings.json`. In a project you just cloned, accept the prompt asking whether you trust the folder, because hooks do not run until you do. If `/hooks` says only managed hooks run, your organization has turned off personal and project hooks.
4. If a script hook fails with "No such file or directory," check the path and the `chmod +x` step.

To remove a hook, delete its entry from the settings file it is in.

## Files

| File | What it is |
| --- | --- |
| `SKILL.md` | The decision steps, event and matcher table, settings file and script location rules, and the test step |

## Limits

- It never adds a hook that deletes files, pushes, deploys or calls an external service unless you asked for exactly that.
- It never weakens or removes an existing hook, and never puts secrets in a hook command.
- A slow `PostToolUse` hook slows every edit, so it keeps commands fast.

## License

MIT. See [LICENSE](../LICENSE).
