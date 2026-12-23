# skills

Agent skills by David Rhodes, grouped by content area. Each skill is one folder in the open
[Agent Skills](https://agentskills.io) format.

Skills by other authors that David uses are credited in [third-party](third-party/), with links and
install commands. Their files are not copied here.

## Skills

### Agent workflow

| Skill | What it does |
|---|---|
| [autonomy-guardrails](agent-workflow/autonomy-guardrails/) | Picks the right AI agent autonomy level for a Claude Code project, then installs the matching hooks, settings, vetted skills and CLAUDE.md checkpoints. [Eval results](agent-workflow/autonomy-guardrails/assets/eval-review.pdf). |
| [code-prompting](agent-workflow/code-prompting/) | Writes or tightens prompts, task briefs, and instruction files for coding agents so they stay short and verifiable. |
| [project-scaffold](agent-workflow/project-scaffold/) | Scaffolds a new coding project with a `CLAUDE.md` and a standard structure. |
| [promote-to-hook](agent-workflow/promote-to-hook/) | Turns a recurring manual edit rule into a Claude Code hook. |
| [skill-wizard](agent-workflow/skill-wizard/) | Walks a user through writing, testing, and publishing a new skill to a team library. |

### Security

| Skill | What it does |
|---|---|
| [github-repo-protect](security/github-repo-protect/) | Protects a GitHub repository's default branch and tidies basic repo settings with the `gh` CLI. |
| [php-flaw-checker](security/php-flaw-checker/) | Checks whether a PHP site or server is exposed to the PHP2Shell flaws. |
| [pqc-login](security/pqc-login/) | Makes login cryptography ready for quantum computers: audits and upgrades what an app already uses, or builds new email sign-in with nothing to migrate later. Weaknesses that need no quantum computer are fixed first. [Test results](security/pqc-login/evals/README.md). |
| [railway-sandbox](security/railway-sandbox/) | Runs untrusted or unfamiliar code in an isolated Railway Sandbox VM instead of locally. |
| [vercel-sandbox-agent](security/vercel-sandbox-agent/) | Runs a coding agent inside a Vercel Sandbox so unattended work cannot touch local files or credentials. |

### Search visibility

| Skill | What it does |
|---|---|
| [chatgpt-ranking-check](search-visibility/chatgpt-ranking-check/) | Audits a website for whether ChatGPT and other AI search tools and agents can find, read, and cite it. |
| [google-ai-prep](search-visibility/google-ai-prep/) | Audits a site against Google's guidance for AI Overviews and AI Mode and produces before/after changes with rationale. |
| [llm-discoverability](search-visibility/llm-discoverability/) | Makes an individual discoverable by AI tools and AI recruiting systems: schema.org Person markup, llms.txt, JSON Resume, OpenGraph. |
| [product-structured-data](search-visibility/product-structured-data/) | Generates Google-compliant JSON-LD for an ecommerce product page, or diagnoses what blocks rich result eligibility. |

### Brand and content

| Skill | What it does |
|---|---|
| [brand-naming](brand-and-content/brand-naming/) | Runs a professional naming process for a company, product, or service: brief, territories, generation, blind scoring, domain and trademark screening. |
| [linkedin-post-writer](brand-and-content/linkedin-post-writer/) | Writes LinkedIn posts in a specific author's voice from approved ideas, research, or notes. Fork it and swap in your own name and topics. |
| [site-design-rules](brand-and-content/site-design-rules/) | Reverse-engineers a website's design system and brand voice from its home page: fonts, palette, type scale, spacing, layout, buttons and tone. Produces a rules document, design tokens and a visual style guide. |

### Business and demos

| Skill | What it does |
|---|---|
| [synthetic-saas-data](business-and-demos/synthetic-saas-data/) | Generates repeatable fake SaaS data for demos and tests: accounts, users, events, tickets and NPS responses, with a planted story to find. |
| [tennessee-llc-formation](business-and-demos/tennessee-llc-formation/) | Guides someone through forming an LLC in Tennessee: filing, fees, registered agent, and the steps after approval. |

## Folder layout

```
skill-name/
├── SKILL.md        # Required: metadata and instructions, under 500 lines
├── README.md       # What it does and how to install it
├── scripts/        # Executable code
├── references/     # Docs loaded on demand
├── assets/         # Templates, schemas, images
└── evals/          # Tests for the skill
```

Only `SKILL.md` and `README.md` are in every skill. The other folders appear where a skill needs them.

## Install

**Any supported agent**, with the [skills](https://github.com/vercel-labs/skills) installer:

```bash
npx skills add dfrho/skills --skill brand-naming
```

Or copy a skill folder yourself, as below.

**Claude Code**

```bash
git clone https://github.com/dfrho/skills.git
cp -R skills/brand-and-content/brand-naming ~/.claude/skills/        # personal, all projects
cp -R skills/brand-and-content/brand-naming .claude/skills/          # one project
```

**Claude apps**: zip a skill folder and upload it under Skills in settings.

**Codex and ChatGPT desktop**: copy a skill folder into `.agents/skills/` in
your repository.

## Notes

- Most skills are tool-agnostic. `promote-to-hook`, `code-prompting` and
  `autonomy-guardrails` are written for Claude Code specifically.
- `skill-wizard` refers to a team library API that is not included here; adapt
  the publish step to wherever your team keeps skills.

## License

MIT for the skills in this repository. See [LICENSE](LICENSE). Skills listed in
[third-party](third-party/) belong to their authors and keep their own licenses.
