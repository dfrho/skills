# Story patterns

A demo dataset should let the presenter say "look at this" within a few clicks. Pick one main story, and at most one supporting story, so the signal isn't lost in noise.

## Churn cohort

**What it shows:** a group of accounts that leaves much faster than everyone else, so the product can surface the risk (health scores, churn prediction, cohort analysis, alerts).

**Config:** `churn_cohort` with a `filter` on plan and/or signup age, and a `churn_rate` well above `base_churn_rate`. 0.3 to 0.4 against a 0.05 to 0.1 baseline is clearly visible but still believable.

**Built-in signals that support it:** churned accounts' logins fade over their last 30 days, they file about twice as many tickets, and their NPS is low. A churn-prediction demo can point at all three.

**Good for:** customer success platforms, analytics, BI dashboards, revenue tools.

## Feature launch

**What it shows:** a new feature appearing partway through the window and gaining adoption, so the product can show impact measurement, adoption funnels or release analytics.

**Config:** in `features`, set `launched_days_ago` inside the activity window and an `adoption_after_launch` higher than typical features. Usage starts exactly on launch day.

**Good for:** product analytics, feature flagging and experimentation tools, release notes demos.

## Expansion

**What it shows:** healthy accounts that grew seats recently, so the product can show upsell signals or net revenue retention.

**Config:** `expansion` with the eligible `plans`, the `share` of accounts that expanded and the `growth` multiple. The account's `seats_expanded_from` column holds the earlier seat count.

**Good for:** revenue and CRM tools, customer success, pricing analytics.

## Hero account

**What it shows:** one hand-built, healthy account the presenter drills into: full seats, active users, high NPS, a recognizable (fictional) name.

**Config:** `hero_account` with `company`, `plan`, `seats`, `signup_days_ago` and optionally `industry`. Hero accounts never churn and appear first in `accounts`.

**Tip:** make the hero name memorable and clearly fictional, and check it isn't a real company before the demo.

## Combining stories

- Churn cohort plus hero account is the most common pairing: one story at the portfolio level, one account to drill into.
- Don't stack two churn cohorts with overlapping filters; the later one in the list wins for accounts that match both.
- Keep supporting stories small (`share` around 0.1 to 0.2) so the main story stays the headline.
