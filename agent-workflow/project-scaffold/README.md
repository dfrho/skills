# project-scaffold

Scaffolds a new coding project with a standard structure for its stack and an opinionated `CLAUDE.md` that sets coding norms for any AI assistant working in it, then makes the first commit and, if you want, pushes it to GitHub.

## Use it when

- You are starting a new project, repo or codebase.
- You want an opinionated starting point instead of an empty folder.
- You want every new project to begin with the same `CLAUDE.md` rules.

## What you get

- A project folder with a minimal structure for the stack: Python, Node or TypeScript, React with Vite, or a generic layout.
- `CLAUDE.md` with four coding norms: think before coding, simplicity first, surgical changes, and goal-driven execution with success criteria.
- A short `README.md` with a Getting Started section, and a `.gitignore` for the stack.
- A git repo on `main` with an initial commit.
- Optionally, that commit pushed to a GitHub repo you already created.
- A summary of every file created and where it was pushed.

## How it works

1. Asks for the project name, stack, project type (CLI, API, frontend, library or full stack) and destination, if not clear. It does not guess the stack.
2. Creates the folder structure, running the stack's own initializer (such as `npm create vite` or `poetry new`) where one exists.
3. Writes the `CLAUDE.md` verbatim, then the README and `.gitignore`.
4. Runs `git init`, commits and names the branch `main`.
5. Asks for your GitHub remote URL and pushes only after you paste it.

## Requirements

- Git, for the initial commit.
- A GitHub repository you have already created at github.com/new, if you want it pushed. The skill never creates repositories.
- Git credentials already set up (`gh auth login` or an SSH key) for the push.
- The tooling for your stack, such as Node.js or Python, if it runs an initializer.

## Install

The skill is the folder. Copy the whole `project-scaffold/` folder, with `SKILL.md` at its top level, to one of these places.

**Claude Code, for you on every project** (the usual choice, since this skill starts new projects)

macOS and Linux:

```bash
git clone https://github.com/dfrho/skills.git
mkdir -p ~/.claude/skills
cp -R skills/agent-workflow/project-scaffold ~/.claude/skills/
```

Windows (PowerShell):

```powershell
git clone https://github.com/dfrho/skills.git
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills"
Copy-Item -Recurse skills\agent-workflow\project-scaffold "$env:USERPROFILE\.claude\skills\"
```

The `.claude` folder is hidden. To open it, run `open ~/.claude/skills` on macOS (or press Cmd+Shift+. in Finder), `xdg-open ~/.claude/skills` on Linux, or `explorer "$env:USERPROFILE\.claude\skills"` on Windows (or turn on View, Show, Hidden items in File Explorer).

**Claude Code, for one project, shared with your team through git**

From the project's root folder:

```bash
mkdir -p .claude/skills
cp -R /path/to/skills/agent-workflow/project-scaffold .claude/skills/
git add .claude/skills/project-scaffold
```

**Check it worked**

The file should sit at `.claude/skills/project-scaffold/SKILL.md`, not one folder deeper. Start a new Claude Code session, then type `/project-scaffold` or ask "what skills do you have?"

**Other tools**

- Codex and ChatGPT desktop: copy the folder into `.agents/skills/` in your repository. The tool must be able to write files and run git.

## Files

| File | What it is |
| --- | --- |
| `SKILL.md` | The steps, folder layouts per stack, and the exact `CLAUDE.md` it writes |

## Limits

- It warns and asks before writing into a folder that is not empty.
- It never force-pushes. If the remote already has commits, it stops and tells you how to reconcile.
- If the push fails on authentication, it does not handle credentials; it tells you how to sign in and push yourself.
- To use your own `CLAUDE.md` instead, say so and it skips that step.
- The `CLAUDE.md` refers to a `/frontend-design` skill for frontend design decisions. Install one, or edit that line in `SKILL.md`.

## License

MIT. See [LICENSE](../../LICENSE).
