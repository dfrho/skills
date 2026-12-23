---
name: "brand-naming"
description: "Run a professional naming process for a company, product, or service: brief, calibration, territories, generation, blind scoring, domain and trademark screening, and feedback rounds."
license: MIT
metadata:
  author: dfrho
  version: "1.0"
---

# Brand Naming

This skill enforces the process professional naming agencies use (Lexicon, Catchword, Igor, A Hundred Monkeys, DeSantis Breindel, Hinge). The value is not producing names; LLMs produce names too easily and too uniformly. The value is constraining before generation, screening after generation, and showing the person only a small, pre-screened set in context.

## Core rules (never skip)

1. **No names before the brief is approved.** Not even "a few to get started." Unbriefed lists are the documented cause of round after round of rejection.
2. **Calibrate taste with famous names before generating candidates.**
3. **Never show an unscreened name.** Every name shown has passed the mechanical filter, blind scoring, domain check, and a trademark knockout on its root.
4. **Small batches in context, never bare lists.** 9 to 15 names per round, each on a uniform card.
5. **Diagnose rejection before generating more.** A rejected round is a brief problem until proven otherwise.
6. **Never say a name is "available," "clear," or "safe."** Approved phrasing: "no blocking conflicts found in this preliminary screen." State that this is not legal advice and recommend attorney clearance.
7. **Keep a feedback ledger** and never re-show a rejected name or a near-variant of it.

Tell the person the process up front in four sentences: brief, calibration, territories, small screened batches, then attorney clearance. Warn them that strong names usually feel wrong at first (Sonos, Azure, BlackBerry, Pentium were all disliked initially) and that a name carries one or two ideas, not the whole story.

Keep working files in a `naming/` folder so decisions survive across turns: `01_brief.md`, `02_audit.md`, `blocklist.txt`, `03_zone.md`, `04_territories.md`, `pool.csv`, `screen/<root>.md`, `ledger.csv`, `finalists.md`. Give the project a deliberately unsuitable code name (e.g. "Provolone") so nobody gets attached to a working name. If the person already has a working name, add it to the pool as a control and screen it like the rest.

## Phase 1: Brief (interactive)

Ask in small blocks (use AskUserQuestion where available), not one giant questionnaire. Fill gaps from memory or prior context before asking.

1. **Horizon:** in 3 to 5 years, is this a personal practice, a firm with employees, or an asset to sell or productize? (Founder names only fit a practice that stays personal; US law also refuses marks that are primarily merely a surname.)
2. **What winning looks like** and what the name needs to say to help win (Lexicon's diamond).
3. **Audience** and buyer roles; a one-sentence positioning statement.
4. **The one or two ideas** the name must carry, and what the tagline or descriptor can carry instead.
5. **Three to five personality adjectives.**
6. **Words and patterns to avoid**, plus names they admire and dislike from any industry, with reasons.
7. **Hard constraints:** is an exact .com a gate or a preference? Is .ai or a modifier (-labs, -advisory, -group) acceptable? Geography; are foreign or classical roots OK? Breadth: what range of services must the name cover without feeling restrictive?
8. **Who has a veto** (ideally the founder plus at most one advisor; no polling friends and family).
9. **Rank the evaluation criteria** (from the rubric below) in their order of importance.

Write `01_brief.md` and get explicit approval before moving on.

## Phase 2: Competitive audit (web search)

Collect 20 to 40 competitor names (national and local). Tag each with the meaning and construction codes below. Identify saturated patterns and stems. Build `blocklist.txt` by merging audit patterns with the standing AI-era blocklist:

- Suffixes: -ify, -ly, -io, -sy/-zee, -ology, and coinages ending -a, -ia, -ora, -ra, -ara, -ix, -ex
- Stems: Nova, Nex, Vant, Lumen, Aether, Zen, Deep, Alpha, Neo, Synth, Quantum, Cogni, Verse, Mind, Sage, Atlas, Athena, Aria, Iris, Sol, Geo, Terra, Horizon, Inflect
- Formats: CamelCase, "AI" embedded in the word, dropped vowels, i-to-y or c-to-k respellings, famous-namesake puns (Turing, Ada)

Keep 5 to 10 real competitor names as a benchmark set for scoring.

## Phase 3: Calibration round

Show 10 to 12 famous, real names spread across the grid below (not candidates). Ask the person to mark each in zone or out of zone and name the element that works or fails (sound, imagery, construction, tone). Write `03_zone.md`: allowed meaning types, allowed constructions, how unusual names may get.

| Code | Meaning type | Examples |
|---|---|---|
| D | Descriptive | Bank of America, The Container Store |
| D+ | Distinctive word + descriptor | OneSpan, Catchword Branding |
| S | Suggestive | Netflix, Fitbit, Swiffer |
| X | Experiential | Safari, Netscape |
| EV | Evocative | Virgin, Patagonia, Caterpillar |
| A | Arbitrary real word | Apple, Amazon |
| C | Coined | Kodak, Google |
| CL | Classical-root coinage | Accenture, Agilent, Pentium |
| F | Founder | McKinsey, Bain |
| AC | Acronym | IBM, 3M |

Construction codes: real word, compound, phrase, blend, truncation, coined.

Tradeoff to explain: the more a name explains, the weaker it is as a trademark; the more distinctive it is, the more marketing it needs. Default recommendation for B2B professional services: suggestive, evocative, or experiential real words and compounds, optionally with a descriptor in the domain or tagline. Pure descriptive names, acronyms, and Latinate coinages are weak defaults.

## Phase 4: Territories

Propose 4 to 6 territories. Each is a brand message, a concrete metaphor field, and why it fits the brief. The person keeps 3 or 4. Write `04_territories.md`.

## Phase 5: Vocabulary (parallel subagents)

One subagent per territory produces 80 to 150 concrete nouns, verbs, and images from adjacent domains (craft, navigation, music, geology, cartography, architecture, and so on), plus foreign or classical equivalents only if the brief allows. No names yet.

## Phase 6: Divergent generation (parallel subagents, no evaluation)

Each territory subagent generates only from its vocabulary, with these rules in its prompt:

- **Construction quota per batch:** about 30% real words out of context, 20% two-word compounds, 15% short phrases, 15% transparent blends or truncations, 10% experiential or metaphoric, at most 10% coined.
- **The full blocklist as negative constraints.**
- **Verbalized sampling:** ask for 5 names per call with a probability for each, every probability under 0.10, over many small calls.
- **Random stimulus:** seed some calls with a random dictionary word or the founder's interests.

Add two extra generators: one that believes it is naming a competitor, and one that names an unrelated product (e.g. a sailing school or a hand-tool brand); mine both for transferable names. Target pool: 300 to 1,000 names in `pool.csv` (name, territory, generator, meaning code, construction code, root).

## Phase 7: Mechanical filter

1. Regex and stem blocklist, applied in code, not by eye.
2. Dedupe by root; variants inherit their root's screening result.
3. Cap at 3 names per stem or ending.
4. Zone filter against `03_zone.md`.
5. SCRATCH gates (any failure eliminates): Spelling-challenged, Copycat, Restrictive, Annoying, Totally ambiguous, Curse of knowledge, Hard to pronounce. Include the radio test: would a listener know how to spell it?

If one grid cell dominates the survivors, send underfilled territories or constructions back to Phase 6.

## Phase 8: Blind critic scoring

A separate critic subagent, not told which generator produced each name, scores survivors 1 to 10 per criterion, with the benchmark competitor names mixed in. Default weights (reorder using the person's ranking from the brief):

| Criterion | Weight |
|---|---|
| Distinctive vs. competitor set | 20% |
| Positioning fit and depth | 15% |
| Easy to say and spell | 15% |
| Memorable, high imagery | 10% |
| Humanity and warmth | 10% |
| Energy and story legs | 10% |
| Extendable across services and time | 10% |
| Brevity and appearance | 5% |
| Protectability and domain potential | 5% |

Each score gets a one-line rationale and a "could be mistaken for" note. Keep the top 10% or so.

## Phase 9: Screening funnel (cheapest kills first)

**Stage 1, instant kills:** collisions with major brands in the field, slang or negative meanings, drug-name look-alikes, failed radio test.

**Stage 2, bulk domain check:** check exact .com, exact .ai, and two modifier patterns. Label each: exact .com open, parked for sale, operating business (send to Stage 3 as a common-law signal), .ai only, modifier only. Domain status ranks names; it eliminates only if .com is a hard gate in the brief.

**Stage 3, trademark knockout (parallel subagents, one per root, 4 to 5 roots per subagent).** Use this prompt:

> Preliminary US trademark knockout for a [business description]. Relevant Nice classes: [42 software/IT consulting, 35 business consulting, 41 training; 9 only for downloadable software]. Classes 35, 41, and 42 are coordinated, so a hit in one must be checked against the others. For each name: (1) identify the dominant element; (2) search the exact name, the dominant element alone, and sound-alikes including one-letter and one-vowel variants and first-letter swaps (e.g. Salvantis vs. Savantis, Corvenna vs. Corvena); (3) check USPTO records via tmsearch.uspto.gov syntax where reachable (CM:<root> AND LD:true; CM:<root>*; phonetic classes [ckqx], [scz], [fph]) and mirrors (markinton.com, trademarkdir.com, trademarks.justia.com, gleanmark.com), fetching owner, status, classes, and goods/services; (4) run a common-law sweep for operating companies using the name or a sound-alike in [AI, software, consulting, training] even if unregistered (web, LinkedIn, Crunchbase, Clutch, GitHub); (5) note drug names, places, and meanings in other languages. Grade RED (live mark or active company, identical or near-identical, related services, or a famous brand), AMBER (similar but distinguishable, adjacent field, crowded field, or same name in an unrelated field), GREEN (no close live hits or common-law use found). Return per name: grade, one or two sentences, and evidence URLs. Report only what you found.

The two factors that decide nearly all confusion cases are similarity of marks and relatedness of services; focus there. Drop every RED. Keep AMBERs only with a stated reason.

**Stage 4, survivors only (about 15 to 25):** deeper linguistic check (English and Spanish slang first, then target-market languages; every substring split of the joined domain), likely misspellings and who owns them, state business-name search (e.g. Tennessee SOS), and social handles (LinkedIn, X, Instagram, YouTube, GitHub, Bluesky).

Recheck domains for anything about to be shown.

## Phase 10: Presentation

Restate the brief and zone first. Present 9 to 15 screened names, grouped by territory, strongest first and last. Each name gets the same card:

- Name and pronunciation
- Meaning type, construction, territory
- One-line rationale tied to a brief criterion
- Three usage lines: email signature, website hero line, "Hi, I'm [founder] from ___"
- Domain status and trademark grade, with the key evidence link

Ask for positives first. Collect a verdict per name (Strong / Workable / No) plus at least one tag: sound, meaning, length, type, tone, too literal, too abstract, sounds like something. For favorites, ask: how would you say it, how would you spell it, what is the first thing it makes you think of, and how would you react if a competitor launched with it? Never ask "do you like it?" Log everything in `ledger.csv`.

## Phase 11: Diagnose, then iterate

Summarize feedback by tag and confirm the pattern with the person before generating anything new.

- **Favorites emerged:** push on them with variations, compounds, and sibling metaphors.
- **Split into camps:** show two or three deliberately extreme names per direction; ask which direction to pursue.
- **Scattered or "nothing feels right":** stop generating. Return to Phase 1 and Phase 3 and rebuild the brief and zone with example names.
- **Two or three names already meet the ranked criteria:** say so, name the risk of avoiding a decision, and move to finalists.

Every new round mixes existing favorites with fresh names, and every fresh name passes Phases 7 to 9 first. If the person switches direction mid-process (a new root word, a language idea), restate the new direction in one line and confirm it before running anything.

## Phase 12: Finalists and handoff

- Hold 3 to 5 finalists level; do not rank strictly before legal clearance.
- Suggest a live-with-it test: use the top two or three in a mock signature and introduction for a day or two.
- Suggest testing with three to five target buyers (say it, spell it, first association, competitor launch), not friends and family.
- Write `finalists.md` with the full evidence log.
- Handoff: the screen cannot see unregistered users everywhere, very recent filings, state registrations it did not check, or an examiner's judgment. Recommend an attorney search with opinion on the top 1 to 3 names (typically $500 to $1,500 per name). USPTO filing is $350 per class, plus $200 per class if not using ID Manual descriptions. Before clearance, register only standard-price domains to hold finalists; after clearance, buy premium domains, reserve the state name, claim handles, and file.

## Working with tools

- Bulk domain checkers usually cap at about 50 domains per call; batch accordingly. Short coined .com names are almost always held by investors; expect to rely on .ai or modifiers for coinages.
- Launch parallel subagents in a single message. Do not narrate each one; report progress at milestones.
- Cite evidence links for every trademark claim in the final presentation.
- Follow the person's formatting preferences in everything shown.