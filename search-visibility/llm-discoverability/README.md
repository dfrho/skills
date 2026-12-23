# llm-discoverability

Makes an individual discoverable, and correctly identified, by AI search, LLMs and AI recruiting tools: schema.org `Person` markup, `llms.txt`, JSON Resume, OpenGraph, a LinkedIn audit and, for technical people, a GitHub profile README.

There is no single "candidate" schema. Discoverability comes in layers, some read by crawlers, some by LLMs, some by recruiting platforms, so the skill covers all of them by default.

## Use it when

- You want to show up accurately when someone asks an AI tool about you.
- You are job hunting and want AI recruiting tools to find and rank your profile.
- You want structured data, `llms.txt` or JSON Resume for a personal site or portfolio.
- You want your LinkedIn profile to read well to AI tools.

## What you get

Ready-to-use drafts, filled in from your background:

1. A JSON-LD `Person` block for your site's `<head>`, with `sameAs` links that tie your profiles together.
2. An `llms.txt` file for your domain, under 300 words.
3. A `resume.json` in the JSON Resume format, to host at `/resume.json`.
4. An OpenGraph meta tag block with `og:type` set to `profile`.
5. A line-level LinkedIn audit of your headline, About section, two most recent roles and Skills list, with the headline and About rewritten.
6. A GitHub profile README, for technical candidates only.

It finishes with a checklist of what to deploy and where.

## How it works

1. Classifies you as a generalist (LinkedIn is the main surface) or a technical candidate (GitHub counts alongside LinkedIn). Mentions of code, repos, engineering or solutions engineering roles mark you as technical.
2. Asks for anything missing: name, current role, company, key skills, notable projects or outcomes. It fills drafts from real detail rather than leaving placeholders.
3. Produces all deliverables, or the subset you ask for.

## Requirements

- Your background, or a resume or LinkedIn export to work from.
- To deploy the results: a personal domain or portfolio site where you can edit the `<head>` and host files.

## Install

The skill is the folder. Copy the whole `llm-discoverability/` folder, with `SKILL.md` at its top level, to one of these places.

**Claude Code, for you on every project**

macOS and Linux:

```bash
git clone https://github.com/dfrho/skills.git
mkdir -p ~/.claude/skills
cp -R skills/search-visibility/llm-discoverability ~/.claude/skills/
```

Windows (PowerShell):

```powershell
git clone https://github.com/dfrho/skills.git
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills"
Copy-Item -Recurse skills\search-visibility\llm-discoverability "$env:USERPROFILE\.claude\skills\"
```

The `.claude` folder is hidden. To open it, run `open ~/.claude/skills` on macOS (or press Cmd+Shift+. in Finder), `xdg-open ~/.claude/skills` on Linux, or `explorer "$env:USERPROFILE\.claude\skills"` on Windows (or turn on View, Show, Hidden items in File Explorer).

**Claude Code, for one project, shared with your team through git**

From the project's root folder:

```bash
mkdir -p .claude/skills
cp -R /path/to/skills/search-visibility/llm-discoverability .claude/skills/
git add .claude/skills/llm-discoverability
```

**Check it worked**

The file should sit at `.claude/skills/llm-discoverability/SKILL.md`, not one folder deeper. Start a new Claude Code session, then type `/llm-discoverability` or ask "what skills do you have?"

**Other tools**

- Claude apps: zip the `llm-discoverability` folder and upload it under Skills in Settings.
- Codex and ChatGPT desktop: copy the folder into `.agents/skills/` in your repository.

## Files

| File | What it is |
| --- | --- |
| `SKILL.md` | The six layers, what each deliverable contains, and the deploy checklist |

## Limits

- The skill writes the files; you deploy them and update LinkedIn and GitHub yourself.
- How AI recruiting platforms rank profiles is not public. The advice targets the signals the skill names (consistent identity, `sameAs` links, outcome language, recent updates), not a guaranteed result.

## License

MIT. See [LICENSE](../../LICENSE).
