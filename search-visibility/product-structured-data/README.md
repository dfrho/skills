# product-structured-data

Generates a complete, Google-compliant JSON-LD script for an ecommerce product detail page, or diagnoses what is blocking rich result eligibility, by mapping your catalog fields to schema.org properties.

## Use it when

- You need product schema, Product snippet markup or merchant listing markup for a product page.
- Your product schema fails the Rich Results Test and you want to know why.
- You have a PDP URL, an HTML snippet or a catalog export and want the JSON-LD built from it.

## What you get

1. **A field mapping table** first: each schema.org property, whether it is required or recommended, the catalog field it comes from, and its value or MISSING. You can correct it before anything is generated.
2. **A compliance status**: Ready to deploy, Ready with warnings, or Has blocking issues, with each issue and its fix.
3. **The complete `<script type="application/ld+json">` block**, ready to paste into the page `<head>`.
4. **What to do next**: a link to Google's Rich Results Test, which warnings to fix first, and what catalog data you would need. If required data is missing, you get a partial script with marked placeholders and a prioritized list of data to source.

## How it works

1. **Asks for two inputs**: the page (URL, HTML or a description of what it shows) and the catalog data (a CSV row, JSON object, feed export or field list). It needs both, because the schema must match what the page displays.
2. **Classifies the page**: a page where customers buy directly gets Merchant Listing markup (stricter, more search features); a review or aggregator page gets Product Snippet markup.
3. **Flags variants** and asks whether each variant has its own URL (one `Product` per page) or shares one (`ProductGroup` with `hasVariant`).
4. **Maps fields**, treating GTIN as effectively required for merchant listings.
5. **Generates the JSON-LD**, including return policy and shipping details when the data exists.
6. **Runs a compliance checklist**: numeric prices, ISO 4217 currency codes, full schema.org URIs for availability and condition, a future `priceValidUntil`, valid JSON, and schema that matches the visible page.

It also carries a table of common errors and their fixes, such as a 12-digit UPC that needs zero-padding to 14 digits, or schema injected by client-side JavaScript that Shopping crawls may miss.

## Requirements

- The page and the catalog data, as above.
- Web fetch, if you give it a URL.

## Install

The skill is the folder. Copy the whole `product-structured-data/` folder, with `SKILL.md` at its top level, to one of these places.

**Claude Code, for you on every project**

macOS and Linux:

```bash
git clone https://github.com/dfrho/skills.git
mkdir -p ~/.claude/skills
cp -R skills/search-visibility/product-structured-data ~/.claude/skills/
```

Windows (PowerShell):

```powershell
git clone https://github.com/dfrho/skills.git
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills"
Copy-Item -Recurse skills\search-visibility\product-structured-data "$env:USERPROFILE\.claude\skills\"
```

The `.claude` folder is hidden. To open it, run `open ~/.claude/skills` on macOS (or press Cmd+Shift+. in Finder), `xdg-open ~/.claude/skills` on Linux, or `explorer "$env:USERPROFILE\.claude\skills"` on Windows (or turn on View, Show, Hidden items in File Explorer).

**Claude Code, for one project, shared with your team through git**

From the project's root folder:

```bash
mkdir -p .claude/skills
cp -R /path/to/skills/search-visibility/product-structured-data .claude/skills/
git add .claude/skills/product-structured-data
```

**Check it worked**

The file should sit at `.claude/skills/product-structured-data/SKILL.md`, not one folder deeper. Start a new Claude Code session, then type `/product-structured-data` or ask "what skills do you have?"

**Other tools**

- Claude apps: zip the `product-structured-data` folder and upload it under Skills in Settings.
- Codex and ChatGPT desktop: copy the folder into `.agents/skills/` in your repository.

## Files

| File | What it is |
| --- | --- |
| `SKILL.md` | The steps, JSON-LD templates, compliance checklist, variant rules, common errors and links to Google's specs |

## Limits

- Always test the output in Google's [Rich Results Test](https://search.google.com/test/rich-results) before deploying. Valid markup makes a page eligible for rich results; Google decides whether to show them.
- The schema must match what the page shows. Generate it from the same data source as the page, server-side where you can.

## License

MIT. See [LICENSE](../../LICENSE).
