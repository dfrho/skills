# brand-naming

Runs the naming process professional agencies use for a company, product or service: brief, calibration, territories, generation, blind scoring, then domain and trademark screening, with feedback rounds.

Language models produce names too easily and too uniformly. The value here is constraining before generating, screening after, and showing you only a small, pre-screened set.

## Use it when

- You are naming a new company, product, service or practice.
- You are renaming, or testing a working name against alternatives.
- Earlier rounds of brainstormed names all felt wrong.

## What you get

- An approved written brief before any name appears.
- Rounds of 9 to 15 screened names, each on the same card: pronunciation, meaning type, rationale, three usage lines (email signature, website hero, introduction), domain status and a preliminary trademark grade with evidence links.
- A feedback ledger, so a rejected name or a near-variant never comes back.
- 3 to 5 finalists in `finalists.md` with the full evidence log, ready for an attorney.

Working files live in a `naming/` folder in your project so decisions survive across sessions.

## How it works

1. **Brief.** Short rounds of questions: horizon, audience, the one or two ideas the name carries, personality, hard constraints (exact .com or not), who has a veto. No names until you approve it.
2. **Competitive audit.** 20 to 40 competitor names, tagged, plus a blocklist of saturated patterns and common AI-era stems.
3. **Calibration.** You mark 10 to 12 famous real names in or out of zone, so taste is set before generating.
4. **Territories.** 4 to 6 message and metaphor fields; you keep 3 or 4.
5. **Generation.** Parallel subagents build vocabulary per territory, then generate 300 to 1,000 candidates under construction quotas.
6. **Filter and score.** A mechanical filter in code, then blind scoring against a weighted rubric with real competitor names mixed in.
7. **Screening.** Instant kills, bulk domain checks, a preliminary US trademark knockout per root, then deeper language, business-name and social handle checks for survivors.
8. **Presentation and iteration.** Cards, your verdict and tags per name, a diagnosis of the feedback, then the next round or finalists.

## Requirements

- Web search and web fetch, for the competitive audit and trademark knockout.
- Subagents are used for parallel generation and screening where the tool supports them.
- A domain availability checker helps; bulk checkers usually cap at about 50 domains per call.

## Install

The skill is the folder. Copy the whole `brand-naming/` folder, with `SKILL.md` at its top level, to one of these places.

**Claude Code, for you on every project**

macOS and Linux:

```bash
git clone https://github.com/dfrho/skills.git
mkdir -p ~/.claude/skills
cp -R skills/brand-and-content/brand-naming ~/.claude/skills/
```

Windows (PowerShell):

```powershell
git clone https://github.com/dfrho/skills.git
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills"
Copy-Item -Recurse skills\brand-and-content\brand-naming "$env:USERPROFILE\.claude\skills\"
```

The `.claude` folder is hidden. To open it, run `open ~/.claude/skills` on macOS (or press Cmd+Shift+. in Finder), `xdg-open ~/.claude/skills` on Linux, or `explorer "$env:USERPROFILE\.claude\skills"` on Windows (or turn on View, Show, Hidden items in File Explorer).

**Claude Code, for one project, shared with your team through git**

From the project's root folder:

```bash
mkdir -p .claude/skills
cp -R /path/to/skills/brand-and-content/brand-naming .claude/skills/
git add .claude/skills/brand-naming
```

**Check it worked**

The file should sit at `.claude/skills/brand-naming/SKILL.md`, not one folder deeper. Start a new Claude Code session, then type `/brand-naming` or ask "what skills do you have?"

**Other tools**

- Claude apps: zip the `brand-naming` folder and upload it under Skills in Settings.
- Codex and ChatGPT desktop: copy the folder into `.agents/skills/` in your repository.

## Files

| File | What it is |
| --- | --- |
| `SKILL.md` | The full naming process Claude follows |

## Limits

- The screen is preliminary and is not legal advice. It never calls a name "available" or "clear"; the strongest finding is "no blocking conflicts found in this preliminary screen."
- It cannot see every unregistered user, very recent filings, state registrations it did not check, or an examiner's judgment. Get an attorney search and opinion on your top 1 to 3 names before you file or buy premium domains.
- The trademark knockout is written for US law and USPTO records.

## License

MIT. See [LICENSE](../../LICENSE).
