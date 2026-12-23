---
name: pqc-login
description: Post-quantum cryptography for login and auth code. Two jobs. Upgrade the cryptography an app already uses (sessions, JWTs, password hashes, tokens, TLS, OAuth), and build new email/password or magic-link login that is quantum-ready from the start. Use this whenever the user mentions post-quantum, PQC, quantum-safe, quantum-resistant, ML-KEM, ML-DSA, Kyber, Dilithium, harvest-now-decrypt-later or crypto agility. Also use it when adding email login, password reset or magic links, when changing how sessions, tokens or passwords are signed, encrypted or hashed, when rotating auth secrets, or when auditing auth cryptography, even if the user never says "quantum".
license: MIT
metadata:
  author: dfrho
  version: "1.0"
---

# Post-quantum login cryptography

Most of a login system is symmetric cryptography and hashing, which quantum computers do not
break. The work is to find the few asymmetric parts, fix the ones an attacker can record
today, make the rest easy to swap, and say plainly where there is nothing to do.

Adding ML-KEM or ML-DSA to code that has no asymmetric cryptography makes it larger and
riskier and no safer. So the right result is often "this part is already fine, and here is
why". Say that instead of inventing work.

## Choose the job

| The user wants | Do this |
| --- | --- |
| To audit, upgrade, migrate or harden cryptography that already exists | Read `references/upgrade.md` and follow it |
| New email/password, magic-link, one-time-code or password-reset login | Read `references/fresh-build.md` and follow it |
| New login added to an app that already has sessions | Run the inventory step of `upgrade.md` first so the new code fits what is there, then follow `fresh-build.md` |

## The four classes

Every piece of cryptography in a login system belongs to one of four classes. Classify before
changing anything, because the class sets the urgency.

| Class | What it is | Why it matters | When to act |
| --- | --- | --- | --- |
| **weak** | MD5 or SHA-1 password hashes, low-iteration PBKDF2, ECB mode, `Math.random` tokens, disabled TLS verification | Breakable with today's computers | First. A classical break is a nearer threat than a quantum one |
| **harvest** | Classical key exchange and public-key encryption: ECDH, X25519, RSA-OAEP, ECDH-ES | Traffic or ciphertext recorded today can be decrypted once a large quantum computer exists | Now, by moving to a hybrid of a classical algorithm and ML-KEM |
| **forge** | Classical signatures: RSA, ECDSA, Ed25519 | A future quantum computer could forge them, but nothing signed today is harmed after the fact | Make the algorithm swappable now. Switch when the library and every verifier support ML-DSA |
| **safe** | AES, ChaCha20, HMAC, SHA-2, HKDF, Argon2id, scrypt, bcrypt, random tokens | The best known quantum attack only halves the effective key length | Leave it. Prefer 256-bit keys and secrets |

Where the usual parts of a login system land:

| Part | Class | Who controls it |
| --- | --- | --- |
| Browser-to-site TLS key exchange | harvest | Host or CDN |
| Server-to-provider TLS (OAuth, database, email API) | harvest | The runtime version and the other host |
| Stored password hash | safe | The app |
| Session as an opaque id, an HMAC-signed token or a symmetric JWE | safe | The app |
| JWT signed with RS, PS, ES or EdDSA algorithms | forge | The app |
| JWE using RSA-OAEP or ECDH-ES | harvest | The app |
| Magic-link, reset and verification tokens, one-time codes | safe | The app |
| OIDC ID-token signature | forge | The identity provider |
| Passkeys | forge | The authenticator and browser |
| TLS certificate signature | forge | The certificate authority |
| DKIM signature on sign-in email | forge, and weak if the RSA key is under 2,048 bits | The email provider and the domain's DNS |
| User data encrypted to a public key and stored | harvest | The app |

One-time tokens are safe because they are random, single-use and short-lived, not because of
any algorithm. Email transport is outside the app's control, and a link recorded in transit
is dead long before anyone could decrypt it.

## Working rules

**Measure instead of recalling.** Support changes between minor versions of runtimes, hosts
and libraries, and it is not guessable. When this skill was written, Node 22 could negotiate
the hybrid TLS group but had no ML-KEM API at all. Run the scripts below, and read the
installed library's own docs or source to learn which algorithms it supports, before naming
an algorithm or an API. Treat every algorithm name in this skill as a lead to confirm.

**Use a hybrid for key exchange and encryption.** Pairing a classical algorithm with ML-KEM
keeps the result at least as strong as what is deployed today, even if the newer algorithm
or its implementation turns out to have a flaw.

**Use existing constructions.** Take hybrid key exchange and encryption from the runtime or a
maintained library. Combining two shared secrets by hand, or building encryption on a raw
KEM, is where mistakes appear that no reviewer will catch.

**Record the algorithm next to the data.** Give every stored hash, token, signature and
ciphertext an algorithm identifier and a key id, and have every verifier check against an
explicit allow-list rather than the algorithm a token claims for itself. This turns the next
migration into a configuration change.

**Check sizes before choosing a post-quantum signature.** An ML-DSA-65 signature is 3,309
bytes, which is 4,412 characters in base64url and more than a 4,096-byte cookie can hold. For
a cookie session the quantum-safe choice is an opaque id or a symmetric token. ML-DSA is for
tokens that other services verify.

**Ask before a change users will feel.** Rotating a session secret can log everyone out.
Changing a password hash needs a migration that runs over many logins. A new dependency or
datastore changes the project. Make safe in-place fixes directly. For the others, state the
effect and get a yes first.

**Report what the app cannot change.** Certificate signatures, the algorithm an identity
provider signs with, passkey algorithms and email transport belong to someone else. Name the
owner rather than adding code that only looks like a fix.

## Tools

The scripts are in `scripts/` next to this file. `<skill-dir>` below is this skill's base
directory, which is shown when the skill loads. They work on whichever repository they are
pointed at, so the skill behaves the same installed in one project or for every project.
When a command goes into an answer for the user, write the real path, not `<skill-dir>`.

```bash
node <skill-dir>/scripts/crypto-inventory.mjs [repo-dir]
node <skill-dir>/scripts/pq-check.mjs runtime
node <skill-dir>/scripts/pq-check.mjs tls <host[:port]>...
node <skill-dir>/scripts/pq-check.mjs dkim <domain>...
```

- `crypto-inventory.mjs` lists where the code touches cryptography, grouped by class,
  including secrets compared with `===`. It prints only the matched token, never the whole
  line, and does not read `.env` files. Its hits are pointers: read each one in context
  before classifying it. It cannot see inside dependencies or the host.
- `pq-check.mjs runtime` reports which post-quantum primitives this Node build has. Run it
  with the Node version that runs in production, which may differ from the local one.
- `pq-check.mjs tls` reports whether each host negotiates the hybrid group
  `X25519MLKEM768`, and whether this Node version offers it by default. It only performs
  TLS handshakes.
- `pq-check.mjs dkim` reports the size of the key that signs a domain's email. Run it on
  the domain that sends sign-in email. It tries common selector names and says how to find
  the selector when none of them match. It only makes DNS lookups.

All four accept `--json`.

## Finishing

End with this report so the user can see what is true now and what is theirs to decide.

```markdown
## Post-quantum status
| Part | Class | State | Action | Owner |
| --- | --- | --- | --- | --- |

## Changed
## Needs your decision
## Outside this codebase
```

Give each row a state of "fine as is", "fixed", "planned" or "not ours". Put anything that
would log users out, add a dependency or migrate stored data under "Needs your decision".

## Project baseline

`references/project-baseline.md` may hold a dated snapshot of one repository. Use it only
when its `Repository:` line names the repo you are working in, and confirm it before relying
on it. In any other repo there is no baseline, so start from the inventory. If an audit
shows the snapshot is out of date, say so and offer to update it.

Follow the repo's own conventions file (`CLAUDE.md` or `AGENTS.md`) for code style.

## Test material

`evals/` holds two deliberately weak sample apps and the checks used to test this skill. It
is not guidance. Do not read it or copy from it while doing a task.
