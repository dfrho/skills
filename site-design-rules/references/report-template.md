# Report template and tokens format

Two deliverables come out of every run: a readable rules document and a machine-readable tokens file. Write the document for a designer or developer who has never seen the site and must make a new page that looks and sounds like it. Every rule states what to do and the evidence behind it.

## Contents

1. DESIGN_RULES.md structure
2. Writing good rules
3. design-tokens.json format

---

## 1. DESIGN_RULES.md structure

Use these sections in this order. Leave a section out only when there is truly nothing to say, and say so in Confidence notes.

```markdown
# <Site name> design rules
<url> · home page · captured <date> · method: <live fetch | browser capture | saved page | both>

## At a glance
Three to five sentences a busy reader can act on: the overall feel (for example "quiet, airy, light-weight
type on white with one saturated purple for actions"), the two or three moves that make the site
recognizable, and the one thing people most often get wrong when imitating it.

## Color
### Palette
| Role | Hex | Token / source | Where it is used | Contrast |
|---|---|---|---|---|
| Primary action | #533afd | --hds-color-button-primary-bg | Primary buttons, links, focus | 6.2:1 on white |
| Text (headings) | ... |
| Text (body) | ... |
| Background | ... |
| Surface / subtle bg | ... |
| Border | ... |
| Accent(s) | ... |
| Status (if present) | ... |
### Rules
- Proportions: roughly how much of the page each color covers (from the area shares).
- What the brand color is and is not used for.
- Dark sections or dark mode, if any.
- Gradients, tints, transparency habits.

## Typography
### Families
| Role | Family | Weights in use | Source | Free substitute |
### Scale
| Element | Size | Weight | Line height | Letter spacing | Case |
(h1, h2, h3, body, small/caption, nav, button, eyebrow/overline if used)
### Rules
- The ratio between steps, whether headings are light or heavy, tight or loose tracking,
  sentence vs title case, measure (line length), anything distinctive (italic emphasis, all-caps labels).

## Layout and spacing
- Container width and columns; how the grid collapses at each breakpoint.
- Spacing base unit and the scale actually used; section padding rhythm.
- Header behavior (sticky or static, height, background), footer pattern.
- Section sequence on the home page (hero, logos, features, proof, CTA, footer) with the layout of each.
- Density and whitespace; image versus text balance; alignment (centered vs left).

## Shape, depth and motion
- Corner radii by component; borders vs shadows; shadow recipes; transition durations and easing.

## Components
- Buttons: primary, secondary, tertiary with exact colors, radius, padding, weight, height, case.
- Links, cards, nav, inputs, badges: whatever the home page shows.

## Imagery and iconography
- Photography vs illustration vs 3D vs product screenshots; color treatment; icon style; logo placement.
  (Describe; do not copy logos or trademarked artwork.)

## Brand voice
- Summary sentence, then 3 to 5 traits with a quote from the site for each (see brand-voice.md).
- Mechanics: person (we/you), sentence length, reading level, heading style, CTA verb patterns,
  numbers and proof, punctuation habits, emoji.
- Do / Avoid list, plus two rewritten examples: a generic line turned into this voice.

## Confidence notes
- What was measured directly vs inferred, what could not be read (blocked stylesheets,
  licensed fonts, JS-only content), viewport used, and anything that needs a human check.
```

## 2. Writing good rules

- Lead with the instruction, then the evidence: "Use #533afd only for actions (primary buttons, links, focus rings). It covers under 1% of the page but carries 5% of text color, all on interactive elements."
- Give exact values. "Light weight" is a description; "300 for all headings and body" is a rule.
- Separate the system from the page. A value used once in a hero animation is not a token. A value in a named variable and on several components is.
- Name what makes it recognizable. Most sites share a white background and gray text; say what is distinctive (a single font for everything at weight 300, a 4px radius everywhere, split-color headlines).
- Mark inference. If a rule comes from judgment rather than measurement, say "(inferred)".
- Prefer the brand's own token names when they exist; otherwise invent plain role names.

## 3. design-tokens.json format

This file feeds `scripts/make_style_guide.py` and can be handed to a developer. All keys are optional; include what you know.

```json
{
  "site": {"name": "Stripe", "url": "https://stripe.com", "captured": "2026-12-11", "method": "browser capture"},
  "colors": [
    {"name": "Primary", "hex": "#533afd", "role": "Primary buttons, links, focus", "source": "--hds-color-button-primary-bg"},
    {"name": "Heading text", "hex": "#061b31", "role": "Headings, nav text"},
    {"name": "Background", "hex": "#ffffff", "role": "Page background"}
  ],
  "typography": {
    "families": [
      {"role": "Body and headings", "family": "Söhne", "generic": "sans-serif", "weights": [300, 400],
       "source": "self-hosted (licensed, Klim Type Foundry)", "substitute": "Inter", "substitute_google": "Inter"}
    ],
    "scale": [
      {"name": "H1", "size": "48px", "weight": 300, "lineHeight": "1.15", "tracking": "-0.02em", "color": "#061b31",
       "sample": "Financial infrastructure to grow your revenue"},
      {"name": "Body", "size": "16px", "weight": 300, "lineHeight": "1.4", "family_role": "Body and headings"}
    ]
  },
  "spacing": {"base": 4, "scale": [4, 8, 12, 16, 24, 32, 48, 64, 96]},
  "radii": [{"name": "Buttons", "value": "4px"}, {"name": "Cards", "value": "16px"}],
  "shadows": [{"name": "Raised card", "value": "0 20px 80px -16px rgba(0,55,112,.14)"}],
  "layout": {"container": "1080px", "columns": 12, "breakpoints": ["640px", "900px", "1112px"], "header": "static, 76px"},
  "components": {"buttons": [
    {"name": "Primary", "text": "Get started", "bg": "#533afd", "color": "#ffffff", "radius": "4px",
     "padding": "12px 20px", "weight": 400, "size": "15px"}
  ]},
  "voice": {
    "summary": "Confident, precise and calm; speaks to builders as peers.",
    "traits": [{"trait": "Precise", "description": "Concrete nouns and real numbers instead of adjectives",
                "example": "Businesses on Stripe generated $1.9T in 2025."}],
    "do": ["Lead with the outcome, then the mechanism"],
    "dont": ["Exclamation marks or hype words"]
  },
  "notes": ["Stylesheets on the CDN could not be read; breakpoints are from the rendered layout."]
}
```

Run `python3 scripts/make_style_guide.py design-tokens.json style-guide.html` to render it. `substitute_google` (optional) loads a free Google font to stand in for a licensed one in the preview.
