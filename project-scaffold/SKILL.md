---
name: project-scaffold
description: "Scaffold a new coding project with a CLAUDE.md file and standard project structure. Use this skill whenever the user wants to start a new project, initialize a codebase, set up a project directory, or asks for project scaffolding — even if they just say \"start a new project\", \"set up a repo\", \"initialize a project\", \"create project boilerplate\", or \"scaffold this for me\". Always use this skill when the user is beginning a fresh coding project and wants an opinionated starting point. Triggers on \"new project\", \"scaffold\", \"bootstrap project\", \"project setup\", \"initialize codebase\", \"create project structure\", \"start a project\", \"project template\"."
license: MIT
metadata:
  author: dfrho
  version: "1.0"
---

# Project Scaffold Skill

Scaffold a new coding project directory with a standard structure and an opinionated CLAUDE.md that establishes coding norms for any AI assistant working in the project.

---

## What This Skill Does

1. Creates a project directory with a logical structure appropriate to the stack
2. Writes a `CLAUDE.md` file with coding standards Claude should follow throughout the project
3. Optionally creates a `README.md`, `.gitignore`, and stack-specific config files
4. Initializes a local git repository and makes an initial commit
5. Prompts the user for their GitHub repo URL and pushes the initial commit
6. Prints a summary of what was created and where it was pushed

---

## Step 1: Gather Context

Before scaffolding, identify:

- **Project name** — used as the directory name (snake_case or kebab-case)
- **Stack/language** — Python, Node/TypeScript, React, Go, etc. If unclear, ask.
- **Project type** — CLI tool, API/backend service, frontend app, library, or fullstack
- **Destination path** — where to create the directory (default: current working directory or `/home/claude` if unspecified)

If any of the above is ambiguous, ask before proceeding. Don't guess the stack silently.

---

## Step 2: Create the Directory Structure

Create a minimal structure appropriate to the stack. Examples:

**Python (CLI or library)**
```
<project-name>/
├── CLAUDE.md
├── README.md
├── .gitignore
├── pyproject.toml  (or setup.py / requirements.txt)
└── src/
    └── <package_name>/
        └── __init__.py
```

**Node / TypeScript**
```
<project-name>/
├── CLAUDE.md
├── README.md
├── .gitignore
├── package.json
├── tsconfig.json   (if TypeScript)
└── src/
    └── index.ts
```

**React (Vite)**
```
<project-name>/
├── CLAUDE.md
├── README.md
├── .gitignore
├── package.json
├── vite.config.ts
└── src/
    ├── main.tsx
    └── App.tsx
```

**Generic / stack-agnostic**
```
<project-name>/
├── CLAUDE.md
├── README.md
└── .gitignore
```

Keep it minimal. Don't add files the user didn't ask for. If the stack has a standard initializer (e.g. `npm create vite`, `poetry new`), prefer running it over manually creating every file — and note that to the user.

---

## Step 3: Write CLAUDE.md

Every scaffolded project gets this exact `CLAUDE.md`. Do not alter, summarize, or paraphrase its content — write it verbatim:

````markdown
## How to Code

### 1. Think Before Coding

*Don't assume. Don't hide confusion. Surface tradeoffs.*

Before implementing:

- State your assumptions explicitly. If uncertain, ask.
- Use the /frontend-design skill for frontend design decisioning.
- If multiple interpretations exist, present them — don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

### 2. Simplicity First

*Minimum code that solves the problem. Nothing speculative.*

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.
- Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

### 3. Surgical Changes

*Touch only what you must. Clean up only your own mess.*

When editing existing code:

- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it — don't delete it.

When your changes create orphans:

- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

### 4. Goal-Driven Execution

*Define success criteria. Loop until verified.*

Transform tasks into verifiable goals:

- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:

1. [Step 1] → verify: [check]
2. [Step 2] → verify: [check]
3. [Step 3] → verify: [check]

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.
````

---

## Step 4: Write README.md

Write a minimal README with:
- Project name as H1
- One-sentence description (ask the user if not provided)
- A `## Getting Started` section with stack-appropriate setup steps (install deps, run, test)

Keep it short. Leave TODOs for sections the user should fill in themselves (e.g. `## Usage`, `## Contributing`).

---

## Step 5: Write .gitignore

Use a standard `.gitignore` appropriate to the detected stack. Include at minimum:
- OS files (`*.DS_Store`, `Thumbs.db`)
- Editor files (`.vscode/`, `.idea/`, `*.swp`)
- Stack-specific build artifacts and dependency directories (e.g. `node_modules/`, `dist/`, `__pycache__/`, `.venv/`, `*.egg-info`)

---

## Step 6: Initialize Git and Make Initial Commit

Once all files are written, initialize a git repo and commit everything:

```bash
cd <project-name>
git init
git add .
git commit -m "Initial scaffold"
```

Use `main` as the default branch:

```bash
git branch -M main
```

If `git` is not available in the environment, tell the user and skip Steps 6 and 7.

---

## Step 7: Push to GitHub

Ask the user explicitly:

> "Do you have a GitHub repo ready for this project? If so, paste the remote URL (e.g. `https://github.com/you/your-repo.git`) and I'll push the initial commit."

Wait for their response. Do not proceed with any push until they provide the URL in the chat.

Once the user provides the URL:

1. Validate it looks like a GitHub remote (starts with `https://github.com/` or `git@github.com:`). If it doesn't, flag it and ask them to confirm.
2. Add the remote and push:

```bash
git remote add origin <url-provided-by-user>
git push -u origin main
```

3. If the push fails with an authentication error, do not retry or attempt to handle credentials. Tell the user:

> "The push failed with an auth error. Make sure you're authenticated with GitHub in this environment (e.g. via `gh auth login` or an SSH key) and then run `git push -u origin main` from the project directory."

4. If the push fails because the remote already has commits (non-fast-forward), do not force push. Tell the user:

> "The remote has existing commits that would be overwritten. Run `git pull origin main --rebase` first if you want to reconcile, or push manually with `--force` if you're sure the remote should be replaced."

If the user says they don't have a repo yet or want to skip, acknowledge and move on to Step 8.

---

## Step 8: Summarize Output

After completing all steps, print a summary:

```
Scaffolded: <project-name>/
  CLAUDE.md          — coding norms for AI assistants
  README.md          — project overview and setup
  .gitignore         — standard <stack> ignores
  src/               — source code directory
  <other files>      — ...

Git: initialized, initial commit made
Remote: pushed to <url>  (or: skipped — no remote provided)
```

If you ran a tool like `npm create vite` or `poetry new`, note that and list what was added on top of it.

---

## Notes and Edge Cases

- If the destination path already exists and is non-empty, warn the user before writing anything. Don't overwrite without confirmation.
- If the user provides a CLAUDE.md already or says "use my own CLAUDE.md", skip Step 3.
- If the user asks for a monorepo or multi-package structure, create a root `CLAUDE.md` and stub `packages/` directories, then ask if they want per-package scaffolding.
- Stack config files (e.g. `tsconfig.json`, `pyproject.toml`) should use sensible defaults, but note they may need adjustment.
- Next.js 16 or later: if the global CSS sets `scroll-behavior: smooth`, add `data-scroll-behavior="smooth"` to `<html>` in the root layout. Without it, the scroll reset on a route change animates and pages can open part way down, under a sticky header.
- Never attempt to create a GitHub repo on the user's behalf via the GitHub API or CLI. The repo must already exist. If the user asks you to create one, direct them to do it at github.com/new first.