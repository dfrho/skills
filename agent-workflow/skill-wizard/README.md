# skill-wizard

Walks a person through writing, testing and publishing a new skill to a team library, one conversational step at a time. Built for people who are not technical: it talks about "a saved workflow" and shows rendered previews instead of raw markdown.

## Use it when

- You want to create, add or write a new skill.
- You want to save a workflow you repeat, or turn a pasted prompt into a skill.
- You want to edit an existing skill and republish it.

## What you get

- A complete `SKILL.md` with frontmatter (name, description with trigger phrases, audience) and sections for Built For, When to Use, Inputs, Instructions, Output Format and an Example.
- A test run of the new skill on a realistic input, revised until you approve the output.
- An eval suite of at least three test cases (typical, sparse and edge case) with a baseline pass rate.
- Library metadata: category, tags, a one-line card description and who it is best for.

## How it works

1. **Capture intent.** Two questions at most: what the skill helps Claude do, and who it is for.
2. **Define it.** Shows the name, audience, trigger, input and output for you to confirm. The trigger matters most, because it decides when the skill activates.
3. **Write the body** and show you the draft.
4. **Validate.** Runs the skill on an invented test input and iterates until you are happy.
5. **Add metadata** for the library.
6. **Build the eval suite.** You describe what a bad output looks like; it turns that into checks, writes the test cases and runs them. A pass rate below 67% blocks publishing by default.
7. **Publish** to the team library.

If you paste a raw prompt, it starts from a pre-filled draft. If you stop midway, the draft is saved to resume later.

## Requirements

- A team skill library with an API for the publish step. **That API is not included in this repo.** The skill refers to a publish endpoint described in `references/api.md`, which is not shipped here.

## Make it yours

Phases 1 to 5 work anywhere. Before relying on Phases 6 and 7, edit `SKILL.md` so publishing goes where your team keeps skills: a shared Git repo, a skills folder on a shared drive, or your own library API. If you have no library, stop after the validated `SKILL.md` and save it to `.claude/skills/<name>/` yourself.

## Install

The skill is the folder. Copy the whole `skill-wizard/` folder, with `SKILL.md` at its top level, to one of these places.

**Claude Code, for you on every project**

macOS and Linux:

```bash
git clone https://github.com/dfrho/skills.git
mkdir -p ~/.claude/skills
cp -R skills/agent-workflow/skill-wizard ~/.claude/skills/
```

Windows (PowerShell):

```powershell
git clone https://github.com/dfrho/skills.git
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills"
Copy-Item -Recurse skills\agent-workflow\skill-wizard "$env:USERPROFILE\.claude\skills\"
```

The `.claude` folder is hidden. To open it, run `open ~/.claude/skills` on macOS (or press Cmd+Shift+. in Finder), `xdg-open ~/.claude/skills` on Linux, or `explorer "$env:USERPROFILE\.claude\skills"` on Windows (or turn on View, Show, Hidden items in File Explorer).

**Claude Code, for one project, shared with your team through git**

From the project's root folder:

```bash
mkdir -p .claude/skills
cp -R /path/to/skills/agent-workflow/skill-wizard .claude/skills/
git add .claude/skills/skill-wizard
```

**Check it worked**

The file should sit at `.claude/skills/skill-wizard/SKILL.md`, not one folder deeper. Start a new Claude Code session, then type `/skill-wizard` or ask "what skills do you have?"

**Other tools**

- Claude apps: zip the `skill-wizard` folder and upload it under Skills in Settings.
- Codex and ChatGPT desktop: copy the folder into `.agents/skills/` in your repository.

## Files

| File | What it is |
| --- | --- |
| `SKILL.md` | The seven phases, the SKILL.md template, the eval suite rules and the quality checklist |

## Limits

- The publish step, saved drafts, automatic eval re-runs and library flags ("No eval suite", "Needs review") all assume a team library service that this repo does not provide.
- Evals check meaning, not exact text, and are scored by the model itself, so treat the pass rate as a guide.

## License

MIT. See [LICENSE](../../LICENSE).
