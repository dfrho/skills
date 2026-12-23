# linkedin-post-writer

Writes LinkedIn posts in a specific author's voice from approved ideas, research, notes, links or an X post. As shipped it writes for David Rhodes; fork it and swap in your own name, topics and readers.

It does not just stretch an X post. It rebuilds the idea for a different reader, with more room for the argument and a higher bar for substance.

## Use it when

- You have an approved idea, research or notes and want a LinkedIn post.
- You want hook options for a post.
- You want an X post or another draft rewritten for LinkedIn.

## What you get

Unless you ask for something else, exactly this, in order:

1. **Hook options**: five numbered hooks, each a different angle.
2. **Recommended hook**, by number.
3. **Post**: one polished post in plain text, ready to paste (LinkedIn does not render markdown).
4. **Why this framing**, in one sentence.

If a claim had to be cut, or thin research weakened the post, a short note follows.

## How it works

1. States the core idea in one sentence and why the reader should care.
2. Writes five hooks and picks the strongest for specificity, curiosity, credibility and relevance.
3. Drafts the post: hook, what happened, the best evidence, why it matters, and a closing insight or question.
4. Edits once for compression.
5. Checks every factual claim against your material and cuts or softens anything it does not support.

The rules it holds to:

- No emojis, no em dashes, no hashtags unless asked.
- No templated LinkedIn phrases ("Here's the thing", "Let that sink in"), engagement bait, fake anecdotes or manufactured vulnerability.
- Never invents a number, quote, source or personal experience. First-person stories appear only when you supplied them.
- If the material is too thin for a credible post, it says what is missing instead of padding.

Give it a few of your past posts and it matches their sentence length, vocabulary, humor and openings without copying phrases.

## Make it yours

In `SKILL.md`, change:

- the author's name in the `description` line and throughout;
- the four topic areas under **Mission** (as shipped: local business marketing, eCommerce, AI discoverability, and sales and solutions engineering);
- the two readers under **The reader**.

Keep the folder name and the `name:` field matching if you rename the skill.

## Requirements

None beyond the agent. Web access helps if your source material is a link.

## Install

The skill is the folder. Copy the whole `linkedin-post-writer/` folder, with `SKILL.md` at its top level, to one of these places.

**Claude Code, for you on every project**

macOS and Linux:

```bash
git clone https://github.com/dfrho/skills.git
mkdir -p ~/.claude/skills
cp -R skills/brand-and-content/linkedin-post-writer ~/.claude/skills/
```

Windows (PowerShell):

```powershell
git clone https://github.com/dfrho/skills.git
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills"
Copy-Item -Recurse skills\brand-and-content\linkedin-post-writer "$env:USERPROFILE\.claude\skills\"
```

The `.claude` folder is hidden. To open it, run `open ~/.claude/skills` on macOS (or press Cmd+Shift+. in Finder), `xdg-open ~/.claude/skills` on Linux, or `explorer "$env:USERPROFILE\.claude\skills"` on Windows (or turn on View, Show, Hidden items in File Explorer).

**Claude Code, for one project, shared with your team through git**

From the project's root folder:

```bash
mkdir -p .claude/skills
cp -R /path/to/skills/brand-and-content/linkedin-post-writer .claude/skills/
git add .claude/skills/linkedin-post-writer
```

**Check it worked**

The file should sit at `.claude/skills/linkedin-post-writer/SKILL.md`, not one folder deeper. Start a new Claude Code session, then type `/linkedin-post-writer` or ask "what skills do you have?"

**Other tools**

- Claude apps: zip the `linkedin-post-writer` folder and upload it under Skills in Settings. Make your edits before zipping.
- Codex and ChatGPT desktop: copy the folder into `.agents/skills/` in your repository.

## Files

| File | What it is |
| --- | --- |
| `SKILL.md` | The voice, rules, workflow and output format |

## Limits

- Accuracy comes before reach. It will write the most interesting version that stays true, not the most sensational one.
- Without reference posts it follows its style rules and does not guess at verbal habits.

## License

MIT. See [LICENSE](../../LICENSE).
