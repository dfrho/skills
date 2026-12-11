# skills

Agent skills by David Rhodes. Each folder is one skill in the open
[Agent Skills](https://agentskills.io) format: a `SKILL.md` with `name` and
`description` frontmatter, plus optional `scripts/` and `references/`.

## Skills

| Skill | What it does |
|---|---|
| [autonomy-guardrails](autonomy-guardrails/) | Picks the right AI agent autonomy level for a Claude Code project, then installs the matching hooks, settings, vetted skills and CLAUDE.md checkpoints. [Eval results](autonomy-guardrails/eval-review.pdf). |
| [brand-naming](brand-naming/) | Runs a professional naming process for a company, product, or service: brief, territories, generation, blind scoring, domain and trademark screening. |
| [chatgpt-ranking-check](chatgpt-ranking-check/) | Audits a website for whether ChatGPT and other AI search tools and agents can find, read, and cite it. |
| [code-prompting](code-prompting/) | Writes or tightens prompts, task briefs, and instruction files for coding agents so they stay short and verifiable. |
| [github-repo-protect](github-repo-protect/) | Protects a GitHub repository's default branch and tidies basic repo settings with the `gh` CLI. |
| [google-ai-prep](google-ai-prep/) | Audits a site against Google's guidance for AI Overviews and AI Mode and produces before/after changes with rationale. |
| [linkedin-post-writer](linkedin-post-writer/) | Writes LinkedIn posts in a specific author's voice from approved ideas, research, or notes. Fork it and swap in your own name and topics. |
| [llm-discoverability](llm-discoverability/) | Makes an individual discoverable by AI tools and AI recruiting systems: schema.org Person markup, llms.txt, JSON Resume, OpenGraph. |
| [php-flaw-checker](php-flaw-checker/) | Checks whether a PHP site or server is exposed to the PHP2Shell flaws. |
| [pqc-login](pqc-login/) | Makes login cryptography ready for quantum computers: audits and upgrades what an app already uses, or builds new email sign-in with nothing to migrate later. Weaknesses that need no quantum computer are fixed first. [Test results](pqc-login/evals/README.md). |
| [product-structured-data](product-structured-data/) | Generates Google-compliant JSON-LD for an ecommerce product page, or diagnoses what blocks rich result eligibility. |
| [project-scaffold](project-scaffold/) | Scaffolds a new coding project with a `CLAUDE.md` and a standard structure. |
| [promote-to-hook](promote-to-hook/) | Turns a recurring manual edit rule into a Claude Code hook. |
| [railway-sandbox](railway-sandbox/) | Runs untrusted or unfamiliar code in an isolated Railway Sandbox VM instead of locally. |
| [site-design-rules](site-design-rules/) | Reverse-engineers a website's design system and brand voice from its home page: fonts, palette, type scale, spacing, layout, buttons and tone. Produces a rules document, design tokens and a visual style guide. |
| [skill-wizard](skill-wizard/) | Walks a user through writing, testing, and publishing a new skill to a team library. |
| [vercel-sandbox-agent](vercel-sandbox-agent/) | Runs a coding agent inside a Vercel Sandbox so unattended work cannot touch local files or credentials. |

## Install

Copy any skill folder into the skills directory your tool reads.

**Claude Code**

```bash
git clone https://github.com/dfrho/skills.git
cp -R skills/brand-naming ~/.claude/skills/        # personal, all projects
cp -R skills/brand-naming .claude/skills/          # one project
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

MIT. See [LICENSE](LICENSE).
