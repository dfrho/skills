---
name: synthetic-saas-data
description: Generate realistic, reproducible synthetic SaaS user data for product demos, sales demos, sandboxes and test fixtures, with accounts, users, plans and MRR, login and feature-usage events, support tickets and NPS responses, plus a planted story (churn cohort, feature launch, expansion, hero account) the demo can show. Use this whenever someone wants fake, sample, mock, dummy or demo data for a SaaS or B2B product, a dashboard, CRM, analytics or customer-success demo, or seed data for a demo environment, even if they don't say "synthetic".
license: MIT
metadata:
  author: dfrho
  version: "1.0"
---

# Synthetic SaaS demo data

Demo data has one job: make the product's value obvious in a few clicks, the same way every time. So this skill generates data from **rules you can read**, not from a model trained on real customers. Every number comes from a JSON config, a fixed seed makes runs identical, and a planted story gives the presenter something to find. An LLM (you) is used only for free text, where it's strongest.

This is the "shallow, rules-based" choice from model selection: no real data is needed, nothing private can leak, and it costs nothing to rerun.

## Workflow

### 1. Pin down the demo before generating anything

Ask only what you can't infer. You need:

- **The product and its objects.** What does the demo show: dashboards, a CRM, usage analytics, billing? This decides which features to track and what tickets say.
- **The story.** What should the audience discover? Pick one or two from `references/story-patterns.md` (churn cohort, feature launch, expansion, hero account). A dataset with no story looks like noise.
- **Size and window.** How many accounts (100 to 500 is typical), and how many days of activity the dashboards should cover (30 to 120).
- **Output.** CSV (default), JSON, or both; and where it's going (a database seed, a BI tool, a spreadsheet).

If the user is vague, propose a story in one or two sentences ("Starter accounts that joined after the March price change churn at 4x the rate, and Bluefin Outfitters is the healthy enterprise account you drill into") and go with it unless they object.

### 2. Write the config

Start from `assets/default_config.json` or the closest file in `references/examples/`, and change it to fit. Read `references/config-guide.md` for every field. Key choices:

- **Plans and pricing** should match the product's real plan names if the user gives them; demos land better when the numbers look like their world.
- **Stories** go in the `stories` array. Give a churn cohort enough accounts to see (at least 10 to 20).
- **Hero accounts** are hand-specified so the account the presenter clicks into always looks perfect.
- **`email_domain`** defaults to `{slug}.example`, a reserved domain that can never reach a real inbox. Keep it unless the user asks otherwise.

### 3. Write the free text (optional, recommended)

The script has built-in ticket and NPS text, but text written for the user's product makes the demo convincing. Write a texts file in the format of `references/examples/texts-example.json`: 3 to 6 ticket subject and body pairs per category and 3 to 5 NPS comments per bucket, in the voice of that product's users. Keep it fictional: no real company names, people or URLs.

### 4. Generate

```bash
python3 scripts/generate_data.py --config config.json --out ./demo-data [--texts texts.json] [--anchor-date YYYY-MM-DD] [--format csv|json|both]
```

- Dates are relative to the **anchor date**, which defaults to today, so "last 30 days" is always full. Pass `--anchor-date` to freeze a dataset exactly (e.g. for a recorded demo or a test fixture). The same seed and anchor date always give the same data.
- It writes `accounts`, `users`, `events`, `tickets` and `nps` tables, plus `summary.json` with counts, churn rate, MRR, plan mix, story results and NPS.
- Standard library only. If `faker` is installed it's used for person and company names; otherwise built-in fictional lists are used.

### 5. Validate

```bash
bash scripts/validate.sh ./demo-data config.json
```

It checks referential integrity (every user, event and ticket points at a real account), unique emails, no activity before signup or after churn, no future dates, churned accounts with zero MRR, plan mix near the config weights, and that each story is actually visible (a churn cohort churns clearly more than everyone else, hero accounts exist and are active). Fix the config and regenerate until it passes. A demo that breaks on a bad join in front of a customer costs far more than a rerun.

### 6. Report back

Fill in `assets/data-summary-template.md` from `summary.json` and give it to the user with the files. Lead with the story and where to find it in the demo, then the numbers. Mention the seed and anchor date so they can regenerate the same data.

## Guardrails

- **Fictional only.** Never seed the generator with real customer names, emails or records, and don't use real brands as company names. If the user wants it to "look like" their real customers, match the plan mix, sizes and industries, not the identities.
- **Don't let an LLM generate the rows.** It's slow, costly at scale and can't hold precise distributions over thousands of rows. Use it for the text only.
- **Keep the story believable.** A churn cohort at 30 to 40% against a 5 to 10% baseline reads as real; 90% reads as fake.
- **Size it for the tool.** 300 accounts with 120 days of activity is about 240k event rows. Shrink `n_accounts`, `activity_window_days` or `logins_per_week` if the target is a spreadsheet.
