# site-design-rules

A Claude skill that reads a website's home page and works out its design rules: fonts, color palette, type scale, spacing, layout grid, breakpoints, corner radii, shadows, buttons, imagery and brand voice. It produces three things:

| File | What it is |
|---|---|
| `DESIGN_RULES.md` | A readable rulebook: each rule gives the instruction, the exact value and the evidence, plus a brand-voice section with traits, quotes and a Do / Avoid list. |
| `design-tokens.json` | The same decisions in machine-readable form (colors, type, spacing, radii, shadows, layout, buttons, voice). |
| `style-guide.html` | A one-page visual check: swatches with contrast ratios, type specimens, sample buttons, spacing and radius scales. |

Use it to match a client's existing site, audit consistency, brief a designer or writer, build on-brand pages or emails, or compare competitors.

## How it works

The measuring is done by scripts, so the numbers are real rather than guessed; Claude does the interpretation (which of 40 colors is the brand color, which sizes form the scale, what makes the site recognizable).

There are three ways to get the measurements, and the skill picks the best one available:

1. **Live fetch**: `scripts/extract_design.py` downloads the HTML and every linked stylesheet and parses them. Gives the full system: all CSS variables, every breakpoint, font faces, hover states. Needs internet access from the shell (Claude Code on your machine has this; some sandboxes do not).
2. **Browser capture**: `scripts/browser_capture.js` runs inside a real browser tab (Claude in Chrome, the Claude desktop app's built-in browser, or DevTools). Gives what visitors actually see: computed styles, how much of the page each color covers, which font carries the text, real button styles, the rendered section layout, and the site's design-token variables even when its CSS lives on a locked-down CDN. Works on JavaScript-heavy sites (Next.js, Framer, Webflow, CSS-in-JS) and sites that block scripts.
3. **Saved page**: if neither is possible, save the page with your browser's "Save Page As, Webpage, Complete" and give Claude the file.

Combining 1 and 2 gives the most complete picture.

## Requirements

- Python 3.8 or later. No packages to install; the scripts use only the standard library.
- For live fetching: internet access from the shell (Claude Code on your machine has this; some sandboxes do not).
- For the browser route: a browser tool that can run JavaScript in the page (Claude in Chrome, the Claude desktop app's built-in browser, or DevTools by hand).

## Install

The skill is the folder. Copy the whole `site-design-rules/` folder, with `SKILL.md` at its top level, to one of these places.

**Claude Code, for you on every project**

macOS and Linux:

```bash
git clone https://github.com/dfrho/skills.git
mkdir -p ~/.claude/skills
cp -R skills/brand-and-content/site-design-rules ~/.claude/skills/
```

Windows (PowerShell):

```powershell
git clone https://github.com/dfrho/skills.git
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills"
Copy-Item -Recurse skills\brand-and-content\site-design-rules "$env:USERPROFILE\.claude\skills\"
```

The `.claude` folder is hidden. To open it, run `open ~/.claude/skills` on macOS (or press Cmd+Shift+. in Finder), `xdg-open ~/.claude/skills` on Linux, or `explorer "$env:USERPROFILE\.claude\skills"` on Windows (or turn on View, Show, Hidden items in File Explorer).

**Claude Code, for one project, shared with your team through git**

From the project's root folder:

```bash
mkdir -p .claude/skills
cp -R /path/to/skills/brand-and-content/site-design-rules .claude/skills/
git add .claude/skills/site-design-rules
```

**Check it worked**

The file should sit at `.claude/skills/site-design-rules/SKILL.md`, not one folder deeper. Start a new Claude Code session, then type `/site-design-rules` or ask "what skills do you have?" Run `python3 ~/.claude/skills/site-design-rules/scripts/extract_design.py --help` (or the project path) to confirm Python can run the scripts.

**Other tools**

- Claude apps (claude.ai, desktop, mobile): zip the `site-design-rules/` folder and upload it under Skills in settings, if your organization allows custom skills.
- Codex and ChatGPT desktop: copy the folder into `.agents/skills/` in your repository. The tool must be able to run Python 3.

## Use

Just ask. For example:

- "What are the design rules for https://acme.com? Fonts, colors, layout, voice."
- "Pull the brand palette and type scale from our client's site so I can build a landing page that matches."
- "Compare the look and tone of these three competitor home pages."
- "Write a style guide for our site from its home page so the new hire can design on-brand social posts."

You can also run the scripts yourself:

```bash
# live fetch
python3 scripts/extract_design.py https://example.com --out out/example

# browser capture: paste scripts/browser_capture.js into the DevTools console on the page
# (it uses top-level await, which the console supports), copy the returned string into capture.json, then:
python3 scripts/extract_design.py capture.json --out out/example

# both at once
python3 scripts/extract_design.py https://example.com --capture capture.json --out out/example

# render a style guide from a tokens file (format in references/report-template.md)
python3 scripts/make_style_guide.py design-tokens.json style-guide.html
```

Options for `extract_design.py`: `--out DIR` (default `design-extract`), `--max-css N` stylesheets to follow (default 30), `--timeout S` seconds per request (default 20).

## What gets measured

| Area | Signals |
|---|---|
| Fonts | `@font-face` families, weights and hosts; Google Fonts and Adobe Fonts links; font stacks by rule count; in the browser, fonts loaded and share of visible text per font |
| Color | Named CSS variables (light and dark), colors by role (text, background, border), chromatic clusters, colors on links, buttons and primary selectors, `theme-color`; in the browser, share of page area per background and share of text per color, with contrast ratios |
| Type scale | Sizes (rem and clamp converted to px), step ratio, weights, line heights, letter spacing, case; rendered h1, h2, h3, body, link, nav and button styles |
| Layout | Breakpoints, container widths, column templates, flex and grid use, gaps, spacing values and the 4 or 8 px base unit, sticky header, section outline with layout per section |
| Shape and motion | Border radii, box shadows, gradients, transition durations and easing, keyframe count |
| Stack | Tailwind, Bootstrap, Webflow, WordPress, Elementor, Shopify, Squarespace, Wix, Framer, Next.js, Nuxt, HubSpot, CSS-in-JS |
| Voice | Title, meta description, headings, nav, CTAs, body copy, footer; sentence length, reading ease, you/we ratio, heading case, exclamations, emoji |

## Limits

- **Home page only.** Inner pages may use other layouts or fonts; run it again on those URLs if needed.
- **Licensed fonts** are identified, not downloaded. The report suggests free substitutes.
- **Images and logos** are described, not copied. The output is rules and tokens, not a clone.
- **Bot protection**: some sites block scripted requests. The skill then uses a browser capture or a saved page; it does not try to get around the block.
- **Viewport**: the browser capture measures at the current window size (often about 1024 px wide); container widths larger than that will not appear.
- **Interpretation is judgment.** The report marks inferred rules and ends with confidence notes on what was and was not measured.

## Files

```
site-design-rules/
├── SKILL.md                     instructions Claude follows
├── README.md                    this file
├── scripts/
│   ├── extract_design.py        measure a URL, saved page or browser capture
│   ├── browser_capture.js       run inside the page to measure the rendered site
│   └── make_style_guide.py      render design-tokens.json as an HTML style guide
└── references/
    ├── report-template.md       rules document structure and tokens format
    └── brand-voice.md           rubric for judging brand voice
```

## License

MIT. See [LICENSE](../../LICENSE).
