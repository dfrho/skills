# Upgrading existing cryptography

Work in this order: inventory, classify, fix weak items, fix harvest items, make forge items
swappable, verify, report. The order matters because a weak item is exploitable today, a
harvest item is being recorded today, and a forge item can wait for the ecosystem.

## Contents

1. Inventory
2. Classify and prioritise
3. Playbooks
   - Weak items
   - Password hashes
   - Symmetric secrets and keys
   - Asymmetric JWT signing
   - Asymmetric encryption of stored data
   - TLS at the edge
   - Outbound TLS
   - One-time tokens
   - Sign-in email domain
   - OAuth and OIDC sign-in
   - Passkeys
4. Verify
5. Report

## 1. Inventory

Run the inventory script, then read every hit in context. `<skill-dir>` is this skill's
base directory, as in `SKILL.md`.

```bash
node <skill-dir>/scripts/crypto-inventory.mjs <repo-dir>
```

The script only sees patterns in the project's own source. Cover the rest by hand:

- **The auth library.** Find how the installed version protects its session token and its
  one-time tokens by reading its docs or its source in `node_modules`. Do not assume from
  memory; defaults differ between major versions.
- **The runtime.** Run `pq-check.mjs runtime`. Compare the local Node version with the one
  production uses (`engines` in `package.json`, the host's project settings).
- **The edge.** Run `pq-check.mjs tls` against the production domain.
- **Outbound calls.** List every external host the server sends credentials or personal data
  to: identity providers, database, email API, storage. Run `pq-check.mjs tls` against each.
- **The sending domain.** If the app emails sign-in links, codes or password resets, run
  `pq-check.mjs dkim` against the domain it sends from.
- **Infrastructure config.** Reverse-proxy and load-balancer TLS settings, database
  connection strings, anything that pins TLS versions, groups or ciphers.
- **Stored data.** Ask what stored data is encrypted and how its keys are wrapped.
- **Secrets.** Find out how each symmetric secret was generated and how long it is, without
  printing it. A key-derivation step does not add entropy, so a secret a person typed is the
  weak point however strong the algorithm around it.

## 2. Classify and prioritise

Give each item one of the four classes from `SKILL.md`.

For each harvest item, ask how long the protected data stays sensitive. A session cookie
recorded today is worthless once it expires. A password that is never changed, or a personal
record, is not. Work on the long-lived data first.

## 3. Playbooks

### Weak items

| Found | Change to | Rollout |
| --- | --- | --- |
| Password hash with MD5, SHA-1, or any fast or unsalted hash | Argon2id | Rehash on login, see below |
| PBKDF2 with a low iteration count | Argon2id, or raise iterations to the current OWASP figure | Rehash on login |
| Tokens from `Math.random`, timestamps or UUID v1 | 32 bytes from the runtime's secure random source | In place; old tokens expire on their own |
| Tokens compared with `===` | Look up by hash, or use a constant-time compare | In place |
| Tokens stored in plaintext | Store only a SHA-256 hash of the token | In place for new tokens; expire the old ones |
| ECB mode, a fixed IV, or the removed `createCipher` API | AES-256-GCM with a fresh random 96-bit nonce per message | Stored data needs re-encrypting: ask first |
| TLS verification disabled | Enable it and fix the certificate problem it was hiding | In place |
| Signing secret that is short or chosen by a person | 32 random bytes | Rotation, see below: ask first |
| JWT verification that trusts the token's own `alg` | An explicit allow-list of algorithms | In place |
| DKIM key for the sending domain is RSA under 2,048 bits | A 2,048-bit key | A provider and DNS change, not code: report it with its owner |

### Password hashes

A hash cannot be converted without the password, so the upgrade happens as users log in.

1. Make the stored value self-describing: a PHC-format string, or a column naming the
   algorithm and parameters.
2. On a successful login against the old algorithm, compute the new hash and replace the old
   one in the same request.
3. For accounts that have not logged in, wrap the old hash: store
   `Argon2id(old_hash)` and mark the row as wrapped. This removes every weak hash from the
   database at once. On the next login, verify through both steps and then store a direct
   Argon2id hash.
4. After a stated window, require a reset for anything still on the old path.

Use the same check-on-login step later to raise Argon2id parameters.

### Symmetric secrets and keys

Session secrets and HMAC keys are already class safe when they are at least 32 random bytes.
If one is weak or must be rotated:

1. Have the verifier accept both the new and the old secret.
2. Switch the issuer to the new secret.
3. Remove the old secret after the longest token lifetime has passed.

If the library accepts only one secret, rotation logs everyone out. Say so and ask first.

### Asymmetric JWT signing

Decide in this order.

1. **Does anything outside this service verify these tokens?** If not, the asymmetric
   signature buys nothing. Move to a symmetric algorithm with a 32-byte random secret, or to
   opaque server-side sessions. That removes the quantum question rather than postponing it.
   Roll out with the accept-both, switch, remove steps above.
2. **If other services do verify them**, keep the current algorithm for now and make it
   swappable: a `kid` on every token, a JWKS that can serve several keys at once, an
   algorithm allow-list in each verifier, access tokens that live for minutes, and refresh
   tokens that are opaque and held server-side.
3. **Move to ML-DSA only when** the JOSE library used by the issuer and by every verifier
   supports it, and the token still fits where it travels. Check each library's installed
   docs. Publish the new key, let verifiers accept both, switch the issuer, then remove the
   old key after the longest token lifetime.

Use the algorithm identifiers the library documents. Do not make up an `alg` value.

### Asymmetric encryption of stored data

Look for JWE with RSA-OAEP or ECDH-ES, data keys wrapped with `publicEncrypt`, PGP, and
sealed boxes.

- If the same service both encrypts and decrypts, a public key was never needed. Wrap the
  data keys with AES-256 under a key from the secret manager or KMS.
- If the sender must not hold the decryption key, use a hybrid KEM from a maintained
  library, for example HPKE with a hybrid KEM where the library provides one.
- With envelope encryption only the wrapped data keys need redoing, not the bulk data.

Be straight about the limit: ciphertext an attacker has already copied stays exposed.
Re-wrapping protects future captures only. Where the underlying secret can be changed, as a
password can, change it. Where it cannot, as with a personal record, say so in the report.

### TLS at the edge

```bash
node <skill-dir>/scripts/pq-check.mjs tls <production-domain>
```

- `HYBRID`: done. Record the date in the report.
- `CLASSICAL_ONLY`: this is a host, CDN or reverse-proxy setting. It needs TLS 1.3, a TLS
  library that has the hybrid group, and a configuration that does not pin groups to
  classical ones. No application code fixes it. Report it with its owner.
- `INCONCLUSIVE`: the local Node cannot offer the hybrid group. Rerun on a newer Node.

Remove application settings that pin `ecdhCurve` or `ciphers` unless there is a recorded
reason for them, because a pinned list silently excludes the hybrid group.

### Outbound TLS

Run the same check against each external host, using the production Node version.

Measured on 2026-12-04, as a starting expectation to confirm:

| Node | OpenSSL | Hybrid TLS by default | ML-KEM, ML-DSA and `crypto.argon2` |
| --- | --- | --- | --- |
| 26.13 | 3.5.9 | Yes | Yes |
| 24.22 | 3.5.9 | Yes | Yes |
| 22.22 | 3.5.5 | Yes, though this version cannot name the group | No |
| 20.18 | 3.0.15 | No | No |

- If the runtime's default is not hybrid, the fix is a Node upgrade.
- If the host is `CLASSICAL_ONLY`, the fix is on the provider's side. Report it.
- A database driver with its own TLS stack is not covered by this check. Read the driver's
  docs.

### One-time tokens

Magic-link, reset and verification tokens are safe when all four hold: at least 128 random
bits, stored only as a hash, single-use, and short-lived. Fix whichever is missing.

### Sign-in email domain

```bash
node <skill-dir>/scripts/pq-check.mjs dkim <sending-domain>
```

The DKIM key signs every email the domain sends. Forging it does not let anyone sign in,
but it lets them send mail that passes as the domain, which is how sign-in links get
phished.

- `WEAK` (RSA under 2,048 bits): a classical weakness today. The key belongs to the email
  provider and the domain's DNS, so report it with that owner. The usual fix is a longer key
  published under a new selector, signing switched to it, then the old selector retired.
- `OK`: still a classical signature, so it stays a forge item for the provider to migrate.
- No key found: the provider may use a selector the probe does not know. Read the `s=` tag
  of the `DKIM-Signature` header in a delivered message and rerun with the full record name.

### OAuth and OIDC sign-in

- **ID-token signatures** are chosen by the provider, so they are forge items the app cannot
  migrate. Make sure the library validates against the provider's published key set rather
  than a pinned key, so the provider's own algorithm change flows through, and keep the
  library current.
- **The client secret** is a bearer secret sent over TLS. Its protection is the outbound TLS
  check above.
- **State, nonce and PKCE** values are random values and hashes: safe.

### Passkeys

Passkey signatures are forge items chosen by the authenticator. Store the algorithm with
each credential, and keep the list of accepted algorithms a list, so a post-quantum
algorithm can be added when browsers and authenticators ship one.

## 4. Verify

- Run the project's tests and lint.
- Add tests for each transition path: an old token is still accepted, a new one is issued,
  an old password hash verifies and is replaced.
- Rerun the inventory and the `pq-check.mjs` commands and compare with the first run.
- Confirm an existing session still works after the change, unless a logout was agreed.

## 5. Report

Use the report template in `SKILL.md`. Include the commands run and their dated results, so
the next audit can tell what changed.
