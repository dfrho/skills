#!/usr/bin/env python3
"""Generate reproducible synthetic SaaS user data for demos.

Rules-based: every number comes from the JSON config (plan mix, seats,
login rates, churn, planted stories), so the dataset tells the story you
designed and comes out identical for the same seed and anchor date.

Usage:
  python3 generate_data.py --config config.json --out ./demo-data
  python3 generate_data.py --config config.json --out ./demo-data --anchor-date 2026-12-01

Outputs (CSV): accounts, users, events, tickets, nps, plus summary.json.
Standard library only; uses Faker for names if it happens to be installed.
"""
import argparse
import csv
import json
import math
import os
import random
import re
from datetime import date, datetime, timedelta

# ---------------------------------------------------------------- names
FIRST = ["Ava", "Liam", "Maya", "Noah", "Priya", "Mateo", "Chloe", "Ethan", "Zara", "Omar",
         "Grace", "Leo", "Nina", "Samir", "Hana", "Lucas", "Ivy", "Diego", "Mei", "Jonah",
         "Aisha", "Felix", "Rosa", "Kai", "Elena", "Marcus", "Tara", "Owen", "Sofia", "Ravi"]
LAST = ["Patel", "Nguyen", "Garcia", "Kim", "Okafor", "Silva", "Cohen", "Murphy", "Rossi", "Haddad",
        "Larsen", "Tanaka", "Mendez", "Brooks", "Novak", "Ibrahim", "Fischer", "Reyes", "Walsh", "Chen",
        "Duarte", "Sato", "Kowalski", "Bennett", "Ali", "Moreau", "Lindqvist", "Adeyemi", "Park", "Hughes"]
CO_A = ["Bright", "North", "Silver", "Blue", "Quiet", "Iron", "Copper", "Cedar", "Harbor", "Lumen",
        "Summit", "Juniper", "Pioneer", "Granite", "Atlas", "Meridian", "Willow", "Signal", "Ember", "Clear"]
CO_B = ["path", "stack", "field", "loop", "forge", "line", "grid", "works", "bridge", "spring",
        "point", "wave", "leaf", "stone", "gate", "light", "mark", "yard", "craft", "vale"]
CO_C = ["Labs", "Group", "Partners", "Systems", "Studio", "Co", "Works", "Collective", "Industries", "HQ"]
TITLES = ["Engineer", "Product Manager", "Data Analyst", "Marketing Manager", "Ops Lead",
          "Designer", "Customer Success Manager", "VP Engineering", "Sales Manager", "Founder"]

DEFAULT_TICKETS = {
    "bug": [("Dashboard not loading", "The main dashboard spins forever after login. Cleared cache, same result."),
            ("Export fails on large reports", "CSV export times out for reports over 10k rows."),
            ("Wrong totals in weekly report", "Weekly totals don't match the daily view for last week.")],
    "billing": [("Question about invoice", "We were charged for more seats than we have active. Can you check?"),
                ("Update payment method", "Our company card changed. Where do I update billing details?")],
    "how_to": [("How do I invite teammates?", "Trying to add three people from my team but can't find the invite option."),
               ("Setting up SSO", "Is SSO available on our plan, and where do we configure it?"),
               ("Scheduling reports", "Can reports be emailed automatically every Monday?")],
    "feature_request": [("Request: Slack alerts", "Would love alerts in Slack when a metric crosses a threshold."),
                        ("Request: dark mode", "Several of us would like a dark theme.")],
}
DEFAULT_NPS = {
    "promoter": ["Saves our team hours every week.", "Easy to set up and the support team is great.",
                 "Reports are exactly what leadership wants to see."],
    "passive": ["Solid product, a few rough edges in exports.", "Does the job; pricing is a bit high for us."],
    "detractor": ["Too slow on large datasets.", "Hard to get the rest of the team to adopt it.",
                  "Missing integrations we need."],
}


def slug(s):
    return re.sub(r"[^a-z0-9]+", "", s.lower())[:20] or "company"


def wchoice(rng, weights_dict):
    keys = list(weights_dict)
    return rng.choices(keys, weights=[weights_dict[k] for k in keys])[0]


def poisson(rng, lam):
    # Knuth; fine for the small lambdas used here
    if lam <= 0:
        return 0
    L, k, p = math.exp(-lam), 0, 1.0
    while True:
        p *= rng.random()
        if p <= L:
            return k
        k += 1


class Names:
    def __init__(self, seed):
        self.rng = random.Random(seed + 1)
        try:
            from faker import Faker  # optional
            Faker.seed(seed)
            self.fake = Faker()
        except Exception:
            self.fake = None
        self.used_companies = set()

    def company(self):
        for _ in range(50):
            if self.fake:
                name = self.fake.company()
            else:
                name = f"{self.rng.choice(CO_A)}{self.rng.choice(CO_B)} {self.rng.choice(CO_C)}"
            if name not in self.used_companies:
                self.used_companies.add(name)
                return name
        name = f"{name} {len(self.used_companies)}"
        self.used_companies.add(name)
        return name

    def person(self):
        if self.fake:
            return self.fake.first_name(), self.fake.last_name()
        return self.rng.choice(FIRST), self.rng.choice(LAST)


# ---------------------------------------------------------------- main build
def build(cfg, anchor):
    rng = random.Random(cfg.get("seed", 42))
    names = Names(cfg.get("seed", 42))
    plans = cfg["plans"]
    lookback = cfg.get("activity_window_days", 90)
    window_start = anchor - timedelta(days=lookback)
    sw = cfg.get("signup_window_days", [14, 720])
    email_tpl = cfg.get("email_domain", "{slug}.example")
    features = cfg.get("features", {})
    stories = cfg.get("stories", [])
    texts = cfg.get("_texts", {})
    ticket_texts = texts.get("tickets") or DEFAULT_TICKETS
    nps_texts = texts.get("nps") or DEFAULT_NPS

    def story(kind):
        return [s for s in stories if s.get("type") == kind]

    accounts, users, events, tickets, nps = [], [], [], [], []

    # --- hero accounts first (hand-specified, always healthy)
    hero_specs = [s for s in story("hero_account")]

    n = cfg.get("n_accounts", 200)
    for i in range(n):
        hero = hero_specs[i] if i < len(hero_specs) else None
        plan = hero["plan"] if hero else wchoice(rng, {k: v["weight"] for k, v in plans.items()})
        p = plans[plan]
        seats = hero["seats"] if hero else rng.randint(*p["seats"])
        age = hero.get("signup_days_ago", 400) if hero else rng.randint(*sw)
        signup = anchor - timedelta(days=age)
        company = hero["company"] if hero else names.company()
        if hero:
            names.used_companies.add(company)
        region = wchoice(rng, cfg.get("regions", {"NA": 1}))
        industry = rng.choice(cfg.get("industries", ["Software"]))
        if hero and hero.get("industry"):
            industry = hero["industry"]

        # churn: base rate, overridden by any matching churn_cohort story
        churn_p = cfg.get("base_churn_rate", 0.08)
        tag = ""
        for s in story("churn_cohort"):
            f = s.get("filter", {})
            if f.get("plan") and f["plan"] != plan:
                continue
            lo, hi = f.get("signup_days_ago", [0, 10**6])
            if lo <= age <= hi:
                churn_p, tag = s["churn_rate"], s.get("label", "churn_cohort")
        churned = (not hero) and rng.random() < churn_p
        churn_date = None
        if churned:
            # churn happens inside the activity window so the demo shows it;
            # accounts younger than 3 weeks are too new to have churned
            earliest = max(signup + timedelta(days=21), window_start)
            span = (anchor - earliest).days
            if span > 0:
                churn_date = earliest + timedelta(days=rng.randint(0, span - 1))
            else:
                churned = False

        # expansion story: some healthy accounts grew seats recently
        expanded_from = None
        for s in story("expansion"):
            if not churned and plan in s.get("plans", list(plans)) and rng.random() < s.get("share", 0.1):
                expanded_from = max(p["seats"][0], int(seats / s.get("growth", 1.5)))
                tag = tag or s.get("label", "expansion")
        if hero:
            tag = "hero"

        mrr = p["price"] * (seats if p.get("pricing", "per_seat") == "per_seat" else 1)
        acct_id = f"acct_{i + 1:05d}"
        accounts.append({
            "account_id": acct_id, "company": company, "industry": industry, "region": region,
            "plan": plan, "seats": seats, "mrr": mrr if not churned else 0,
            "mrr_before_churn": mrr if churned else "", "signup_date": signup.isoformat(),
            "status": "churned" if churned else "active",
            "churn_date": churn_date.isoformat() if churn_date else "",
            "seats_expanded_from": expanded_from or "", "story_tag": tag,
        })

        # --- users
        domain = email_tpl.format(slug=slug(company))
        activation = rng.uniform(*cfg.get("seat_activation", [0.6, 1.0]))
        n_users = max(1, min(seats, round(seats * activation), cfg.get("max_users_per_account", 60)))
        if hero:
            n_users = max(1, min(seats, cfg.get("max_users_per_account", 60)))
        acct_users, emails = [], set()
        for u in range(n_users):
            first, last = names.person()
            local = f"{first}.{last}".lower()
            email, k = f"{local}@{domain}", 2
            while email in emails:
                email, k = f"{local}{k}@{domain}", k + 1
            emails.add(email)
            created = signup + timedelta(days=0 if u == 0 else rng.randint(0, max(1, min(age, 180))))
            if created >= anchor:
                created = anchor - timedelta(days=1)
            if churn_date and created >= churn_date:
                created = signup
            power = rng.random() < cfg.get("power_user_share", 0.15)
            usr = {
                "user_id": f"usr_{len(users) + 1:06d}", "account_id": acct_id,
                "name": f"{first} {last}", "email": email, "title": rng.choice(TITLES),
                "role": "admin" if u == 0 else "member", "created_date": created.isoformat(),
                "power_user": power,
            }
            users.append(usr)
            acct_users.append((usr, created, power))

        # --- events inside the activity window
        logins_wk = cfg.get("logins_per_week", 3.0)
        end = churn_date or anchor
        for usr, created, power in acct_users:
            start = max(created, window_start)
            d = start
            while d < end:
                rate = logins_wk / 7 * (2.2 if power else 1.0) * (1.4 if hero else 1.0)
                if churn_date:
                    to_churn = (churn_date - d).days
                    if to_churn < 30:  # usage decays before churn
                        rate *= max(0.1, to_churn / 30)
                if d.weekday() >= 5:
                    rate *= 0.25
                if rng.random() < min(rate, 0.95):
                    ts = datetime(d.year, d.month, d.day, rng.randint(7, 19), rng.randint(0, 59), rng.randint(0, 59))
                    events.append({"event_id": "", "user_id": usr["user_id"], "account_id": acct_id,
                                   "event_type": "login", "feature": "", "timestamp": ts.isoformat()})
                    for feat, fc in features.items():
                        adopt = fc.get("adoption", 0.3)
                        launched = fc.get("launched_days_ago")
                        if launched is not None:
                            if (anchor - d).days > launched:
                                continue
                            adopt = fc.get("adoption_after_launch", adopt)
                        if rng.random() < adopt * (1.5 if power else 1.0):
                            ts2 = ts + timedelta(minutes=rng.randint(1, 40))
                            events.append({"event_id": "", "user_id": usr["user_id"], "account_id": acct_id,
                                           "event_type": "feature_used", "feature": feat,
                                           "timestamp": ts2.isoformat()})
                d += timedelta(days=1)

        # --- support tickets inside the window
        active_days = max(0, (end - max(signup, window_start)).days)
        t_rate = cfg.get("tickets_per_account_per_month", 0.6) * (2.0 if churned else 1.0)
        for _ in range(poisson(rng, t_rate * active_days / 30)):
            cat = wchoice(rng, cfg.get("ticket_categories", {"bug": 3, "how_to": 4, "billing": 1, "feature_request": 2}))
            pool = ticket_texts.get(cat) or DEFAULT_TICKETS.get(cat) or [("Question", "General question.")]
            subj, body = rng.choice(pool) if isinstance(pool[0], (list, tuple)) else (pool[0], pool[0])
            opened = max(signup, window_start) + timedelta(days=rng.randint(0, max(active_days - 1, 0)))
            usr = rng.choice(acct_users)[0]
            closed = (anchor - opened).days > 7 or rng.random() < 0.6
            tickets.append({"ticket_id": f"tkt_{len(tickets) + 1:06d}", "account_id": acct_id,
                            "user_id": usr["user_id"], "category": cat,
                            "priority": rng.choices(["low", "normal", "high", "urgent"], [3, 5, 2, 0.5])[0],
                            "subject": subj, "body": body, "opened_date": opened.isoformat(),
                            "status": "closed" if closed else "open"})

        # --- one NPS response for most accounts, score tracks health
        if rng.random() < cfg.get("nps_response_rate", 0.6):
            healthy = cfg.get("nps_healthy_scores", [7, 8, 9, 9, 10, 10])
            base = 10 if hero else (4 if churned else rng.choice(healthy))
            score = max(0, min(10, base + rng.randint(-1, 1)))
            bucket = "promoter" if score >= 9 else ("passive" if score >= 7 else "detractor")
            resp_end = (churn_date or anchor) - timedelta(days=1)
            resp_start = max(signup, window_start)
            when = resp_start + timedelta(days=rng.randint(0, max(0, (resp_end - resp_start).days)))
            nps.append({"response_id": f"nps_{len(nps) + 1:05d}", "account_id": acct_id,
                        "user_id": acct_users[0][0]["user_id"], "score": score, "bucket": bucket,
                        "comment": rng.choice(nps_texts.get(bucket) or DEFAULT_NPS[bucket]),
                        "response_date": when.isoformat()})

    events.sort(key=lambda e: e["timestamp"])
    for k, e in enumerate(events, 1):
        e["event_id"] = f"evt_{k:07d}"
    return {"accounts": accounts, "users": users, "events": events, "tickets": tickets, "nps": nps}


def summarize(data, cfg, anchor):
    acc = data["accounts"]
    active = [a for a in acc if a["status"] == "active"]
    churned = [a for a in acc if a["status"] == "churned"]
    plan_mix = {}
    for a in acc:
        plan_mix[a["plan"]] = plan_mix.get(a["plan"], 0) + 1
    stories = {}
    for a in acc:
        if a["story_tag"]:
            s = stories.setdefault(a["story_tag"], {"accounts": 0, "churned": 0})
            s["accounts"] += 1
            s["churned"] += a["status"] == "churned"
    feat = {}
    for e in data["events"]:
        if e["event_type"] == "feature_used":
            feat[e["feature"]] = feat.get(e["feature"], 0) + 1
    scores = [r["score"] for r in data["nps"]]
    nps_val = (round(100 * (sum(s >= 9 for s in scores) - sum(s <= 6 for s in scores)) / len(scores))
               if scores else None)
    return {
        "anchor_date": anchor.isoformat(), "seed": cfg.get("seed", 42),
        "counts": {k: len(v) for k, v in data.items()},
        "active_accounts": len(active), "churned_accounts": len(churned),
        "churn_rate": round(len(churned) / len(acc), 3) if acc else 0,
        "total_mrr": sum(a["mrr"] for a in active),
        "plan_mix": plan_mix, "stories": stories, "feature_usage_events": feat, "nps": nps_val,
        "hero_accounts": [a["company"] for a in acc if a["story_tag"] == "hero"],
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--anchor-date", help="YYYY-MM-DD; defaults to today so the data looks current")
    ap.add_argument("--texts", help="optional JSON of LLM-written ticket and NPS text (see config-guide.md)")
    ap.add_argument("--format", choices=["csv", "json", "both"], default="csv")
    args = ap.parse_args()

    with open(args.config) as f:
        cfg = json.load(f)
    if args.texts:
        with open(args.texts) as f:
            cfg["_texts"] = json.load(f)
    anchor = date.fromisoformat(args.anchor_date) if args.anchor_date else date.today()

    data = build(cfg, anchor)
    os.makedirs(args.out, exist_ok=True)
    for name, rows in data.items():
        if args.format in ("csv", "both") and rows:
            with open(os.path.join(args.out, f"{name}.csv"), "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0]))
                w.writeheader()
                w.writerows(rows)
        if args.format in ("json", "both"):
            with open(os.path.join(args.out, f"{name}.json"), "w") as f:
                json.dump(rows, f, indent=1)
    summary = summarize(data, cfg, anchor)
    with open(os.path.join(args.out, "summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
