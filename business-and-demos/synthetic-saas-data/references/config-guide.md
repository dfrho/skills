# Config guide

Every field is optional except `plans`. Defaults are shown in parentheses.

## Size and time

| Field | Meaning |
|---|---|
| `seed` (42) | Random seed. Same seed + same anchor date = identical data. |
| `n_accounts` (200) | Number of customer accounts. Hero accounts count toward this. |
| `activity_window_days` (90) | Days of events, tickets and NPS before the anchor date. Churn dates also fall in this window so the demo shows them. |
| `signup_window_days` ([14, 720]) | Account signup happens this many days before the anchor date. |

## Plans and accounts

```json
"plans": {
  "Starter": {"weight": 0.6, "price": 49, "pricing": "flat", "seats": [1, 5]},
  "Growth":  {"weight": 0.3, "price": 29, "pricing": "per_seat", "seats": [5, 25]}
}
```

- `weight`: share of accounts on the plan (weights don't need to sum to 1).
- `price` and `pricing`: `flat` means MRR = price; `per_seat` means MRR = price x seats.
- `seats`: inclusive range for seat count.

| Field | Meaning |
|---|---|
| `regions` ({"NA": 1}) | Weighted region mix. |
| `industries` (["Software"]) | Picked uniformly per account. |
| `email_domain` ("{slug}.example") | User email domain; `{slug}` is the company name lowercased without spaces. `.example` is reserved and can never reach a real inbox. |

## Users and activity

| Field | Meaning |
|---|---|
| `seat_activation` ([0.6, 1.0]) | Share of seats that have a user record (hero accounts fill every seat). |
| `max_users_per_account` (60) | Cap on user rows per account, to keep big plans manageable. |
| `power_user_share` (0.15) | Share of users who log in about 2x as often and use features more. |
| `logins_per_week` (3.0) | Average weekday logins per user; weekends run at a quarter of that. |
| `features` | Map of feature name to `{"adoption": 0.3}`: chance a login also uses the feature. Add `"launched_days_ago": 30, "adoption_after_launch": 0.4` to make a feature appear partway through the window. |

Churned accounts' usage fades over their last 30 days, then stops on the churn date.

## Churn, tickets and NPS

| Field | Meaning |
|---|---|
| `base_churn_rate` (0.08) | Chance a non-story account has churned within the window. |
| `tickets_per_account_per_month` (0.6) | Average support tickets; churned accounts file about twice as many. |
| `ticket_categories` | Weighted mix of `bug`, `how_to`, `billing`, `feature_request` (you can add your own categories if the texts file covers them). |
| `nps_response_rate` (0.6) | Share of accounts with one NPS response. |
| `nps_healthy_scores` ([7, 8, 9, 9, 10, 10]) | Base scores for healthy accounts (adjusted by -1 to +1). Churned accounts score low; hero accounts score high. |

## Stories

See `story-patterns.md` for when to use each one.

```json
"stories": [
  {"type": "hero_account", "company": "Bluefin Outfitters", "plan": "Enterprise", "seats": 80, "signup_days_ago": 540, "industry": "Retail"},
  {"type": "churn_cohort", "label": "starter_price_change", "filter": {"plan": "Starter", "signup_days_ago": [60, 240]}, "churn_rate": 0.35},
  {"type": "expansion", "label": "pro_expansion", "plans": ["Pro"], "share": 0.15, "growth": 1.6}
]
```

Accounts touched by a story get its `label` in the `story_tag` column, so the presenter (or a test) can find them.

## Texts file (`--texts`)

```json
{
  "tickets": {"bug": [["Subject", "Body"], ["Subject", "Body"]], "how_to": [["...", "..."]]},
  "nps": {"promoter": ["comment"], "passive": ["comment"], "detractor": ["comment"]}
}
```

Any category or bucket you leave out falls back to the built-in text. See `examples/texts-example.json`.

## Output tables

| File | Key columns |
|---|---|
| `accounts` | account_id, company, industry, region, plan, seats, mrr, mrr_before_churn, signup_date, status, churn_date, seats_expanded_from, story_tag |
| `users` | user_id, account_id, name, email, title, role (first user is admin), created_date, power_user |
| `events` | event_id, user_id, account_id, event_type (login, feature_used), feature, timestamp |
| `tickets` | ticket_id, account_id, user_id, category, priority, subject, body, opened_date, status |
| `nps` | response_id, account_id, user_id, score, bucket, comment, response_date |
| `summary.json` | counts, churn rate, total MRR, plan mix, story results, feature usage, NPS, hero accounts |
