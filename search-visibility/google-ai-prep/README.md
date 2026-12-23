# google-ai-prep

Audits a website, from a live URL or a local repo, against what Google has said in writing about how AI Overviews and AI Mode pick the pages they cite. Produces an editable document of before and after changes, each with a reason and an approval checkbox.

Google says these features run on its core ranking and quality systems, so there is no separate AI formula. Every item in the audit traces to Google's own guidance; anything else is labeled as outside it.

## Use it when

- You want a site ready for, cited in or showing up in Google's AI answers.
- Someone is selling you a secret AI ranking formula and you want to know what Google actually asks for.
- An AI Overview gets your business wrong and you want the fix.

## What you get

One editable document, written for a small business owner or their web person:

- A short summary and how to use the document.
- **Proposed changes**, one per item, ordered by impact: where, which check, priority, the exact Before, a ready-to-ship After, and why, with a `- [ ] Approve this change` box.
- **Checks only you can do** in Search Console and Google Business Profile.
- What already passes, what could not be verified, and what the audit does not cover.

Missing facts appear as placeholders such as `[year founded]`, never invented.

## What it checks

1. **Indexable and snippet-eligible**: robots.txt, noindex, accidental `nosnippet`, canonicals, sitemap, orphaned pages.
2. **Important information in text**: hours, prices or service areas locked in images or PDFs, content that needs JavaScript.
3. **Clear sourcing and background**: About page, named authors, sources for claims, facts that are out of date or contradict each other.
4. **Honest dates**: dates regenerated on every build, or changed without a real content change.
5. **Structured data matches the page**, and business listings match the site.
6. **Owner-only checks**: inclusion in Search generative AI features in Search Console, the Generative AI performance report, indexing, Business Profile and Merchant Center.

It does not recommend llms.txt, special AI markup, Google-Extended changes or keyword tricks for this purpose, because Google says none are needed.

## How it works

1. Takes a live URL, a local repo, or both (repo for exact edits, live site to confirm what is served).
2. Samples up to about ten pages: home, About, contact, main service pages and a few articles.
3. Runs the six checks, recording evidence or "could not verify". It never guesses at a tag it did not see.
4. Builds the document and stops. Nothing is edited until you return it with boxes ticked.
5. Applies only the approved items, using your edited After text, and asks for any placeholder facts first.

## Requirements

- Web fetch, ideally one that shows raw HTML and response headers. The skill fetches Google's two guidance pages first and prefers them over its own summary if they have changed.
- A document tool for the editable output, or it writes a Markdown file with `- [ ]` checkboxes.
- File access, if you want it to audit and edit a local repo.

## Install

The skill is the folder. Copy the whole `google-ai-prep/` folder, with `SKILL.md` at its top level, to one of these places.

**Claude Code, for you on every project**

macOS and Linux:

```bash
git clone https://github.com/dfrho/skills.git
mkdir -p ~/.claude/skills
cp -R skills/search-visibility/google-ai-prep ~/.claude/skills/
```

Windows (PowerShell):

```powershell
git clone https://github.com/dfrho/skills.git
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills"
Copy-Item -Recurse skills\search-visibility\google-ai-prep "$env:USERPROFILE\.claude\skills\"
```

The `.claude` folder is hidden. To open it, run `open ~/.claude/skills` on macOS (or press Cmd+Shift+. in Finder), `xdg-open ~/.claude/skills` on Linux, or `explorer "$env:USERPROFILE\.claude\skills"` on Windows (or turn on View, Show, Hidden items in File Explorer).

**Claude Code, for one project, shared with your team through git**

From the project's root folder:

```bash
mkdir -p .claude/skills
cp -R /path/to/skills/search-visibility/google-ai-prep .claude/skills/
git add .claude/skills/google-ai-prep
```

**Check it worked**

The file should sit at `.claude/skills/google-ai-prep/SKILL.md`, not one folder deeper. Start a new Claude Code session, then type `/google-ai-prep` or ask "what skills do you have?"

**Other tools**

- Claude apps: zip the `google-ai-prep` folder and upload it under Skills in Settings.
- Codex and ChatGPT desktop: copy the folder into `.agents/skills/` in your repository.

## Files

| File | What it is |
| --- | --- |
| `SKILL.md` | The checks, the document template and the rules for applying approved changes |

## Limits

- It reflects Google's stated process and does not guarantee a citation.
- Google's guidance covers Search AI features only, not Maps, the local pack or the Gemini app.
- Only the sampled pages are checked. Firewall or CDN blocks on Googlebot are rarely visible from outside.
- Health, money, legal, safety and breaking news topics face a higher bar, so good pages there can still go uncited.
- The checks were verified against Google's pages as of November 27, 2026.

## License

MIT. See [LICENSE](../../LICENSE).
