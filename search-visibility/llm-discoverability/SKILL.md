---
name: llm-discoverability
description: >-
  Use this skill whenever a user asks about being discoverable by AI tools, LLMs, or AI-powered recruiting systems as an individual or job candidate. Triggers include: questions about structured data for personal sites, schema.org Person markup, JSON-LD for individuals, llms.txt for personal branding, JSON Resume, making a LinkedIn profile readable by AI, how AI recruiters find candidates, or any variation of "how do I show up in AI search." Also trigger when someone asks about personal SEO in the context of AI, structured metadata for a portfolio site, or how to ensure LLMs can identify and consolidate their professional identity across sources. This skill covers the full stack: schema.org markup, llms.txt, JSON Resume, OpenGraph, and AI recruiting tool behavior. Always produce all deliverables by default unless the user specifies otherwise.
license: MIT
metadata:
  author: dfrho
  version: "1.0"
---

# LLM Discoverability for Individuals

This skill helps individuals implement structured data so they surface accurately in AI-powered search, recruiting tools, and LLM-based identity resolution.

## Conceptual Framing

There is no single "candidate" schema. Discoverability is layered: some signals are for crawlers (schema.org), some for LLMs specifically (llms.txt), some for AI recruiting platforms (LinkedIn + GitHub), and some for semantic search (keyword density and outcome framing). Address all layers and produce all deliverables by default.

## Candidate Profile Types

Before generating deliverables, classify the user as one of:

**Generalist individual** -- non-technical or mixed background; LinkedIn is primary surface; GitHub absent or minimal.

**Technical candidate** -- engineering, product engineering, or technical GTM background; GitHub is a primary signal alongside LinkedIn; public repos and README presence are weighted heavily by AI recruiting tools.

If the user mentions code, repos, engineering roles, Solutions Engineering, developer tools, or links to GitHub: treat as **technical candidate** and follow the technical variant notes throughout.

---

## Layer 1: schema.org `Person` (JSON-LD)

Embed in `<head>` of personal site or portfolio.

Key properties:
- `@type`: `"Person"`
- `name`, `jobTitle`, `description`
- `knowsAbout`: array of skills and domains
- `hasOccupation`: `Occupation` type with `name` and `occupationalCategory`
- `alumniOf`, `worksFor`
- `sameAs`: array of canonical profile URLs -- highest-value field for LLM identity consolidation across sources

**Technical candidate addition**: include a `sameAs` entry for GitHub and, if applicable, a hosted project or MCP server. Also add a `mainEntityOfPage` pointing to a GitHub profile README or personal domain.

Example skeleton:
```json
{
  "@context": "https://schema.org",
  "@type": "Person",
  "name": "Your Name",
  "jobTitle": "Senior Solutions Engineer",
  "description": "Solutions engineer specializing in ecommerce, AI integration, and technical discovery.",
  "knowsAbout": ["Solutions Engineering", "ecommerce platforms", "LLM integration", "MEDDPICC"],
  "sameAs": [
    "https://linkedin.com/in/yourhandle",
    "https://github.com/yourhandle",
    "https://yourdomain.com"
  ]
}
```

**Produce**: a complete, populated JSON-LD block ready to paste into `<head>`.

---

## Layer 2: `llms.txt`

Plain-text or Markdown file at `/llms.txt` on the personal domain. Consumed directly by LLM crawlers. Think of it as `robots.txt` for model context.

Structure:
1. One-sentence identity statement (name, current role, company/context)
2. Location and timezone if relevant
3. 3-5 domains of expertise with one-line framing each
4. Professional positioning statement (what you want to be known for)
5. Canonical links (LinkedIn, GitHub, resume, personal domain)

Keep under 300 words. Plain prose or light Markdown.

**Technical candidate addition**: add a "Projects" section listing 1-3 public repos or tools with a one-sentence description of each. This gives LLMs a concrete artifact to associate with your identity beyond job titles.

**Produce**: a complete draft `llms.txt` ready to deploy.

---

## Layer 3: JSON Resume

Open standard at `jsonresume.org`. Host at `/resume.json` on the personal domain. Surfaces cleanly in retrieval-augmented contexts.

Key sections: `basics`, `work`, `skills`, `education`.

The `summary` field in `basics` is the highest-signal field for LLM parsing -- write it as a dense positioning statement, not a vague bio. Include role type, domain expertise, and one concrete outcome.

**Technical candidate addition**: populate the `projects` section with public repos. Include `url`, `description`, and `keywords` for each. The `keywords` array is directly indexed by some AI recruiting tools.

**Produce**: a populated `resume.json` skeleton based on the user's provided background.

---

## Layer 4: OpenGraph + `og:type`

Set `og:type` to `"profile"` on the personal page. Include `profile:first_name`, `profile:last_name`, `profile:username`. Signals to crawlers that the page represents a person.

**Produce**: a meta tag block ready to paste into `<head>`.

---

## Layer 5: LinkedIn Audit

AI recruiting platforms (Beamery, SeekOut, Findem, HireEZ) primarily ingest LinkedIn. What they rank on:

- **Identity consolidation**: name, title, and employer consistent across all platforms, tied with `sameAs` links
- **Semantic keyword density**: role titles, skill terms, and outcome language that matches how recruiters prompt models -- outcomes over responsibilities
- **Recency signals**: recently updated profiles rank higher in retrieval

**Technical candidate addition**: recruiters prompting AI tools for technical GTM roles often include terms like "pre-sales," "technical discovery," "proof of concept," "API integration," "demo engineering." These should appear naturally in the About section and experience entries, not just in the Skills list.

**Produce**: a specific, line-level LinkedIn audit covering: headline, About section, most recent two roles, and Skills list. Flag weak spots and rewrite the headline and About section.

---

## Layer 6: GitHub Profile README (technical candidates only)

For technical candidates, the GitHub profile README is indexed by AI recruiting tools and consumed by LLMs evaluating engineering credibility. It should function like a compressed `llms.txt`:

- Current role and focus
- Primary languages and tools
- 2-3 pinned projects with outcome framing (not just descriptions)
- Links to personal domain and LinkedIn

A missing or sparse README is a meaningful signal gap for technical candidates. Flag it if absent.

**Produce**: a draft GitHub profile README in Markdown.

---

## Default Behavior

When this skill triggers, produce all of the following unless the user asks for a subset:

1. JSON-LD `Person` block (all candidates)
2. `llms.txt` draft (all candidates)
3. `resume.json` skeleton (all candidates)
4. OpenGraph meta tag block (all candidates)
5. LinkedIn audit with headline and About rewrites (all candidates)
6. GitHub profile README draft (technical candidates only)

Ask for any missing information (name, current role, company, key skills, notable projects or outcomes) before generating. Do not produce placeholder-heavy skeletons if the user has provided enough detail to populate them properly.

---

## Practical Checklist

After producing deliverables, confirm the user has addressed:

- [ ] Personal domain with JSON-LD and `llms.txt` deployed
- [ ] `resume.json` hosted at `/resume.json`
- [ ] OpenGraph meta tags on personal page
- [ ] LinkedIn profile updated with audit recommendations
- [ ] GitHub profile README present and current (technical candidates)
- [ ] Name, title, and employer consistent across all platforms
- [ ] `sameAs` links cross-referencing all canonical profiles
