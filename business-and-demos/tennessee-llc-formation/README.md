# tennessee-llc-formation

Guides someone through forming or registering an LLC in Tennessee: online filing, fees, registered agent, name check, and what to do after approval.

## Use it when

- You are about to file an LLC in Tennessee and want the steps in order.
- You want to know what it costs, now and each year.
- You have an LLC in another state and need to know whether to register in Tennessee.

## What you get

A direct answer to your question, with the filing steps, fees and timelines that apply, then the steps after approval: EIN, state tax registration, business license, operating agreement, bank account and annual report.

## How it works

It looks up current fees and forms on the Tennessee Secretary of State and Department of Revenue sites before quoting figures. If it cannot reach them, it gives the baseline figures in `SKILL.md` and says to confirm them before paying.

## Requirements

- Web search, to check current figures. Without it, the answer may be out of date.

## Install

The skill is the folder. Copy the whole `tennessee-llc-formation/` folder, with `SKILL.md` at its top level, to one of these places.

**Claude Code, for you on every project**

macOS and Linux:

```bash
git clone https://github.com/dfrho/skills.git
mkdir -p ~/.claude/skills
cp -R skills/business-and-demos/tennessee-llc-formation ~/.claude/skills/
```

Windows (PowerShell):

```powershell
git clone https://github.com/dfrho/skills.git
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills"
Copy-Item -Recurse skills\business-and-demos\tennessee-llc-formation "$env:USERPROFILE\.claude\skills\"
```

**Claude Code, for one project, shared with your team through git**

From the project's root folder:

```bash
mkdir -p .claude/skills
cp -R /path/to/skills/business-and-demos/tennessee-llc-formation .claude/skills/
git add .claude/skills/tennessee-llc-formation
```

**Check it worked**

The file should sit at `.claude/skills/tennessee-llc-formation/SKILL.md`, not one folder deeper. Start a new Claude Code session, then type `/tennessee-llc-formation` or ask "what skills do you have?"

**Other tools**

- Claude apps: zip the folder and upload it under Skills in settings.
- Codex and ChatGPT desktop: copy the folder into `.agents/skills/` in your repository.

## Files

| File | What it is |
| --- | --- |
| `SKILL.md` | The instructions Claude follows, with baseline facts and the date they were last checked |

## Limits

- This is general information, not legal or tax advice.
- Fees, forms and processing times change. Confirm them with the state before you file.
- Tennessee only.

## License

MIT. See [LICENSE](../../LICENSE).
