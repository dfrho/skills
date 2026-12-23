# Skills by other authors

David Rhodes uses these skills but did not write them. Each belongs to the author named beside it, under that author's license. None of their files are copied here, and the MIT license of this repository does not cover them.

Descriptions are based on each project's README or the skill's own description. Install commands come from each project's README or name the skill in its source repository. Sources were checked in December 2026.

Skills run with your agent's permissions. Read a skill before you install it.

## Contents

- [Agent workflow](#agent-workflow)
- [Security](#security)
- [Search and marketing](#search-and-marketing)
- [Design and writing](#design-and-writing)
- [Images and video](#images-and-video)
- [AI evaluation](#ai-evaluation)
- [Business and payments](#business-and-payments)
- [Included with Claude](#included-with-claude)

Commands that start with `/plugin` are typed inside Claude Code. The rest run in a terminal. `npx skills` installs into the current project; add `-g` to install for every project.

## Agent workflow

### architecture-diagram

**By Konrad Dzbik** · [Source](https://github.com/konraddzbik/architecture-diagram-skill) · License: MIT

Builds click-through, animated architecture diagrams as a single HTML file. You pick a flow, step through it, and see the payload at each step. The README suggests it for a workshop, design review or onboarding doc.

```bash
npx skills add konraddzbik/architecture-diagram-skill
```

### engineering (plugin)

**By Anthropic** · [Source](https://github.com/anthropics/knowledge-work-plugins/tree/main/engineering) · License: see the repository

Ten skills for engineering work: architecture decisions, code review, debugging, deploy checklists, documentation, incident response, standups, system design, tech debt and testing strategy.

```bash
claude plugin marketplace add anthropics/knowledge-work-plugins
claude plugin install engineering@knowledge-work-plugins
```

### productivity (plugin)

**By Anthropic** · [Source](https://github.com/anthropics/knowledge-work-plugins/tree/main/productivity) · License: see the repository

Four skills that manage tasks in a shared `TASKS.md` file and keep a memory of the people, projects and shorthand in your work.

```bash
claude plugin marketplace add anthropics/knowledge-work-plugins
claude plugin install productivity@knowledge-work-plugins
```

### cowork-plugin-management (plugin)

**By Anthropic** · [Source](https://github.com/anthropics/knowledge-work-plugins/tree/main/cowork-plugin-management) · License: see the repository

Two skills for creating a plugin from scratch and for adapting an existing plugin to your organization.

```bash
claude plugin marketplace add anthropics/knowledge-work-plugins
claude plugin install cowork-plugin-management@knowledge-work-plugins
```

### launchdarkly (plugin)

**By LaunchDarkly** · [Source](https://github.com/launchdarkly/ai-tooling) · License: Apache-2.0

Playbooks for LaunchDarkly: creating, targeting and cleaning up feature flags, running experiments, guarded rollouts, metrics, observability, and managing AI prompts and models. The README says they are written so "coding agents can execute common tasks safely and consistently."

```text
/plugin marketplace add launchdarkly/ai-tooling
/plugin install launchdarkly@launchdarkly-ai-tooling
```

### ralph-wiggum

**By Florian Standhartinger** · [Source](https://github.com/fstandhartinger/ralph-wiggum) · License: MIT

Runs a coding agent in a loop that works through specs one at a time and stops only when the acceptance criteria are met. It implements a method from Geoffrey Huntley. The README warns: "Use at your own risk."

```bash
npx skills add fstandhartinger/ralph-wiggum --skill ralph-wiggum
```

### find-skills

**By Vercel** · [Source](https://github.com/vercel-labs/skills) · License: MIT

Finds and installs other skills when you ask whether there is one for a task.

```bash
npx skills add vercel-labs/skills --skill find-skills
```

## Security

### owasp-security-audit (plugin)

**By Ayman BENMADA** · [Source](https://github.com/ayman-benmada/owasp-security-audit) · License: MIT

Reviews a codebase against the OWASP Top 10:2025 and rates severity and confidence separately. The README calls it "a first-pass review, not a replacement for a penetration test."

```text
/plugin marketplace add ayman-benmada/owasp-security-audit
/plugin install owasp-security-audit@owasp-security-audit-marketplace
```

### penetration-testing-with-strix

**By Strix** · [Source](https://github.com/usestrix/strix) · License: Apache-2.0

Runs Strix, an open-source tool whose AI agents attack your app and prove what they find with working exploits. Use it only on systems you own or have permission to test.

```bash
npx skills add usestrix/strix --skill penetration-testing-with-strix
```

## Search and marketing

### searchfit-seo (plugin)

**By SearchFit.ai** · [Source](https://github.com/searchfit/searchfit-seo) · License: MIT

An SEO toolkit: site audits, content strategy and briefs, page optimization, schema markup, keyword clusters, internal links, translation and AI visibility.

```text
/plugin marketplace add searchfit/searchfit-seo
/plugin install searchfit-seo@searchfit-seo
```

### copywriting and seo-audit

**By Corey Haines** · [Source](https://github.com/coreyhaines31/marketingskills) · License: MIT

Two skills from a larger marketing collection. `copywriting` writes and rewrites page copy. `seo-audit` diagnoses why a site or page does not rank, or why traffic dropped.

```bash
npx skills add coreyhaines31/marketingskills --skill copywriting seo-audit
```

### reddit-automation

**By doany.ai** · [Source](https://github.com/flowkit-labs/skills) · License: MIT

Finds Reddit threads where people are looking for what you sell and drafts helpful replies that disclose your affiliation.

```bash
npx skills add flowkit-labs/skills --skill reddit-automation
```

## Design and writing

### design (plugin)

**By Anthropic** · [Source](https://github.com/anthropics/knowledge-work-plugins/tree/main/design) · License: see the repository

Seven skills for design work: accessibility review, critique, developer handoff, design systems, user research, research synthesis and UX copy.

```bash
claude plugin marketplace add anthropics/knowledge-work-plugins
claude plugin install design@knowledge-work-plugins
```

### frontend-design

**By Anthropic** · [Source](https://github.com/anthropics/skills/tree/main/skills/frontend-design) · License: see `LICENSE.txt` in the skill folder

Guides visual choices for web interfaces, such as type, color and layout, so the result does not look like a default template.

```bash
npx skills add anthropics/skills --skill frontend-design
```

### ui-taste

**By UIZZE** · [Source](https://uizze.sh/) · License: Apache-2.0, with third-party notices

Playbooks for building, critiquing and polishing web and iOS interfaces. Its notice credits [Impeccable](https://github.com/pbakaus/impeccable) by Paul Bakaus and [platform-design-skills](https://github.com/ehmo/platform-design-skills) by ehmo.

```bash
npx skills add https://uizze.sh
```

### humanizer

**By blader** · [Source](https://github.com/blader/humanizer) · License: MIT

In its README's words, "rewrites AI-sounding English prose so it reads like you wrote it." Its patterns come from Wikipedia's [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing).

```bash
npx skills add blader/humanizer
```

## Images and video

### Higgsfield skills

**By Higgsfield AI** · [Source](https://github.com/higgsfield-ai/skills) · License: MIT

Nine skills that create images, video and brand assets through the Higgsfield command line tool, which needs a Higgsfield account.

| Skill | What it does |
| --- | --- |
| `higgsfield-brandkit` | Builds a brand system: palette, logo, type, mockups and social graphics |
| `higgsfield-faceless-video` | Makes narrated explainers, documentaries and illustrated stories |
| `higgsfield-generate` | Generates images, video, 3D assets and audio |
| `higgsfield-marketplace-cards` | Makes marketplace listing images |
| `higgsfield-product-photoshoot` | Makes studio and lifestyle product images |
| `higgsfield-soul-id` | Trains a model on a person's face for consistent likeness |
| `higgsfield-video-explainer` | Keeps the older explainer workflow working |
| `higgsfield-websites` | Builds and deploys websites, apps and games |
| `higgsfield-youtube-thumbnail` | Makes YouTube thumbnails and vertical video covers |

```bash
npx skills add higgsfield-ai/skills
```

## AI evaluation

### Eval Skills

**By the AI Evals course** · [Source](https://github.com/ai-evals-course/evals-skills) · License: Apache-2.0

Nine skills for testing products built on language models. The README says they "guard against common mistakes we've seen helping 50+ companies and teaching thousands of students."

| Skill | What it does |
| --- | --- |
| `evals-start` | Entry point that sends you to the right skill |
| `error-discovery` | Finds and groups failures in your data |
| `eval-audit` | Checks an existing evaluation setup for problems |
| `build-review-interface` | Builds a page for people to review and label traces |
| `evaluate-rag` | Measures retrieval and answer quality |
| `generate-synthetic-data` | Creates varied test inputs |
| `write-code-eval` | Writes checks for failures that code can detect |
| `write-judge-prompt` | Writes a prompt for a model to judge subjective quality |
| `validate-evaluator` | Compares a model judge with human labels |

```bash
npx skills add https://github.com/ai-evals-course/evals-skills
```

## Business and payments

### small-business (plugin)

**By Anthropic** · [Source](https://github.com/anthropics/knowledge-work-plugins/tree/main/small-business) · License: see the repository

Its README describes "44 skills spanning finance, sales, marketing, operations, and hiring, plus a router that understands plain English." It asks before anything is sent, posted or paid.

```bash
claude plugin marketplace add anthropics/knowledge-work-plugins
claude plugin install small-business@knowledge-work-plugins
```

### stripe (plugin)

**By Stripe** · [Source](https://github.com/stripe/ai) · License: MIT

Helps build and debug Stripe integrations: choosing products, Connect platforms, usage-based billing, Stripe Apps, test cards, error explanations and documentation lookup.

```bash
claude plugin install stripe@claude-plugins-official
```

## Included with Claude

**By Anthropic.** These come with the Claude apps, so there is nothing to install:

- **Documents:** `docs`, `docx`, `pdf`, `pptx`, `xlsx`, `google-workspace`
- **Research and planning:** `deep-research`, `morning`, `import-memory`
- **Browser and computer:** `built-in-browser`, `chrome-browser`, `computer-use`
- **Building:** `skill-creator`, `artifact-emulator`, `android-widget-builder`, `iphone-widget-builder`

Anthropic publishes versions of `docx`, `pdf`, `pptx`, `xlsx` and `skill-creator` in [anthropics/skills](https://github.com/anthropics/skills). Each has its own license.
