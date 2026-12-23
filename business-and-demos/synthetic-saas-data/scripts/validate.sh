#!/usr/bin/env bash
# Validate a generated synthetic SaaS dataset before it goes into a demo.
# Usage: bash validate.sh <data-dir> [config.json]
# Exits 0 when every check passes, 1 otherwise.
set -euo pipefail
DIR="${1:?usage: validate.sh <data-dir> [config.json]}"
CFG="${2:-}"

python3 - "$DIR" "$CFG" <<'PY'
import csv, json, os, sys
d, cfg_path = sys.argv[1], sys.argv[2]
cfg = json.load(open(cfg_path)) if cfg_path else {}
def load(name):
    p = os.path.join(d, f"{name}.csv")
    return list(csv.DictReader(open(p))) if os.path.exists(p) else []
acc, usr, evt, tkt, nps = (load(n) for n in ["accounts", "users", "events", "tickets", "nps"])
summary = json.load(open(os.path.join(d, "summary.json")))
anchor = summary["anchor_date"]
results = []
def check(name, ok, detail=""):
    results.append(ok)
    print(("PASS " if ok else "FAIL ") + name + (f"  ({detail})" if detail and not ok else ""))

acct_ids = {a["account_id"] for a in acc}
user_ids = {u["user_id"]: u for u in usr}
accounts = {a["account_id"]: a for a in acc}

check("accounts exist", len(acc) > 0)
check("account ids unique", len(acct_ids) == len(acc))
check("company names unique", len({a["company"] for a in acc}) == len(acc))
check("users reference real accounts", all(u["account_id"] in acct_ids for u in usr))
check("user emails unique", len({u["email"] for u in usr}) == len(usr))
check("every account has an admin",
      acct_ids == {u["account_id"] for u in usr if u["role"] == "admin"})
check("users never exceed seats",
      all(sum(1 for u in usr if u["account_id"] == a["account_id"]) <= int(a["seats"]) for a in acc))
bad = [e["event_id"] for e in evt if e["user_id"] not in user_ids
       or user_ids[e["user_id"]]["account_id"] != e["account_id"]]
check("events reference matching user and account", not bad, f"{len(bad)} bad, e.g. {bad[:3]}")
check("no events in the future", all(e["timestamp"][:10] <= anchor for e in evt))
late = [e["event_id"] for e in evt if accounts[e["account_id"]]["churn_date"]
        and e["timestamp"][:10] >= accounts[e["account_id"]]["churn_date"]]
check("no activity on or after churn date", not late, f"{len(late)} events")
early = [e["event_id"] for e in evt if e["timestamp"][:10] < user_ids[e["user_id"]]["created_date"]]
check("no activity before user was created", not early, f"{len(early)} events")
check("churned accounts have zero MRR and a churn date",
      all((a["status"] == "churned") == bool(a["churn_date"]) and
          (a["status"] != "churned" or int(a["mrr"]) == 0) for a in acc))
check("tickets reference real accounts and users",
      all(t["account_id"] in acct_ids and t["user_id"] in user_ids for t in tkt))
check("NPS scores between 0 and 10", all(0 <= int(r["score"]) <= 10 for r in nps))

if cfg.get("plans"):
    total_w = sum(p["weight"] for p in cfg["plans"].values())
    heroes = sum(1 for a in acc if a["story_tag"] == "hero")
    off = []
    for name, p in cfg["plans"].items():
        want = p["weight"] / total_w
        got = sum(1 for a in acc if a["plan"] == name) / len(acc)
        if abs(got - want) > max(0.08, 2 * (want * (1 - want) / len(acc)) ** 0.5) + heroes / len(acc):
            off.append(f"{name}: {got:.2f} vs {want:.2f}")
    check("plan mix close to config weights", not off, "; ".join(off))
    for s in cfg.get("stories", []):
        if s.get("type") == "churn_cohort":
            label = s.get("label", "churn_cohort")
            grp = [a for a in acc if a["story_tag"] == label]
            if len(grp) >= 10:
                rate = sum(a["status"] == "churned" for a in grp) / len(grp)
                others = [a for a in acc if a["story_tag"] not in (label, "hero")]
                base = sum(a["status"] == "churned" for a in others) / max(1, len(others))
                check(f"story '{label}' churns visibly more than the rest", rate > base * 1.5,
                      f"{rate:.2f} vs {base:.2f}")
            else:
                check(f"story '{label}' has enough accounts to show", False, f"only {len(grp)} accounts")
    for s in cfg.get("stories", []):
        if s.get("type") == "hero_account":
            hero = [a for a in acc if a["company"] == s["company"]]
            check(f"hero account '{s['company']}' present and active",
                  len(hero) == 1 and hero[0]["status"] == "active")

failed = results.count(False)
print(f"\n{len(results) - failed}/{len(results)} checks passed")
sys.exit(1 if failed else 0)
PY
