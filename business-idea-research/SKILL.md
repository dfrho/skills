---
name: business-idea-research
description: "Use this skill whenever a user uploads a business idea research JSON export (e.g. from IdeaBrowser or similar platforms) and wants to analyze, summarize, or build deliverables from it. Triggers include: mentions of 'business idea', 'idea research', 'startup research', 'market analysis JSON', 'IdeaBrowser', 'opportunity score', 'Hormozi analysis', or requests to generate business plans, pitch decks, executive summaries, go-to-market plans, competitive analyses, or value ladders from research data. Also trigger when the user uploads a JSON file containing fields like opportunity_score, hormozi_analysis, execution_plan, value_ladder, competitive_analysis, why_now_analysis, or similar structured business research data — even if they don't name the source. Use this skill any time a user wants to turn structured startup/business research data into actionable documents, visualizations, or strategic analysis."
license: MIT
metadata:
  author: dfrho
  version: "1.0"
---

# Business Idea Research Analyzer

Transform structured business idea research data (JSON exports from platforms like IdeaBrowser) into actionable business documents, analyses, and deliverables.

## When This Skill Applies

This skill handles any task where the input is a structured JSON dataset containing business idea research — market analysis, competitive intelligence, execution plans, scoring metrics, community signals, and strategic frameworks. The user may want:

- An executive summary or one-pager of the idea
- A full business plan document (docx or PDF)
- A pitch deck (pptx)
- A competitive analysis report
- A go-to-market strategy document
- A financial model or value ladder breakdown (xlsx)
- An interactive dashboard or scorecard visualization
- Strategic analysis using specific frameworks (Hormozi, ACP, etc.)
- A comparison of multiple ideas (if multiple JSONs are uploaded)

## Step 1: Load and Parse the Research Data

Read the uploaded JSON file. The standard schema has these major sections (not all may be present in every export):

### Core Identity
- `title`, `slug`, `idea_summary`, `detailed_idea` — The idea itself and its narrative summary.

### Market & Community Research
- `keyword_research`, `keyword_summary`, `keyword_list` — SEO and demand signals.
- `reddit_analysis`, `reddit_summary`, `reddit_raw_data` — Reddit community signals.
- `facebook_analysis`, `facebook_summary`, `facebook_raw_data` — Facebook group signals.
- `youtube_analysis`, `youtube_summary`, `youtube_raw_data` — YouTube content signals.
- `community_analysis`, `broader_community_analysis`, `community_signals_summary`, `other_communities_summary` — Cross-platform community intelligence.

### Strategic Analysis
- `why_now_analysis`, `why_now`, `why_now_summary` — Timing and market momentum.
- `market_gaps`, `market_gap_summary` — Underserved areas and white space.
- `competitive_analysis` — Competitor landscape with citations.
- `market_stage_analysis` — Market maturity assessment.
- `traction_analysis` — Evidence of existing demand/traction.
- `proof_signals`, `proof_signals_summary` — Validation signals from the market.

### Frameworks & Scoring
- `hormozi_analysis` — Alex Hormozi's Grand Slam Offer framework: dream_outcome, effort_sacrifice, time_delay, perceived_likelihood, and a composite value_score. Scores object has effort, likelihood, time_delay, dream_outcome (each 1-10).
- `acp_analysis` — Audience-Community-Product framework with scores for audience, community, product, and execution_plan.
- `matrix_analysis` — Quadrant positioning with score and reasoning.
- `opportunity_score` — Overall opportunity rating (1-10) with key_risks and key_strengths.
- `pain_score` — Pain severity with pain_type, pain_trends, and score_reason.
- `builder_confidence` — Feasibility score with time_to_mvp and minimum_team.
- `revenue_potential` — Revenue tier ($, $$, $$$) with business_models and example_comps.
- `execution_difficulty` — Difficulty rating with mvp_timeline and execution_risks.
- `go_to_market` — GTM score with gtm_tactics and traction_signal.
- `founder_fit` — Ideal founder profile with best_for and less_ideal_for.

### Execution & Business Model
- `execution_plan` — Array of plan objects with steps, actions, mvp_strategy, buyer_personas, key_pain_points, success_metrics, resources_needed, initial_offer, lead_magnet, and expansion_strategy.
- `value_ladder` — Tiered pricing offers (Bait → Frontend → Middle → Backend → Continuity) with name, price, stage, description, goal, and value_provided.
- `product_opportunities` — Prioritized product ideas with portfolio_strategy.
- `product_offerings` — Detailed offerings with market_sizing and portfolio_analysis.
- `go_to_market` (detailed) — GTM tactics and traction signals.

### Summaries
- `analysis_summary` — High-level synthesis with market_summary, core_proposition, growth_potential, customer_insights, community_insights, competitive_landscape.
- `execution_plan_summary`, `system_summary` — Condensed execution narratives.

### Metadata & Tags
- `categorization` — Business type, market, target, trend info.
- `tags` — Team, scale, market, timing, highlight, and potential tags.
- `normalized_trend` — Trend data if available.

## Step 2: Determine the Deliverable

If the user hasn't specified what they want, ask what output would be most useful. Common deliverables and which skill to combine with:

| Deliverable | Output Format | Combine With |
|---|---|---|
| Executive Summary / One-Pager | .docx or .md | docx skill |
| Full Business Plan | .docx | docx skill |
| Pitch Deck | .pptx | pptx skill |
| Financial Model / Value Ladder | .xlsx | xlsx skill |
| Competitive Analysis Report | .docx or .md | docx skill |
| Go-to-Market Plan | .docx | docx skill |
| Scorecard Dashboard | .html (React artifact) | frontend-design skill |
| PDF Report | .pdf | pdf skill |

When combining with another skill, read that skill's SKILL.md first for formatting best practices.

## Step 3: Structure the Output

For each deliverable type, here are the recommended section structures:

### Executive Summary / One-Pager
1. **The Opportunity** — Pull from `idea_summary` and `detailed_idea.detailed_summary`. Include the `opportunity_score` rating.
2. **Why Now** — Draw from `why_now_summary` and `why_now_analysis.content`.
3. **Market Gap** — From `market_gap_summary` and `market_gaps`.
4. **Target Customer** — From `execution_plan[0].buyer_personas` and `detailed_idea.target_audience`.
5. **Business Model** — From `value_ladder.offers` and `revenue_potential`.
6. **Key Metrics** — Compose a table from `opportunity_score`, `pain_score`, `builder_confidence`, `execution_difficulty`, `go_to_market` scores.
7. **Key Risks** — From `opportunity_score.key_risks`.
8. **Next Steps** — From `execution_plan[0].actions`.

### Full Business Plan

IMPORTANT: For a full business plan, always prefer the detailed/full version of a field over its summary counterpart. Use `why_now` (with sections and citations) not just `why_now_summary`. Use `market_gaps` (with sections) not just `market_gap_summary`. Use `proof_signals` (with sections) not just `proof_signals_summary`. Use the detailed `*_analysis` objects (reddit_analysis, facebook_analysis, youtube_analysis) not just the `*_summary` strings. Reserve the summary versions for one-pagers and pitch decks only.

1. **Executive Summary** — Synthesize `idea_summary`, `analysis_summary.core_proposition`, `analysis_summary.market_summary`, `analysis_summary.growth_potential`. Include a key metrics scorecard table.
2. **Problem & Opportunity** — `detailed_idea.key_challenges`, `detailed_idea.pain_points_addressed`, `pain_score` (use ALL sub-fields: score_reason, key_pain_points, market_evidence, pain_frequency, pain_intensity, current_solutions, willingness_to_pay). Draw from `community_analysis.content` for community-validated pain signals.
3. **Solution** — `detailed_idea.detailed_summary`, `detailed_idea.strategic_moats`, `detailed_idea.monetization_opportunities`, `product_opportunities` (include opportunities list AND portfolio_strategy AND prioritization), `product_offerings` (include offerings AND market_sizing AND portfolio_analysis).
4. **Market Analysis** — Use the FULL `competitive_analysis.content` (not just snippets). Use FULL `market_stage_analysis.content`. Use `keyword_research` (topKeywords, formattedSummaries.categorizedHighlights) not just `keyword_summary`. For community analysis, use the detailed analysis objects: `reddit_analysis.analysis`, `facebook_analysis.analysis`, `youtube_analysis.analysis`, `broader_community_analysis.analysis`, AND `other_communities_summary`. Also include `community_analysis.content` for cross-platform synthesis.
5. **Why Now** — Use the FULL `why_now` object: iterate through `why_now.sections` (each has title and content), include `why_now.overall_score` and `why_now.overall_score_reason`, and reference `why_now.citations`. Also include FULL `traction_analysis.content` (job market signals, funding data, community traction). Include FULL `proof_signals` object with its sections, overall_score, and citations — not just the summary list.
6. **Business Model & Pricing** — `value_ladder.offers` (full table), `revenue_potential` (ALL fields: business_models, example_comps, funding_type, examples), `execution_plan[0].initial_offer`.
7. **Go-to-Market Strategy** — `go_to_market` (ALL fields: gtm_tactics, audience_clusters, channels_with_signal, early_positioning_angles, traction_signal), `execution_plan[0].lead_magnet`, `execution_plan[0].acquisition_channels` (full detail per channel), `execution_plan[0].expansion_strategy`.
8. **Competitive Landscape** — FULL `competitive_analysis.content` (includes market structure, direct competitors, indirect competitors). Include `competitive_analysis.citations`. `matrix_analysis` with quadrant, scores, and full reasoning. `execution_plan[0].competitive_landscape`.
9. **Financial Projections** — Derive scenarios from `revenue_potential`, `execution_plan[0].success_metrics`, `value_ladder` pricing tiers. Include `product_offerings.market_sizing` for TAM/SAM/SOM context.
10. **Team & Resources** — `execution_plan[0].resources_needed`, `builder_confidence` (ALL sub-fields: technical_feasibility, resource_requirements, market_clarity, early_validation, key_advantages, critical_challenges), `founder_fit` (best_for, less_ideal_for, assessment_note).
11. **Risks & Mitigations** — `opportunity_score.key_risks`, `execution_difficulty.execution_risks`, `execution_difficulty.technical_challenges`, `execution_difficulty.non_technical_challenges`, `execution_plan[0].risks_and_mitigation`, `hormozi_analysis.improvement_notes`.
12. **Appendix A: Hormozi Grand Slam Offer** — Full `hormozi_analysis` with all scores AND qualitative text for each dimension (dream_outcome, perceived_likelihood, time_delay, effort_sacrifice, improvement_notes).
13. **Appendix B: ACP Framework** — Full `acp_analysis`: `acp_analysis.scores`, `acp_analysis.audience` (score, strengths, gaps), `acp_analysis.community` (score, strengths, gaps), `acp_analysis.product` (score, strengths, gaps), `acp_analysis.execution_plan` (score, strengths, gaps). This is a REQUIRED appendix — do not skip it.
14. **Appendix C: Keyword Intelligence** — `keyword_research.topKeywords` (top 10 with volume, growth, competition), `keyword_list.keywords` (recommended keywords), `keyword_list.recommended_next_steps`.
15. **Appendix D: Detailed Community Signals** — Full narrative from `reddit_analysis.analysis`, `facebook_analysis.analysis`, `youtube_analysis.analysis`, `other_communities_summary`, `broader_community_analysis.analysis`.
16. **Appendix E: Tags & Classification** — `categorization` (type, market, target, trend, trend_reason), `tags` (team_tags, scale_tags, market_tags, timing_tags, highlight_tags, potential_tags).

### Pitch Deck (10-12 slides)
1. Title slide — Idea name + one-line hook from `idea_summary`
2. Problem — `detailed_idea.key_challenges` + `pain_score`
3. Solution — Core product from `detailed_idea`
4. Why Now — `why_now_summary` highlights
5. Market Size — From `product_offerings.market_sizing` + `revenue_potential`
6. Business Model — `value_ladder` visual
7. Traction / Proof Signals — `proof_signals_summary` + `traction_analysis`
8. Competition — `competitive_analysis` + `matrix_analysis` quadrant
9. Go-to-Market — `go_to_market.gtm_tactics`
10. Team & Ask — `founder_fit` + `execution_plan[0].resources_needed`
11. Financial Summary — Revenue projections from `revenue_potential`
12. Appendix — Detailed scores, community signals

### Scorecard Dashboard (interactive)
Create a React artifact or HTML page showing:
- Radar/spider chart of all scores (opportunity, pain, builder_confidence, execution_difficulty, go_to_market)
- Hormozi value equation breakdown (visual)
- Value ladder visualization
- Key risks vs. strengths comparison
- Community signal strength across platforms (Reddit, Facebook, YouTube)

## Step 4: Apply Analytical Rigor

When generating content from the research data, follow these principles:

- **Prefer full fields over summaries.** Many data points exist in both a full version (with sections, citations, scores) and a summary string. For full business plans, ALWAYS use the detailed version. The mapping is: `why_now` over `why_now_summary`, `market_gaps` over `market_gap_summary`, `proof_signals` over `proof_signals_summary`, `reddit_analysis.analysis` over `reddit_summary`, `facebook_analysis.analysis` over `facebook_summary`, `youtube_analysis.analysis` over `youtube_summary`, `competitive_analysis.content` over any abbreviated version, `traction_analysis.content` (has no summary equivalent — must use full). Reserve summaries for one-pagers and pitch decks.
- **Include BOTH strategic frameworks.** The Hormozi Grand Slam Offer analysis AND the ACP (Audience-Community-Product) framework must both appear in any full business plan. They evaluate the idea from different angles — Hormozi focuses on offer value perception, ACP focuses on market-founder-product fit. Skipping either leaves a gap.
- **Use all sub-scores, not just top-level numbers.** Fields like `opportunity_score`, `pain_score`, and `builder_confidence` each contain 4-6 sub-dimensions with individual scores and reasoning. A full plan should present these sub-dimensions, not just the headline number.
- **Cite the data, don't invent.** Every claim in the output should trace to a specific field in the JSON. If a section has `citations`, reference them.
- **Flag gaps.** If a field is null or missing, note it explicitly rather than fabricating content. For example, if `normalized_trend` is null, say "Trend data not available in current research." If `system_summary` is null, skip it without inventing content.
- **Translate scores into narrative.** Don't just say "Opportunity Score: 9/10." Explain what drives it using `score_reason`, `key_strengths`, and `key_risks`.
- **Use the Hormozi framework properly.** The value equation is: Value = (Dream Outcome × Perceived Likelihood) ÷ (Time Delay × Effort/Sacrifice). Present both the scores and the qualitative reasoning.
- **Cross-reference community signals.** When Reddit, Facebook, and YouTube analyses agree on a theme, call it out as a strong signal. When they diverge, note it. Use the detailed analysis objects for this, not the summaries.
- **Include product_offerings.market_sizing** in financial projections for TAM/SAM/SOM context.
- **Include keyword_research detail** — top keywords by volume and growth rate, not just the keyword_summary paragraph.
- **Be honest about limitations.** IdeaBrowser data is research and education, not guarantees. Revenue estimates are illustrative. Always include a disclaimer that the user should do their own due diligence.

## Step 5: Deliver and Iterate

After generating the first deliverable:
- Present it to the user using `present_files`
- Offer to generate additional deliverables from the same data (e.g., "Want me to also create a pitch deck or financial model from this data?")
- If the user has multiple idea JSONs, offer to create a comparison matrix

## Reference: IdeaBrowser Data Schema

For the complete field-by-field schema with types and nesting, see `references/schema-reference.md`.
