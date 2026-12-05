---
name: "promote-to-hook"
description: "Turn a one-off edit rule into a Claude Code hook. Use when the user asks for an edit and says it should happen every time (always, from now on, whenever), or the same manual step keeps recurring."
license: MIT
metadata:
  author: dfrho
  version: "1.0"
---

# Promote a one-off rule to a hook

The user asked for one edit, but the rule behind it should apply to every similar event. A note in CLAUDE.md would only be a suggestion the model can forget. A hook is configuration Claude Code runs every time, so the rule no longer depends on the model remembering.

## When this applies

Trigger on any of these:
- The user says "always", "every time", "from now on", "whenever you edit/write/run X", or "don't ever let...".
- The user corrects the same thing a second time (formatting, a forbidden file, a missed test run).
- You notice you are about to repeat the same manual follow-up step after an edit.

## Step 1: Do the edit first

Complete the user's actual request before anything else. The hook is a follow-up, not a replacement.

## Step 2: Decide hook or CLAUDE.md

| The rule is... | Put it in |
| --- | --- |
| A deterministic action a command can do or check (format, lint, block a path, run a test, snapshot) | A hook |
| Judgment or style guidance (naming taste, architecture preferences, tone) | CLAUDE.md |

If it is guidance, say so in one line, offer a CLAUDE.md addition, and stop here.

## Step 3: Propose the hook and get a yes

Hooks run automatically with the user's full permissions, so never install one silently. Tell the user, in two or three lines:
- what event and matcher you'd use
- what the command does
- which settings file it goes in

Wait for confirmation before writing it.

## Step 4: Choose the event and matcher

| The user wants to... | Event | Typical matcher |
| --- | --- | --- |
| Act on a file after it's changed (format, lint, snapshot) | `PostToolUse` | `Edit\|Write` |
| Stop something before it happens (protected paths, dangerous commands) | `PreToolUse` | `Edit\|Write\|Read` or `Bash` |
| Load context or check the environment at the start | `SessionStart` | empty |
| Run tests or notify when Claude finishes | `Stop` | empty |

Matchers are case-sensitive tool names. Check the hooks reference if the event you need isn't here.

## Step 5: Choose the settings file

- **Default:** `.claude/settings.json` in the repo. It is committed, so teammates and sandboxed agents get it too.
- `.claude/settings.local.json` if the user wants it only for themselves on this project. Claude Code only git-ignores this file automatically when it writes a setting there itself, so if you create it, add `.claude/settings.local.json` to the project's `.gitignore`.
- `~/.claude/settings.json` (on Windows `%USERPROFILE%\.claude\settings.json`) only if the user says it should apply to every project.

Hooks from these files add up rather than override each other, so a project hook does not replace a personal one. Hooks in user and local settings do not run in Claude Code cloud sessions; if the hook must run there, use `.claude/settings.json`.

Never put a hook in CLAUDE.md. If the settings file already exists, read it and add `"hooks"` beside the existing keys, or merge into an existing `"hooks"` block. Do not overwrite other settings.

## Step 6: Write the command

- The hook receives a JSON object on stdin describing the event, including `tool_name` and `tool_input`. Use `jq` to read fields, e.g. `jq -r '.tool_input.file_path'`.
- **Exit codes:** `0` continues. `2` blocks (on `PreToolUse`) and sends stderr back to Claude. Any other code, including `1`, does NOT block. Never use `exit 1` to block.
- One-liners can go directly in `command`. Anything longer goes in a script, made executable with `chmod +x` (without it the hook fails on macOS and Linux and blocks nothing):
  - **Project hook** (`.claude/settings.json` or `.claude/settings.local.json`): put the script under `.claude/hooks/` and reference it as `"$CLAUDE_PROJECT_DIR"/.claude/hooks/<name>.sh`. Hooks run in Claude's current directory, which can change during a session, so never use a relative path. Commit the script with a team hook; add it to `.gitignore` with a local one.
  - **Personal hook** (`~/.claude/settings.json`): put the script under `~/.claude/hooks/` (this skill's convention; Claude Code requires no particular folder) and reference it as `"$HOME"/.claude/hooks/<name>.sh`. Never use `$CLAUDE_PROJECT_DIR` here: it points at whichever project is open.
- Quote file paths taken from the input, since they can contain spaces.
- Keep it fast. A slow `PostToolUse` hook slows every edit.
- Check that the tools the command needs (`jq`, `prettier`, etc.) are installed. If not, tell the user the install command instead of assuming.

Template:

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

## Step 7: Test before declaring success

For scripts, pipe in sample JSON for one case that should trigger and one that shouldn't, and check the exit code:

```bash
echo '{"tool_input":{"file_path":"app/.env"}}' | .claude/hooks/protect-files.sh; echo "Exit: $?"
echo '{"tool_input":{"file_path":"src/app.ts"}}' | .claude/hooks/protect-files.sh; echo "Exit: $?"
```

If the hook would block everything, the pattern is too broad. Fix it before installing.

## Step 8: Hand off

Tell the user:
- the file you changed and the hook you added, in one or two lines
- how to confirm it: type `/hooks` in Claude Code, which lists each hook with the settings file it came from (the menu is read-only; edits go in the JSON). Hook edits apply to the running session; restart Claude Code only if `/hooks` does not show the hook after a few seconds. In a freshly cloned project, hooks run only after the user accepts the folder trust prompt, and Claude Code reads `.claude/settings.json` from the folder it was started in.
- how to remove it: delete that entry from the settings file

## Guardrails

- Never add a hook that deletes files, pushes to remote, deploys, or calls external services unless the user explicitly asked for exactly that.
- Never weaken or remove an existing hook to make your own work easier.
- Never put secrets in a hook command; read them from the environment if needed.
- If you are unsure whether an event name or JSON field still exists, check the Claude Code hooks reference rather than guessing.