# synthetic-saas-data

Generates realistic, repeatable fake SaaS customer data for demos, sandboxes and tests, with a story planted in it for the presenter to find.

## Use it when

- You need sample data for a dashboard, CRM, analytics or customer-success demo.
- You need seed data for a sandbox or a test fixture that comes out the same every time.

## What you get

- Five tables as CSV, JSON or both: accounts, users, events, support tickets and NPS responses.
- `summary.json` with counts, churn rate, MRR, plan mix and story results.
- A short written summary that says where to find the story in the demo.

## How it works

1. Settles the product, the story, the size and the output format.
2. Writes a JSON config. Stories include a churn cohort, a feature launch, account expansion and a hero account.
3. Optionally writes ticket and NPS text in the voice of the product's users.
4. Runs a script that builds every row from the config and a fixed seed.
5. Checks the result: no broken references, no activity after churn, and the planted story is visible.

## Requirements

- Python 3 (standard library only) and Bash. The `faker` package is used for names if it is installed.

## Install

The skill is the folder. Copy the whole `synthetic-saas-data/` folder, with `SKILL.md` at its top level, to one of these places.

**Claude Code, for you on every project**

macOS and Linux:

```bash
git clone https://github.com/dfrho/skills.git
mkdir -p ~/.claude/skills
cp -R skills/business-and-demos/synthetic-saas-data ~/.claude/skills/
```

Windows (PowerShell):

```powershell
git clone https://github.com/dfrho/skills.git
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills"
Copy-Item -Recurse skills\business-and-demos\synthetic-saas-data "$env:USERPROFILE\.claude\skills\"
```

**Claude Code, for one project, shared with your team through git**

From the project's root folder:

```bash
mkdir -p .claude/skills
cp -R /path/to/skills/business-and-demos/synthetic-saas-data .claude/skills/
git add .claude/skills/synthetic-saas-data
```

**Check it worked**

The file should sit at `.claude/skills/synthetic-saas-data/SKILL.md`, not one folder deeper. Start a new Claude Code session, then type `/synthetic-saas-data` or ask "what skills do you have?"

**Other tools**

- Claude apps: zip the folder and upload it under Skills in settings.
- Codex and ChatGPT desktop: copy the folder into `.agents/skills/` in your repository. The tool must be able to run Python 3 and Bash.

## Files

| File | What it is |
| --- | --- |
| `SKILL.md` | The instructions Claude follows |
| `scripts/generate_data.py` | Builds the tables from a config |
| `scripts/validate.sh` | Checks the generated data |
| `references/` | Config guide, story patterns and example configs |
| `assets/` | Default config and the summary template |

## Limits

- All data is fictional. Email addresses use the reserved `.example` domain by default.
- The same seed and anchor date give the same data. Without `--anchor-date`, dates follow today's date.
- 300 accounts with 120 days of activity is about 240,000 event rows, which is too many for most spreadsheets.

## License

MIT. See [LICENSE](../../LICENSE).
