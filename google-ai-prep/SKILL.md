---
name: "google-ai-prep"
description: "Audit a website (live URL or local repo) against Google's guidance for AI Overviews and AI Mode, and produce an editable doc of before/after changes with rationale and an approval checkbox for each. Use for any request to get a site ready for, cited in, or showing up in Google's AI answers."
license: MIT
metadata:
  author: dfrho
  version: "1.0"
---

# Google AI Prep

Evaluate a website against what Google has said in writing about how AI Overviews and AI Mode select, check and display the links they cite. Deliver one editable document of proposed changes. Each change shows the current state, the proposed state, the reason, and a checkbox the owner ticks to approve it.

The owner is usually a small business owner or their web person, not an SEO specialist. Write so they can follow every item without a glossary.

## The premise

Google's document "Attribution and factuality in Search generative AI features" (Google Search Central, published Nov 24, 2026) says these features use a Gemini model "integrated directly with Google's core web ranking, information retrieval, and quality systems." An AI Overview starts from the normal ranked results, reads snippets from those pages, may run related searches (query fan-out), and links to pages that support what it says (corroboration).

So there is no separate AI formula to optimize for. This audit checks fundamentals Google names, and nothing else gets presented as a Google requirement. That restraint is the point of the skill: owners are being sold secret formulas, and this document should be something they can trust because every item traces back to Google's own words.

The checks below were verified on Nov 27, 2026 against two Google Search Central pages:

- Attribution and factuality in Search generative AI features (last updated 2026-11-24): https://developers.google.com/search/docs/fundamentals/gen-ai-attribution-factuality
- AI features and your website (last updated 2025-12-10): https://developers.google.com/search/docs/appearance/ai-features

If web access is available, fetch both pages before auditing and prefer them over the summary here if they differ. Note in the output which versions you worked from.

## Step 1: Work out the input

- **Live URL**: audit the published site.
- **Local repository**: audit the source. Changes can be exact file edits.
- **Both**: use the repo for the proposed edits and the live site to confirm what is actually served.

If the user gave neither, ask for one. If they gave a URL and you later find a repo is available, say so and offer the more precise version.

## Step 2: Gather evidence

Sample, do not crawl. Cover the homepage, About page, contact page, the main service or product pages, and two or three articles or posts if the site has them, up to about ten pages. List the pages or files you examined in the document so the owner knows the scope.

**For a URL**, also fetch `/robots.txt` and the sitemap. Several checks depend on the raw HTML head and response headers, which a summarizing fetch tool may not show. Use a browser tool or a raw request if one is available. If you cannot see the raw markup for a check, record it as "could not verify" and say what the owner should look at. Never guess at a tag you did not see.

**For a repo**, identify the framework first, then find: the layout or head template, robots and sitemap generation, any meta robots or `nosnippet` settings, how dates are set on pages, the About and author templates, and where key business facts live (text, image, or PDF). Record file paths and line numbers.

## Step 3: Run the checks

Each check below comes from one of the two Google pages above. For each one, either find a concrete problem with evidence, confirm it passes, or mark it as not verifiable.

### 1. Indexable and snippet-eligible

Google says a page must be indexed and eligible to show a snippet.

- `robots.txt` blocking Googlebot from important pages
- A CDN, firewall or hosting setting that blocks or challenges Googlebot. Google says crawling has to be allowed there too, not only in robots.txt. This is rarely visible from outside, so list it under "Could not verify" unless you see evidence.
- Important pages that nothing on the site links to. Google says to make content easy to find through internal links.
- `noindex` in a meta robots tag or `X-Robots-Tag` header
- `nosnippet`, `max-snippet:0`, or `data-nosnippet` wrapped around content the owner would want quoted. These controls are legitimate when used on purpose, so flag them as a question ("is this intentional?") unless they are clearly accidental.
- Canonical tags pointing key pages somewhere else
- Key pages missing from the sitemap, or no sitemap

### 2. Important information is in text

Google says to make important information available in text.

- Hours, prices, service areas, menus, phone numbers or policies that exist only inside an image or a PDF
- Images carrying text with no equivalent on the page
- Main content that appears only after client-side JavaScript runs, where the served HTML is close to empty
- Thin pages where the question a customer would ask is never answered in words

### 3. Clear sourcing and background

Google asks for clear sourcing and background about the author or the site, for example through author pages or an About page.

- No About page, or one that never says who runs the business, where, and since when
- Articles with no named author, or author names that link nowhere
- Factual claims, statistics or comparisons with no source named
- Contact details that are missing or inconsistent across pages

Google also says to check pages for factual errors and update them when facts change.

- Facts that look out of date: old hours, old prices, discontinued services, past events described as upcoming, staff who appear to have left
- Two pages on the site that contradict each other on the same fact

You usually cannot know which version is correct. Show both in the Before and ask the owner to confirm the right one, using a bracketed placeholder in the After.

### 4. Honest dates

Google says to avoid changing a page's date unless the content has substantially changed.

- In a repo: published or modified dates generated at build time (for example `new Date()` feeding `dateModified` or sitemap `lastmod`), so every deploy makes every page look fresh
- On a live site: visible "updated" dates that do not match the content, or every page sharing the same modified date
- Structured data dates that disagree with the visible date

### 5. Structured data and listings match the page

Google says structured data should match the visible text on the page, and that Business Profile and Merchant Center information should be kept up to date.

- JSON-LD or other structured data stating a name, address, phone, hours, price or rating that differs from what the page shows a visitor
- Structured data describing content that is not on the page at all
- If the public Business Profile listing is easy to find, note any mismatch between it and the site (name, address, phone, hours). Otherwise leave it as an owner check.

This check is about consistency. Do not propose adding new schema types as a way into AI features: Google says no special structured data is required.

### 6. Owner-only checks (cannot be seen from outside)

These live in Google Search Console. You cannot verify them from a URL or a repo, so list them as checklist items for the owner:

- The site is included in Search generative AI features in Search Console. Google's attribution page makes this a requirement, and the Search Console help article (https://support.google.com/webmasters/answer/16908024) gives the location: Settings (gear icon) > Search generative AI, or directly at https://search.google.com/search-console/settings/search-gen-ai. Include is the default. A child property can be set to inherit from its parent, so if the owner has more than one property for the site (for example a domain property and a URL-prefix property), ask them to check each. Excluding removes the site's links and content from AI Overviews, AI Mode and generative AI features in Discover, with no traffic or impressions from them. It does not affect ranking, AI training (that is Google-Extended) or Search overall, and changes usually take effect in one to two days.
- Review the Generative AI performance report to see where the site already appears.
- Confirm the key pages show as indexed.
- Google Business Profile is current (hours, address, phone, services), and Merchant Center too if they sell products.

### Things not to recommend as part of this audit

- Do not suggest changing Google-Extended for this purpose. Google says it does not exclude a site from Search results and is not a ranking signal.
- Do not present llms.txt, special "AI" markup, or keyword tricks as requirements for Google's AI features. Google's AI features page says the opposite: no new machine-readable files, AI text files, markup or special schema.org data are needed to appear. If you think something outside the document is worth doing, put it in a clearly separate "Outside Google's guidance" section and say that it is your suggestion.
- Do not promise inclusion or citations. Google is describing its own process and publishes no error rates.

## Step 4: Write the proposed changes

One change per item. Split compound fixes so each can be approved or rejected alone.

**Before** is the current state, quoted exactly: the visible text, the tag, or the code with its file path and line numbers. If the problem is that something is missing, say "Nothing: there is no ..." and name where you looked.

**After** is the finished replacement, ready to paste or commit. For a repo, show the edited code. For a live site, show the final wording or tag and say where it goes.

Never invent facts to fill the After. You do not know the owner's founding year, credentials, sources or prices. Where a fact is needed, write a bracketed placeholder such as `[year founded]` or `[source for this figure]` and say in the rationale what the owner needs to supply. An After with an invented credential is worse than no change, because the whole exercise is about being verifiable.

**Rationale** is two or three plain sentences: what Google said, and what that means for this page. No jargon without a short explanation.

Order items by impact. Anything that makes a page ineligible (blocked, noindexed, snippets disabled by accident) comes first, because nothing else matters until that is fixed.

## Step 5: Build the document

Create an editable document, not a chat reply, because the owner needs to tick boxes, edit wording and pass it to someone else. Use the document tool the session offers. If the user named a format (Google Doc, Word, Markdown), use that. If no document tool is available, write a Markdown file using `- [ ]` task-list checkboxes.

Use native checklist items where the document format supports them, so the boxes are actually tickable.

Follow this structure:

```
# Google AI prep: [site name]

Audited: [date]. Source: [live URL / repo path / both].
Guidance used: Google Search Central, "Attribution and factuality in
Search generative AI features" ([last-updated date]) and "AI features
and your website" ([last-updated date]).

## Summary
Three or four sentences: overall state, the one or two things that matter
most, and how many changes are proposed.

## How to use this document
Tick the box on each change you approve. Edit any "After" text directly.
Leave a box empty to skip that change. Fill in anything in [brackets].

## Proposed changes

### 1. [Short plain-language title]
- [ ] Approve this change

Where: [page URL, or file path and lines]
Check: [which of the checks above]
Priority: High / Medium / Low

Before:
[exact current text or code]

After:
[proposed text or code]

Why: [rationale]

(repeat for each change)

## Checks only you can do
- [ ] Site is included in Search generative AI features in Search Console
      (Settings > Search generative AI, or
      https://search.google.com/search-console/settings/search-gen-ai;
      check every property you have for the site)
- [ ] Looked at the Generative AI performance report
- [ ] Key pages show as indexed
- [ ] Google Business Profile (and Merchant Center, if used) is current

## If an AI answer gets you wrong
Include only when the owner raised a problem or you found one.

## Already in good shape
Short list of checks that passed, so the owner knows what was looked at.

## Could not verify
Anything you could not see, and what to check.

## What this audit does not cover
```

For the "If an AI answer gets you wrong" section, use Google's own remedies and match them to the problem:

- Wrong or misattributed information: use the Feedback link directly under the AI response.
- The error is on the owner's own page: fix the page. Google picks it up at the next crawl, and the owner can request a recrawl of the URL.
- Something must come down urgently: the Removals tool. Warn the owner that a removal lasts about six months and applies to all of Google Search, not just AI features.
- Another site is credited for the owner's content: for syndication partners, ask them to block indexing of their copy and review canonical tags. For copied content, a DMCA request may apply.
- The owner wants less text shown: `nosnippet`, `data-nosnippet` or `max-snippet`. Say clearly that these limit text across Search as a whole and can reduce eligibility for AI features.

In the last section, state plainly: this reflects Google's stated process and is not a guarantee of being cited; the guidance covers Search AI features and says nothing directly about Maps, the local pack or the Gemini app; and only the listed pages were sampled. If the site covers health, money, legal or safety topics, or breaking news, add that Google applies a higher bar there and may show no AI response at all, so good pages can still go uncited.

If Google has a core update pending or rolling out at the time of the audit, add a short note: record Search Console numbers now as a baseline, and follow Google's advice to wait until the update is complete plus at least a week of data before judging its effect.

## Step 6: After the owner reviews

The document is a proposal. Do not edit the site, the repo, or any setting until the owner returns with boxes ticked.

When they do, read the document again and apply only the approved items, using the After text as they left it (they may have edited it). If an approved item still contains a bracketed placeholder, ask for the missing fact before applying it. For a repo, make the edits and summarize what changed by item number. For a live site with no repo access, give the owner or their web person a short hand-off list of the approved items.

## Quality bar

- Every Before is something you actually observed. Every After is something the owner could ship today.
- Every rationale traces to Google's document, or the item sits in the "Outside Google's guidance" section.
- A short document of five real changes beats a long one padded with generic SEO advice. If the site is in good shape, say so.