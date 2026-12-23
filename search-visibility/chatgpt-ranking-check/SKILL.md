---
name: chatgpt-ranking-check
description: Use when someone wants to know if ChatGPT (or other AI search and agents) will pick, read and cite their website; asks why ChatGPT doesn't mention their business; wants a page checked against the leaked ChatGPT ranking stack (freshness, first 200 words, chunks, duplicate URLs, proof pages); or wants an AI-search and agent-readiness audit covering robots.txt AI bots, llms.txt, schema, WebMCP and crawler access.
license: MIT
metadata:
  author: dfrho
  version: "1.0"
---

# ChatGPT Ranking Check

Checks one website against two things:

- **A. What ChatGPT rewarded** in its own leaked debug data (how it scores, cuts, reads and cites pages).
- **B. Whether AI agents can get in and read the site** (crawler access, llms.txt, schema, WebMCP).

Then it writes one scorecard and one prioritised fix list with the exact code for each fix.

**Works anywhere.** You (the AI) fetch and read the pages yourself with whatever web or browsing tool you have. The scripts in `scripts/` are optional extras for Claude Code. Never stop because a script can't run.

## Where the A checks come from (say this, don't overstate it)

Metehan Yesilyurt, "The Leaked ChatGPT Ranking Stack", TechSEOConnect 2026 (speakerdeck.com/metehanyesilyurt/techseoconnect-the-leaked-chatgpt-ranking-stack). For about a month in fall 2026 ChatGPT search streamed its own debug data; he read hundreds of dumps across GPT-5.6 and GPT-6. What it showed:

- Scores were a plain sum. In one GPT-6 example: recency 100 + meaning match 12.41 + keyword match 1.44 + 0.03 = 113.88. Recency was about 88%. GPT-6's recency window was 30 days (GPT-5.6: 3,650 days). Only web results got recency points.
- Nothing past about rank 36 reached the prompt; there were 22 to 24 prompt slots.
- Pages were converted to plain text (html2text) and split at headings, lists and tables; median chunk about 178 words.
- Each result got at most about 200 words in the prompt. GPT-6 read about 88 tokens of a 1,523-token page (5.8%).
- One page appeared as 4 URLs (tracking parameters) and 2 took slots; /en and /en-us both got in.
- Later turns ran site: searches on brand domains and fetched pricing pages and docs by name. A filter_serp_by_robots flag means robots.txt decides eligibility before scoring.
- Citation is a separate test after retrieval. Being read does not guarantee being cited.

**Guardrails (always):** each number comes from a single dump and OpenAI A/B tests constantly; build on the patterns, not the exact numbers. Never say "OpenAI confirmed". Never recommend changing a date without changing the content. llms.txt is not a Google ranking factor. WebMCP is a Chrome origin trial, not something agents depend on yet.

## Inputs

A domain. Pick 3 pages yourself if not given: the home page, one money page (service, product or pricing), one article. If the user names a page, that page is the main one.

## A. Leak checks (per page)

Fetch the raw HTML (no JavaScript) of each page. Then build the **plain-text view**: drop scripts, styles, nav, header, footer and cookie bars; keep headings as `#`, list items as `-`, table cells as `|`. That is roughly what ChatGPT's pipeline reads.

| # | Check | Pass test |
|---|---|---|
| A1 | Visible date | A human-readable "Updated" or "Published" date near the top of the main content (not only in the footer). Articles and money pages need one; a home page should show freshness somewhere (latest post, updated pricing). |
| A2 | dateModified | JSON-LD has `dateModified`, and it matches the visible date within a day. |
| A3 | Real refresh | Last real content change within 30 days on key pages. Evidence: dateModified, sitemap `<lastmod>`, newest post date, copyright or price-year text. Flag stale years ("2023 prices"). |
| A4 | First 200 words | Quote the first 200 words of the plain-text view. Pass if they contain: the page's main phrase, a direct answer, the brand, what is offered, who it's for, where (local businesses) and a price or price signal. Fail if they are a slogan, a long intro, a menu, a cookie notice or "contact us for pricing". |
| A5 | Chunking | Headings every 150 to 200 words, no section over about 400 words, no section opening with "This" or "It". List each section with its word count. |
| A6 | Real tables | Comparison or price data sits in real `<table>` markup, not images or div grids. |
| A7 | One clean URL | `<link rel="canonical">` points to the clean URL. Test variants with curl: `?utm_source=x`, `?gclid=x`, trailing slash on and off, `http://`, `www.` vs bare, locale paths. Each should redirect or canonicalise to one URL. Internal links use the clean URL. |
| A8 | Proof pages | These exist, return 200, are not noindexed and are linked: pricing or services with prices, about, reviews or testimonials, contact, at least one comparison or "how it works" page. ChatGPT checks brands on their own site. |
| A9 | Content without JS | The main copy is in the raw HTML. If raw HTML is mostly a script shell, fail. |

## B. Agent-friendly checks (site level)

Same checks as the agent-ready-audit skill. Run each one; mark it **Ran** (with the command or URL and status code) or **Inferred**.

| # | Check | How |
|---|---|---|
| B1 | AI crawler access | Request `/` and `/robots.txt` with each user agent and record the status: `OAI-SearchBot`, `ChatGPT-User`, `GPTBot`, `ClaudeBot`, `Claude-User`, `PerplexityBot`, `Perplexity-User`. Separate search and user-action agents (should get through) from training bots (a business choice). A 403 while robots.txt allows the bot = a firewall or CDN block, not a robots rule. |
| B2 | robots.txt rules | Read robots.txt. Flag any Disallow that hits OAI-SearchBot or ChatGPT-User, or that blocks key paths. Note the sitemap line. |
| B3 | Sitemap | `/sitemap.xml` (or the robots.txt sitemap) exists, lists the key pages, has real `<lastmod>` values. |
| B4 | llms.txt | `/llms.txt`: H1 name, one-line summary, sections of links that resolve (spot-check 5). Helps agents read the site; not a Google ranking factor. |
| B5 | Schema per template | Extract every `application/ld+json` block on the 3 pages. Organization or LocalBusiness once (home) with name, url, telephone, address or areaServed, logo, sameAs. Service or Product on money pages, Article with dates on posts. FAQPage only where the FAQ is visible. Flag self-awarded review stars and invalid JSON. |
| B6 | Agent-readiness scan | If you can make HTTP POST requests: `curl -s -X POST https://isitagentready.com/api/scan -H 'content-type: application/json' -d '{"url":"https://SITE"}'`. Report the level and failing checks. If you can't, mark Not run. |
| B7 | Lighthouse agentic browsing | Claude Code only: `npx -y lighthouse https://SITE --only-categories=agentic-browsing --output=json --output-path=lh.json --chrome-flags="--headless=new" --quiet`. WebMCP audits return null headless: "Not testable", never "fail". Elsewhere: Not run. |
| B8 | WebMCP | Search the source for `toolname`, `tooldescription`, `modelContext.registerTool`. Absent is normal and fine; only flag a tool that points at a broken URL. |

## The report (this shape, every time)

Use the visual report format below for every audit.

1. **Verdict:** one sentence. How many checks pass, and the single biggest reason ChatGPT would skip this site.
2. **What ChatGPT sees:** for the main page, the first 200 words of the plain-text view, quoted exactly in a code block. One line under it: what's missing from those words.
3. **Scorecard:** a table, one row per check: check · Pass / Fail / Partial / Not run · evidence (URL, status code, quoted text or count) · Ran or Inferred.
4. **Fix now:** blocks ChatGPT today (blocked search bots, answer missing from the first 200 words, no date anywhere, duplicate URLs taking slots, proof pages missing or noindexed, content only in JS).
5. **Fix soon:** makes it easier to pick (dateModified, chunking, tables, schema gaps, llms.txt, sitemap lastmod).
6. **Optional:** WebMCP, agent cards and other emerging items, only where the site has the matching feature.
7. **Code:** the exact snippet for each Fix-now item: the rewritten first 2 sentences, the visible date line, the JSON-LD with dateModified, the canonical tag, the robots.txt lines.

## Visual report delivery

Default to a self-contained HTML dashboard. Use the bundled scripts/render_report.py with a UTF-8 JSON object containing domain, date, verdict, actions (array of objects with title, finding, fix), checks (array of objects with name, status, evidence) and detail (plain text with the full supporting report, source URLs, page-level findings, test limitations and copy/code). Execute: python3 scripts/render_report.py input.json output.html. If execution is unavailable, reproduce the layout as HTML using available file tools. If files cannot be created, render the status counts, priority table and grouped scorecard directly in chat.

Use each of the 17 checks once. Allowed status values: Pass, Partial, Fail, Unverified, Not run, Optional. A verified failure needs direct evidence. Keep untested checks explicit. Label simulated crawler tests. Report observed counts only. Never convert these into a ranking probability. Put the priority fixes above the expandable evidence, and link the finished dashboard in your reply.

## Red flags: stop and fix your process

- "Bump the date so it looks fresh" → never. Recommend a real refresh (new prices, FAQs, examples, current-year facts) and the date that goes with it.
- "OpenAI says..." → no. It's one researcher's reading of leaked debug data.
- "robots.txt allows the bot, so it can read the site" → check the status code; CDNs block at the firewall.
- "llms.txt will help them rank in Google" → it won't.
- "I read the page in a browser tool with JS on" → the A checks need the raw HTML view; say which you used.
- A finding with no evidence behind it → run it or label it Inferred.

## Optional helper (Claude Code)

`python3 -I scripts/what_chatgpt_sees.py <url>` prints the first 200 words, the chunk split with word counts, and quick facts (canonical, JSON-LD types and dates, tables). Add `--json` for machine output. It's a shortcut, not a requirement.

A one-page printable version of these checks is in `references/CHECKLIST.md`.

