---
name: "code-prompting"
description: "Use when writing, rewriting, or simplifying a prompt, task brief, CLAUDE.md, or skill instructions for Claude, especially coding work, so they stay short, context-rich, and verifiable."
license: MIT
metadata:
  author: dfrho
  version: "1.0"
---

# Code Prompting

Current Claude models do better with a plain request plus good context than with long rule lists. Use this skill to write a new prompt or to slim down an existing one.

## Writing a prompt

1. **State the request plainly.** Brief Claude like a capable coworker: one or two sentences on what you want and why.
2. **Give context the model cannot infer.** Files or repo areas involved, stack and versions, allowed or banned libraries, who uses the output, what has already been tried and failed.
3. **Attach an example of the outcome** when one exists: a sample function, an existing test, a past PR, the exact output format.
4. **Invite questions.** "If scope or constraints are unclear, ask before starting."
5. **Define done as binary checks** (see Verification).

Leave out: role assignments ("You are a senior engineer"), long numbered rule lists, ALL-CAPS emphasis, and generic "check your work" lines. The model already self-reviews; these add cost, rarely improve output, and can over-constrain it.

## Verification

Replace vague quality language with yes/no criteria the model can actually test.

Weak: "Make sure the code is clean and well tested."

Strong:
- All existing tests pass (test command exits 0)
- New function has unit tests for empty input, null, and max size
- No new dependencies added
- Public API signatures unchanged

Ask Claude to report each check with evidence (command output, file and line). For high-stakes work, open a fresh session, give it only the result and the same checklist, and ask for a critique, so the work is not grading itself.

## Choosing effort level

Match effort to how much steering the task needs:

- **Low:** brainstorming, quick sketches, questions about code, trivial fixes.
- **Medium (default):** routine work such as refactors, format conversions, standard tests.
- **High:** verification is critical or edge cases are likely (parsers, auth, migrations, anything touching money).
- **Extra high:** long multi-step work across many files or large data sets.
- **Max:** hard problems Claude should work through end to end without you.

Higher effort means Claude makes more assumptions on your behalf, so pair it with sharper done criteria.

## Simplifying existing instructions (CLAUDE.md, skills, system prompts)

1. Read the file in full.
2. For each rule ask: Would Claude do this anyway? Is it specific to this project? Does it state a goal or micro-manage a step? Delete defaults and micro-management. Keep project facts, hard constraints, and goals.
3. Rewrite surviving commands as context where possible ("main auto-deploys to Vercel" instead of "NEVER push to main without...").
4. Move long examples into separate referenced files.
5. Present the simplified version plus a short list of what was removed and why. Let the user approve before overwriting.

A good CLAUDE.md is mostly facts: stack, build/test/lint commands, conventions that differ from common defaults, and things never to touch. Aim for a large cut in length with no loss of project-specific information.

## Context hygiene

- Use a new session for unrelated tasks; long contexts cost more and dilute focus.
- When a session gets long, ask for a handoff summary (goal, decisions, current state, files touched, next steps) and continue in a fresh session from it.
- After a long idle gap, resuming from a handoff in a fresh session is often cheaper than reloading the old one.

## Prompt template

```
[What I want, in one or two sentences, and why.]

Context:
- [files, stack, constraints, prior attempts]

Example of what good looks like:
[paste or path]

Done when:
- [ ] [binary check]
- [ ] [binary check]

Ask me if anything is unclear before starting. Report each done check with evidence.
```