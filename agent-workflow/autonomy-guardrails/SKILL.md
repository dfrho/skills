---
name: autonomy-guardrails
description: Set up a coding project for a chosen level of AI agent autonomy in Claude Code. Quizzes the user on blast radius, tests, spec maturity and how they want agents to run, recommends an autonomy level (1-2 review every line, 3 YOLO, Ralph loop, 6 parallel agents, 7 agents running agents), then installs the matching hooks, settings, a pre-vetted set of skills.sh skills, agent definitions and spec files, and writes a CLAUDE.md section with checkpoints that make Claude stop, ask or coach at the right moments. Re-run it to audit a project or climb or drop a level. Use this whenever someone is starting or hardening a project for agentic coding, mentions autonomy levels, YOLO mode, Ralph loops, agent teams, guardrails, hooks for safety, "make it safe to let Claude run unattended", or wants a CLAUDE.md that enforces specs, tests and boundaries, even if they don't say "guardrails".
license: MIT
metadata:
  author: dfrho
  version: "1.0"
---

# Autonomy Guardrails

This skill turns one idea into a working project setup: **a higher autonomy level is only worth it when your spec, tests and guardrails can catch what you no longer review line by line.** Every rung trades direct control for throughput, so the level is an exchange rate, not a skill badge. Your job is to find the rung the project can actually support, put that rung's guardrails in place as files the project keeps, and leave behind a CLAUDE.md that keeps Claude honest for the rest of the project.

Two principles shape everything below:

- **Anything that must always happen should not depend on the model remembering to do it.** That is what hooks are for. If a rule can be checked by a script, make it a hook; CLAUDE.md is for judgment calls.
- **Humans own the front and the back of the work, agents own the middle.** The setup should push the user toward thinking first (spec, grill session) and reviewing after (tests, reviewer, human merge).

Target: Claude Code only. Everything is written into the project (`.claude/`, `CLAUDE.md`, `docs/spec/`) so it is committed and shared with the team.

## What this skill does

`/autonomy-guardrails` works out how much freedom Claude can safely have on a project, then puts the guardrails for that level into the project itself so they stay in force for the rest of its life. Use this section to explain the skill when a user asks what it does; the Workflow below has the detailed steps.

**On a project's first run:**

1. **Looks at the repo before asking anything.** It finds:
   - the language, the test command and whether the tests actually run;
   - CI, the formatter and the current branch;
   - risky code such as auth, billing or migrations;
   - secret files tracked in git, and generated files.

   It runs the tests once, because a test command that crashes counts as having no tests.
2. **Quizzes the user.** Four questions:
   - how they want agents to run, from watching every step to scripted CI jobs;
   - the riskiest code agents will touch;
   - how strong the tests are;
   - how far along the spec is.

   Then one follow-up: what would have to be true before they'd trust the next level up.
3. **Recommends a level.** It takes the lower of what the user wants and what the tests and risk can support, and explains why. For example: "you want an overnight loop, but billing has only unit tests, so Level 3, and here's what would unlock the loop." If the answers contradict the repo, the repo wins. A blanket "approve everything" doesn't override gaps the user hasn't seen. An explicit override like "I want 6 anyway, I know the risks" is honored and logged.
4. **Shows the full file plan** and waits for a yes.
5. **Offers vetted skills.** It proposes a few skills from a list reviewed when this skill was built, with a one-line summary and any warning for each, and installs only the ones the user picks.
6. **Writes the guardrails into the project**, adding more at each level (each level keeps everything below it):
   - **Every level:**
     - a hook that blocks reading secrets, editing generated files, pushing to main or release branches, force pushes and `git reset --hard`;
     - a formatter hook;
     - spec, plan, decisions and glossary files;
     - a CLAUDE.md section.
   - **Level 3:** tests must pass before any commit, a limited list of allowed commands, and a sandbox config.
   - **Overnight loop:** a loop script with an iteration cap and a reflection step after each failure. It refuses to run outside the sandbox.
   - **Level 6:** a reviewer agent that can't edit files, and a lessons file that a human approves before anything in it becomes a rule.
   - **Level 7:** a fan-out script that tries 3 files before running on everything, and an example PR-review bot that can comment but not merge.
7. **Tests its own work.** It feeds the hook sample actions to confirm what it blocks and allows, runs the tests, then tells the user what's still needed to reach the next level.

**What the CLAUDE.md section does from then on:** it sets Always / Ask first / Never rules. It also makes Claude stop and ask the user when:
- a spec has no testable success criteria;
- a change would touch risky code that has no tests;
- the same fix has failed twice;
- the user asks to skip tests or move faster than the level allows;
- work reaches a merge, deploy or anything else that can't be undone.

The coaching gives its reason once, then follows the user's decision and records it in DECISIONS.md.

**Running it again** audits the project. It reports anything that has drifted, such as a hook removed or tests now failing. Then it moves the project up or down one level at a time, adding only the files the new level needs.

Anything a script can check is enforced by a hook rather than left to Claude remembering a rule. The hooks block commands by matching patterns, so they're a safety net, not a security boundary; that's why unattended levels also get the sandbox.

## The ladder this skill uses

| Level | Name | Who verifies | Typical run style |
| --- | --- | --- | --- |
| 1-2 | Review every line | The user, per step | Agent asks permission at each step |
| 3-5 | YOLO, single agent | Test suite and hooks | Agent runs without per-step approval, user nearby |
| 3L | Ralph loop | Tests per iteration | Fresh agent per task in a loop, often overnight, in a sandbox |
| 6 | Parallel agents / teams | Reviewer agent and analyzers | 3 to 5 agents at once |
| 7 | Agents running agents | Tests as merge gate, human at merge | `claude -p` fan-outs, cron and CI jobs |

Levels 4 and 5 (longer or wider single-agent runs) get the Level 3 guardrails; add Level 6 items as runs get longer or wider. Each level includes everything below it.

## Workflow

Work through these steps in order. Tell the user in one line which step you are on; keep narration short.

### Step 0: Setup or re-level?

Look for a `CLAUDE.md` containing `<!-- autonomy-guardrails:start`. If it exists, this is a **re-level / audit** run: read the current level from the marker and `.claude/guardrails/config.json`, then go to "Re-levelling and audits" at the end. Otherwise continue with a fresh setup.

If the user's message already answers some quiz questions or names a level, use those answers and only ask what's missing. If nobody is available to answer (a scheduled or headless run), take the most conservative reasonable reading, say which you took, and do not install third-party skills.

### Step 1: Inventory the repo

Before asking anything, learn what is there, so the quiz can challenge optimistic answers with facts. Collect:

- Language and package manager: `package.json` (npm/pnpm/yarn/bun from the lockfile), `pyproject.toml`/`requirements.txt`, `go.mod`, `Cargo.toml`, `Gemfile`, etc.
- Test command and test count. Look at `scripts.test`, `pytest` config, `go test ./...`, `cargo test`. Count test files roughly (`*test*`, `*spec*`, `tests/`). Run the test command once if it is cheap and safe, and note pass/fail. A test command that crashes, or runs zero tests, counts as "little or none" for the quiz no matter how many test files exist, because a net that never runs catches nothing. If a small fix makes it run (a wrong path, a glob), offer it as the first item in the plan.
- Formatter and linter: prettier, biome, eslint, ruff, black, gofmt, rustfmt.
- CI: `.github/workflows/`, other CI configs.
- Version control: git, or jj (`.jj/`).
- Existing `CLAUDE.md`, `.claude/settings.json`, `.claude/hooks/`, `.claude/skills/`, `.claude/agents/`, `docs/spec/`.
- High blast-radius areas: paths whose names suggest auth, billing, payments, migrations, secrets, infra, PII (`auth/`, `billing/`, `payments/`, `migrations/`, `infra/`, `terraform/`).
- Secret-looking files: `.env*`, `*.pem`, `credentials*`, `*.key`. Check whether any are tracked: `git ls-files | grep -E '(^|/)\.env($|\.)|\.pem$|\.key$|credentials'`. Don't open them. If one is tracked, say so at the top of your reply: the user should rotate those secrets, run `git rm --cached <file>`, add it to `.gitignore`, and scrub history if the repo was ever pushed. These are the user's steps, not yours.
- Current branch and default branch (`git branch --show-current`), so protected-branch rules name the right branches (main, master, plus any release or deploy branch mentioned in docs or CLAUDE.md).
- Generated files: `dist/`, `build/`, `*.gen.*`, `*_pb2.py`, lockfiles, `__generated__/`.
- `python3 --version` (the hook scripts below use Python 3 standard library only).

Summarize the inventory in 4 to 6 lines for the user before the quiz.

### Step 2: The quiz

Use AskUserQuestion (one call, four questions). Each question must stand on its own, because the user may see only the dialog. Mention a relevant inventory fact in the question when it helps ("I found 4 test files and no CI").

1. **How do you want agents to run on this project?** Watch every step / Let it run while I'm nearby / Overnight loop working through a task list / Several agents in parallel / Scripted fan-outs, cron or CI jobs.
2. **What's the worst code the agents will touch?** Docs, prototypes or throwaway code / Internal tool / Customer-facing app / Auth, payments, data migrations or personal data.
3. **How strong is the test safety net for the code agents will change?** Little or none / Some unit tests / Solid unit and integration tests running in CI / I'd bet my weekend on them.
4. **How far along is the spec?** Just an idea / Rough README or notes / Written spec with testable success criteria.

Then ask one short follow-up in plain text: **"What would have to be true about your tests before you'd trust the next rung up?"** If they can't answer, that is the lecture's signal that they are at the right rung already; say so kindly and use it to cap the recommendation.

### Step 3: Recommend a level

Compute two numbers and take the lower:

- **Desired** from question 1: watch = 2, nearby = 3, overnight = 3L, parallel = 6, scripted = 7.
- **Ceiling** from the safety net:
  - Tests little or none: 2.
  - Some unit tests: 3.
  - Solid tests in CI: 6.
  - Bet-my-weekend tests: 7.
  - Auth, payments, migrations or personal data in scope: lower the ceiling to 3, unless tests are bet-my-weekend (then 6).
  - Spec is "just an idea": anything above 3 (3L, 6, 7) waits until a spec with testable success criteria exists. Offer to run the grill session and draft `docs/spec/SPEC.md` as part of setup; once it exists, the cap lifts.
  - If the inventory contradicts an answer (they said solid tests, you found three test files and no CI, or the test command crashes), use the inventory and say why.

**Approval doesn't cover gaps the user hasn't seen.** A blanket "approve whatever you show" or "accept your plan" approves the plan, not a level above the ceiling. If the user asked for a level above the ceiling because their answers contradicted the repo, show them the specific gaps and ask whether they want to override. If nobody is available to answer, stay at the ceiling, fix what's safe at that level, and tell them the exact words to use next time to override ("override to 6, I know about <the gaps>"). An explicit override that names the level after the gaps are known ("I want 6 anyway, I know the risks") does count: honor it and record it.

Order for comparison: 2 < 3 < 3L < 6 < 7.

Present the recommendation in this shape:

```
Recommended level: 3 (YOLO, single agent)
Why: you want overnight loops (3L), but billing/ is in scope and tests are unit-only, which caps you at 3.
What would unlock 3L: integration tests around billing/ running in CI, and a SPEC.md with testable success criteria.
```

Then ask the user to accept or pick a different level. If they pick higher than the ceiling, respect it, but say plainly what will be missing and record the choice and the reason in `docs/spec/DECISIONS.md`. That record is the coaching: future sessions will see it.

### Step 4: Show the plan, then confirm

List every file you will create or change, grouped as "new" and "changed (merge)", plus the third-party skills you'd propose from the vetted list (Step 5). Wait for a yes before writing. Never overwrite existing files: merge JSON, append to CLAUDE.md inside the marker block, and skip spec files that already exist.

### Step 5: Third-party skills (propose, confirm, install)

Third-party skills are code and instructions you didn't write, running with the agent's permissions, so treat them like npm packages. The list below was reviewed when this skill was built (November 2026; mattpocock/skills at commit `bbadaa631c37af594e5a05c9cefacd9956136b18`, obra/superpowers at commit `22f0b463e7a5e579904dd6211a520321035526f7`). Don't browse skills.sh or re-review them during setup: propose from this list, using the summaries here.

1. Pick the rows that fit the chosen level (each level includes the rows below it). Two to five skills is plenty.
2. Show them to the user with the one-line summary and any flag, and ask which to install (multi-select).
3. Install only the approved ones, project-scoped, from the reviewed commit:
   `npx skills add https://github.com/<owner>/<repo>/tree/<commit>/<path> -a claude-code -y`
   If the CLI rejects the pinned URL, fall back to `npx skills add <owner>/<repo> --skill <name> -a claude-code -y` and tell the user that version isn't the reviewed one.
4. If the user asks for a skill not on this list, say it hasn't been reviewed and let them decide; don't vet it yourself during setup.

| Level | Skill (install path) | What it does | Flag |
| --- | --- | --- | --- |
| All | `mattpocock/skills` `skills/productivity/grill-me` + `skills/productivity/grilling` | The "grill me" interview before code; `grill-me` just calls `grilling`, so install both | none |
| All | `mattpocock/skills` `skills/engineering/domain-modeling` | Maintains GLOSSARY.md and decision records | none |
| All | `mattpocock/skills` `skills/engineering/tdd` | Red-green-refactor and integration tests; short | none |
| 3+ | `obra/superpowers` `skills/verification-before-completion` | Run checks and show output before claiming done | none |
| 3+ | `obra/superpowers` `skills/systematic-debugging` | Find root cause before proposing fixes; bundles a test-pollution bisect script | none |
| 6+ | `obra/superpowers` `skills/dispatching-parallel-agents` | Splits independent tasks across agents | none |
| 6+ | `obra/superpowers` `skills/using-git-worktrees` | One isolated worktree per agent | Runs `npm install` / `pip install` in each new worktree |
| 6+ optional | `mattpocock/skills` `skills/engineering/to-tickets` + `skills/engineering/setup-matt-pocock-skills` | Mirrors PLAN.md tasks to GitHub issues for overnight agents | Setup may add a git remote and create GitHub labels; only if the user wants issues |

Reviewed and left out, so you can answer if asked: `to-spec` (publishes specs to an issue tracker instead of `docs/spec/`), `code-review` (needs the issue-tracker setup; the reviewer agent covers it), `writing-plans` and `executing-plans` (depend on `subagent-driven-development`; the loop prompts cover planning), `git-guardrails-claude-code` (duplicates guard.py).

### Step 6: Write the files

Write what the plan listed, using the templates in "File templates" below. Per level:

**Every level (baseline)**

- `.claude/guardrails/config.json`: level, test command, formatters, never-do rules.
- `.claude/hooks/guard.py` (PreToolUse): blocks reading secret paths, editing generated or protected files, and never-do commands; at level 3+ runs tests before `git commit`.
- `.claude/hooks/format.py` (PostToolUse): runs the detected formatter on edited files. Skip if no formatter.
- `.claude/settings.json`: merge in the hooks and `permissions.deny` entries.
- `docs/spec/SPEC.md`, `docs/spec/PLAN.md`, `docs/spec/DECISIONS.md`, `docs/spec/GLOSSARY.md` if missing.
- `CLAUDE.md`: the guardrails section (template below), filled for this level.

**Level 3-5 adds**

- `test_before_commit: true` in config (only if the test command currently passes; otherwise leave false and add "make tests pass" to PLAN.md, because a hook that always fails just teaches people to remove it).
- `permissions.allow` scoped to this project's test, lint, format, build and local git commands. No network tools, no deploy, no push.
- `.devcontainer/devcontainer.json` sandbox. Write the config; don't install Docker or anything else.
- A note in CLAUDE.md recommending Jujutsu (`brew install jj`, then `jj git init --colocate`) so mistakes are undoable. Recommend only; don't install.

**Level 3L adds**

- `scripts/agent/ralph.sh` with MAX_ITERATIONS and a sandbox check, `scripts/agent/PROMPT_build.md`, `scripts/agent/PROMPT_plan.md`, `REFLECTION.md`.

**Level 6 adds**

- `.claude/agents/reviewer.md`: read-only reviewer on a stronger model, about one per three or four builders.
- `REFLECTION.md` if not already there.
- For TypeScript/JavaScript, recommend Fallow for module-graph checks (dead code, circular deps, boundary violations) in CLAUDE.md. Recommend only.
- Offer GitHub issue mirroring via `to-tickets` if approved in Step 5.

**Level 7 adds**

- `scripts/agent/fanout.sh`: sample-first fan-out with per-call `--allowedTools` and OK/FAIL results.
- `.github/workflows/claude-pr-review.yml`: an example read-only PR review job, `workflow_dispatch` only until the user turns on a trigger. Explain that it needs an `ANTHROPIC_API_KEY` repo secret, which the user adds themselves.

Make scripts executable (`chmod +x`).

### Step 7: Verify

Show the user what you checked. Don't claim a guardrail works until you have run it.

1. `python3 -m py_compile .claude/hooks/*.py`
2. `python3 -c "import json;json.load(open('.claude/settings.json'));json.load(open('.claude/guardrails/config.json'))"`
3. Feed guard.py sample tool calls and confirm the exit codes (2 = blocked, 0 = allowed):
   ```bash
   cd <project root>
   echo '{"tool_name":"Bash","tool_input":{"command":"git push origin main"}}' | CLAUDE_PROJECT_DIR=$PWD python3 .claude/hooks/guard.py; echo "exit $?"
   echo '{"tool_name":"Read","tool_input":{"file_path":"'"$HOME"'/.ssh/id_rsa"}}' | CLAUDE_PROJECT_DIR=$PWD python3 .claude/hooks/guard.py; echo "exit $?"
   echo '{"tool_name":"Bash","tool_input":{"command":"ls"}}' | CLAUDE_PROJECT_DIR=$PWD python3 .claude/hooks/guard.py; echo "exit $?"
   ```
   Expected: 2, 2, 0. Add one check for a never-edit path the project actually has, and, if the current branch is protected, one for a bare `git push` (expected 2).
4. Run the test command once and report the result.
5. Tell the user to restart Claude Code (or run `/hooks`) so the new hooks load.

### Step 8: Hand off

Finish with: the level and why in one line, what was installed (a short list), what's still open (unchecked items to reach the next rung), and the one thing the user should do next (usually: run the grill session and fill SPEC.md success criteria). Remind them to re-run `/autonomy-guardrails` when they want to climb.

## Coaching style

The user may be new to agentic coding or very experienced; match their vocabulary. When you push back, give the reason once, briefly, tied to a concrete risk in their project ("billing/ has no integration tests, so at Level 6 a bad change there would reach review only as a summary"). Then respect their decision and record it. Don't repeat the same warning in later turns.

## Re-levelling and audits

When CLAUDE.md already has the marker:

1. Read the current level and config. Re-run the inventory (Step 1).
2. Audit: for the current level, check each guardrail is still present and working (run the Step 7 checks). Report drift: hooks removed, `test_before_commit` turned off, tests failing, spec missing success criteria, REFLECTION.md lessons never reviewed.
3. Ask what they want: stay and fix drift, climb one rung, or drop a rung.
4. To climb: check the next level's prerequisites (the ceiling rules in Step 3 and the user's own answer to "what would have to be true"). If they're not met, say which aren't and offer to work on them first. Climbing is one rung at a time, so changes can be measured.
5. Write only the delta, update the marker and config level, and add a DECISIONS.md entry with the date and reason.

## File templates

The templates are files in this skill's `assets/` folder. Read each one you need, fill placeholders in `{braces}` from the inventory, and write the result to the target path in the project. Keep comments; they explain the why to future readers.

| Template | Target path in the project | Level |
| --- | --- | --- |
| `assets/guardrails-config.json` | `.claude/guardrails/config.json` | All |
| `assets/guard.py` | `.claude/hooks/guard.py` | All |
| `assets/format.py` | `.claude/hooks/format.py` | All, if there is a formatter |
| `assets/settings.json` | `.claude/settings.json` (merge, don't replace) | All |
| `assets/claude-md-section.md` | `CLAUDE.md` guardrails section | All |
| `assets/SPEC.md` | `docs/spec/SPEC.md` (only if missing) | All |
| `assets/devcontainer.json` | `.devcontainer/devcontainer.json` | 3+ |
| `assets/ralph.sh` | `scripts/agent/ralph.sh` | 3L+ |
| `assets/PROMPT_build.md` | `scripts/agent/PROMPT_build.md` | 3L+ |
| `assets/PROMPT_plan.md` | `scripts/agent/PROMPT_plan.md` | 3L+ |
| `assets/reviewer.md` | `.claude/agents/reviewer.md` | 6+ |
| `assets/fanout.sh` | `scripts/agent/fanout.sh` | 7 |
| `assets/claude-pr-review.yml` | `.github/workflows/claude-pr-review.yml` (example) | 7 |

Notes for filling them in:

- **`config.json`**: add project-specific never-do commands the user names (deploy commands, `terraform apply`, production database URLs).
- **`settings.json`**: if the user already has hooks for the same events, append to the arrays rather than replacing them.
- **`CLAUDE.md` section**: append inside the markers (or create CLAUDE.md with only this section). Include only the parts for the chosen level and below. Fill boundaries from the user's answers plus the defaults.
- **`devcontainer.json`**: note in the hand-off that this container has no access to the host's home folder or production credentials; pass in only scoped, short-lived tokens for the task.
- **`ralph.sh`**: hooks still run in this mode, which is why they matter more than CLAUDE.md here.
- **`reviewer.md`**: tell the user that Bash is needed to run tests, so read-only is enforced by the prompt and by the guard hook, not by the tool list alone.
- **`claude-pr-review.yml`**: the bot can list, view and comment. It can't merge; a human does.

These starters are short enough to write directly, only if missing:

- `docs/spec/PLAN.md`: `# Plan` then `- [ ]` tasks, each small enough for one iteration and linked to a success criterion.
- `docs/spec/DECISIONS.md`: `# Decisions` then entries `## {YYYY-MM-DD}: {decision}` with context and reason. Add the first entry: the chosen autonomy level and why.
- `docs/spec/GLOSSARY.md`: `# Glossary` with a two-column table, business term and code term.
- `REFLECTION.md` (Level 3L+): `# Reflection` with sections `## Proposed lessons (agents write here)` and `## Approved (human merged into CLAUDE.md)`.
