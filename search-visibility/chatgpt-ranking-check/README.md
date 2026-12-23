# chatgpt-ranking-check

Audits a website for whether ChatGPT and other AI search tools and agents can find, read and cite it, then writes a scorecard and a prioritized fix list with the exact code for each fix.

## Use it when

- You want to know why ChatGPT does not mention your business.
- You want a page checked against what ChatGPT's leaked ranking data rewarded: freshness, the first 200 words, chunking, duplicate URLs and proof pages.
- You want an AI search and agent-readiness audit: robots.txt rules for AI bots, llms.txt, schema, WebMCP and crawler access.

## What you get

A self-contained HTML dashboard (or the same content in chat if files cannot be created) with:

- A one-sentence verdict and the single biggest reason ChatGPT would skip the site.
- **What ChatGPT sees**: the first 200 words of the main page's plain-text view, quoted exactly.
- A scorecard of 17 checks, each Pass, Partial, Fail, Unverified, Not run or Optional, with the evidence (URL, status code, quoted text) and whether it was run or inferred.
- Fix now, Fix soon and Optional lists, with the snippet for each Fix now item: rewritten opening sentences, a visible date line, JSON-LD with `dateModified`, a canonical tag, robots.txt lines.

## What it checks

**A. Leak checks, per page** (home page, one money page, one article): visible date, matching `dateModified`, a real refresh within 30 days, the answer in the first 200 words, headings every 150 to 200 words, real HTML tables, one clean URL, proof pages, and content that loads without JavaScript.

**B. Agent checks, site level**: AI crawler access by user agent (a 403 while robots.txt allows the bot means a CDN or firewall block), robots.txt rules, sitemap, llms.txt, schema per template, an agent-readiness scan, Lighthouse agentic browsing, and WebMCP.

The A checks come from one researcher's reading of ChatGPT debug data that leaked in fall 2026 (Metehan Yesilyurt, TechSEOConnect 2026). The skill builds on the patterns, not the exact numbers, and never presents them as confirmed by OpenAI.

## Requirements

- A web fetch or browsing tool that can read raw HTML. That is all the skill needs; it works in any tool.
- Optional, Claude Code only: Python 3 for the two helper scripts (standard library; `html2text` is used if installed), `curl` for the URL variant tests, and Node.js for the Lighthouse check.

## Install

The skill is the folder. Copy the whole `chatgpt-ranking-check/` folder, with `SKILL.md` at its top level and `scripts/` beside it, to one of these places.

**Claude Code, for you on every project**

macOS and Linux:

```bash
git clone https://github.com/dfrho/skills.git
mkdir -p ~/.claude/skills
cp -R skills/search-visibility/chatgpt-ranking-check ~/.claude/skills/
```

Windows (PowerShell):

```powershell
git clone https://github.com/dfrho/skills.git
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills"
Copy-Item -Recurse skills\search-visibility\chatgpt-ranking-check "$env:USERPROFILE\.claude\skills\"
```

The `.claude` folder is hidden. To open it, run `open ~/.claude/skills` on macOS (or press Cmd+Shift+. in Finder), `xdg-open ~/.claude/skills` on Linux, or `explorer "$env:USERPROFILE\.claude\skills"` on Windows (or turn on View, Show, Hidden items in File Explorer).

**Claude Code, for one project, shared with your team through git**

From the project's root folder:

```bash
mkdir -p .claude/skills
cp -R /path/to/skills/search-visibility/chatgpt-ranking-check .claude/skills/
git add .claude/skills/chatgpt-ranking-check
```

**Check it worked**

The file should sit at `.claude/skills/chatgpt-ranking-check/SKILL.md`, not one folder deeper. Start a new Claude Code session, then type `/chatgpt-ranking-check` or ask "what skills do you have?"

To try the helper on its own:

```bash
python3 -I ~/.claude/skills/chatgpt-ranking-check/scripts/what_chatgpt_sees.py https://example.com/
```

**Other tools**

- Claude apps: zip the `chatgpt-ranking-check` folder and upload it under Skills in Settings.
- Codex and ChatGPT desktop: copy the folder into `.agents/skills/` in your repository.

## Files

| File | What it is |
| --- | --- |
| `SKILL.md` | The checks, the report shape and the guardrails |
| `references/CHECKLIST.md` | A one-page printable version of the checks for site owners |
| `scripts/what_chatgpt_sees.py` | Optional: prints a page's first 200 words, its chunks with word counts, and quick facts (canonical, JSON-LD types and dates, tables). `--json` for machine output |
| `scripts/render_report.py` | Turns the audit JSON into the HTML dashboard |

## Limits

- The leak numbers came from single samples, and OpenAI tests changes constantly. Nothing here guarantees a citation, and the report never turns findings into a ranking probability.
- It never recommends changing a date without a real content change.
- llms.txt helps agents read a site; it is not a Google ranking factor. WebMCP is an early Chrome origin trial, so its absence is not a failure.

## License

MIT. See [LICENSE](../../LICENSE).
