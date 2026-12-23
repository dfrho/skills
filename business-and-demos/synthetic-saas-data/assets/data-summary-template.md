# Demo dataset: [product or demo name]

**Story:** [one or two sentences: what the audience should discover, and where to click to see it]

**Hero account:** [company name, plan, seats, and what makes it worth drilling into]

## What's in it

| Table | Rows | Notes |
|---|---|---|
| accounts | [n] | [active] active, [churned] churned ([churn rate]) |
| users | [n] | first user per account is the admin |
| events | [n] | logins and feature usage over the last [window] days |
| tickets | [n] | [category mix] |
| nps | [n] | NPS [score] |

**Total MRR (active accounts):** $[amount]

**Plan mix:** [plan: count, ...]

## Planted stories

| Story | Accounts | Result |
|---|---|---|
| [label] | [n] | [e.g. 9 of 35 churned vs 6% elsewhere] |

## Reproduce it

- Seed: [seed]
- Anchor date: [YYYY-MM-DD]
- Command: `python3 scripts/generate_data.py --config [config file] --out [dir] --anchor-date [date] [--texts texts.json]`
- Validation: [x/y] checks passed

All names, companies and emails are fictional; emails use the reserved `.example` domain.
