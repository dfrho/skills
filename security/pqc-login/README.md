# pqc-login

Makes the cryptography in a login system ready for quantum computers, without inventing work. It upgrades what an app already uses, or builds new email sign-in that has nothing to migrate later.

The idea behind it: most of a login system is hashing and symmetric keys, which quantum computers do not break. The work is to find the few public-key parts, fix the ones an attacker can record today, make the rest easy to swap, and say plainly where there is nothing to do. Weaknesses that need no quantum computer, such as MD5 password hashes or guessable reset tokens, come first because they are the nearer threat.

## Use it when

- A security review, a customer or an auditor asks whether your login is post-quantum ready.
- You are adding email and password, magic-link, one-time-code or password-reset login.
- You are changing how sessions, tokens or passwords are signed, encrypted or hashed, or rotating an auth secret.
- You want an audit of auth cryptography that separates what is yours to fix from what belongs to your host, identity provider or email provider.

## What you get

- Every part of the login placed in one of four classes, which sets the order of work.
- For an upgrade: fixes with a rollout that keeps people signed in, such as rehashing passwords at login, accepting old and new tokens side by side, and re-encrypting stored data under a versioned format.
- For a new login: random single-use tokens stored as hashes, an opaque or symmetric session, and no public-key cryptography unless something outside the service has to verify it.
- Measurements instead of recalled facts: which post-quantum features your Node build has, whether each host negotiates hybrid key exchange, and how strong your email signing key is.
- A closing report with a status table (part, class, state, action, owner), what changed, what needs your decision, and what sits outside the codebase.

## The four classes

| Class | What it is | When to act |
| --- | --- | --- |
| weak | Breakable with today's computers: MD5 or SHA-1 password hashes, `Math.random` tokens, disabled TLS verification | First |
| harvest | Classical key exchange and public-key encryption. Traffic or ciphertext recorded today can be decrypted later | Now, by moving to a hybrid with ML-KEM, or to symmetric encryption where no public key was needed |
| forge | Classical signatures. Forgeable later, but nothing signed today is harmed after the fact | Make the algorithm swappable now, switch when every verifier can |
| safe | AES, HMAC, SHA-2, Argon2id, random tokens | Leave it |

## How it works

1. Picks the job: upgrade existing cryptography, build new email login, or both.
2. Runs the inventory script, then reads every hit in context. The script gives pointers, not verdicts.
3. Measures the runtime, the hosts the app talks to, and the sending domain's email signing key.
4. Classifies each part, then works in order: weak, harvest, forge.
5. Makes safe fixes directly. Asks before anything users will feel, such as a change that logs people out, a new dependency or a data migration.
6. Reruns the tests and the measurements, then writes the report. Parts the app cannot change are named with their owner instead of patched over.

It does not add ML-KEM or ML-DSA to code that has no public-key cryptography. That would make the code larger and riskier and no safer.

## The scripts

```bash
node scripts/crypto-inventory.mjs [repo-dir]
node scripts/pq-check.mjs runtime
node scripts/pq-check.mjs tls <host[:port]>...
node scripts/pq-check.mjs dkim <domain>...
```

- `crypto-inventory.mjs` lists where the code touches cryptography, grouped by class. It prints only the matched token, never the whole line, and does not read `.env` files.
- `pq-check.mjs runtime` reports what this Node build can do: ML-KEM, ML-DSA, `crypto.argon2`, and whether it can offer the hybrid TLS group.
- `pq-check.mjs tls` reports whether a host negotiates `X25519MLKEM768`. It only performs TLS handshakes and sends no application data.
- `pq-check.mjs dkim` reports the size of the key that signs a domain's email. It only makes public DNS lookups.

All four accept `--json`. You can run them yourself without an agent.

## Requirements

- An agent that reads Agent Skills. It was written and tested with Claude Code.
- Node.js for the scripts. They use built-ins only, so there is nothing to install. Node 24 or later gives full results. Node 22 can negotiate hybrid TLS but cannot name the group, and Node 20 cannot offer it at all, so the `tls` check reports `INCONCLUSIVE` there.
- Network access for the `tls` and `dkim` checks. The inventory and runtime checks work offline.

The instructions apply to any stack. The inventory scans JavaScript, TypeScript, Python, Go, Ruby, PHP, Java, Kotlin, C#, Rust and common config files, but its dependency notes cover npm packages only.

## Install

The skill is the folder. Copy the whole `pqc-login/` folder, with `SKILL.md` at its top level, to one of these places.

**For you, on every project**

macOS and Linux:

```bash
git clone https://github.com/dfrho/skills.git
mkdir -p ~/.claude/skills
cp -R skills/security/pqc-login ~/.claude/skills/
```

Windows (PowerShell):

```powershell
git clone https://github.com/dfrho/skills.git
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills"
Copy-Item -Recurse skills\security\pqc-login "$env:USERPROFILE\.claude\skills\"
```

The `.claude` folder is hidden. To open it, run `open ~/.claude/skills` on macOS (or press Cmd+Shift+. in Finder), `xdg-open ~/.claude/skills` on Linux, or `explorer "$env:USERPROFILE\.claude\skills"` on Windows (or turn on View, Show, Hidden items in File Explorer).

**For one project, shared with your team through git**

From the project's root folder:

```bash
mkdir -p .claude/skills
cp -R /path/to/skills/security/pqc-login .claude/skills/
git add .claude/skills/pqc-login
```

**Check it worked**

The file should sit at `.claude/skills/pqc-login/SKILL.md`, not one folder deeper. Start a new Claude Code session, then type `/pqc-login` or ask "is the login in this app quantum safe?"

## Files

| File | What it is |
| --- | --- |
| `SKILL.md` | The instructions: the four classes, the working rules, the scripts and the closing report |
| `references/upgrade.md` | Playbooks for upgrading existing cryptography, in order of urgency |
| `references/fresh-build.md` | How to build new email login with nothing to migrate later |
| `references/project-baseline.md` | An optional dated snapshot of one repository. It ships empty |
| `scripts/crypto-inventory.mjs` | Lists where a codebase touches cryptography, by class |
| `scripts/pq-check.mjs` | Measures the runtime, a host's TLS key exchange and a domain's email signing key |
| `evals/` | Two sample apps, the checks and the probes used to test the skill. See [evals/README.md](evals/README.md) |

## How it was tested

Tested in December 2026, each time against the same task done without the skill.

- **Audits of three real apps, read-only.** All 22 checks written beforehand passed with and without the skill. The skill made the audits somewhat faster and gave them one report format. It did not change their conclusions.
- **Upgrade of a sample app with weak login cryptography.** 16 of 16 checks with the skill, 14 of 16 without. The skill run took 26.5 minutes against 19.0.
- **New magic-link sign-in on a sample app with no login.** 15 of 15 with the skill, 14 of 15 without. 13.2 minutes against 12.7.

The last two were one run each, so a gap of one or two checks could be chance. Without the skill every planted weakness was still fixed. What the skill added was narrower: a shorter reset-link lifetime, a plain statement that data already copied stays exposed, the email signing key and mail relay named with their owners, and a consistent report. The sample apps and checks are in `evals/` so you can rerun them.

## Limits

- The inventory matches text patterns. It has no rule for a verifier that trusts a token's own algorithm, for tokens stored in the clear, or for tokens that can be reused. Those are found by reading the hits in context, which the instructions require.
- It cannot see inside dependencies, or what the host, CDN or email provider does. The `tls` and `dkim` checks cover part of that from the outside.
- A database driver with its own TLS stack is not covered by the `tls` check.
- The `dkim` check tries common selector names. A provider with random selectors needs the full record name, which the script explains how to find.
- Version facts in the skill were measured in December 2026 and are marked as leads to confirm, because support changes between minor versions.
- It is not a security audit. It covers the cryptography of login, not rate limiting, session revocation or the rest of an app's security.
- The apps in `evals/fixtures/` are deliberately insecure. Do not deploy them or copy code from them.

## License

MIT. See [LICENSE](../../LICENSE).
