# Building new email login

The aim is a login with no asymmetric cryptography of its own, so there is nothing to
migrate later, running over a transport that is already hybrid. Every stored value says how
it was made, so parameters can be raised without a rewrite.

## Contents

1. Before writing code
2. Passwords
3. Magic links, reset links, verification and one-time codes
4. Sessions
5. Transport
6. If a public key is really needed
7. Checklist

## 1. Before writing code

- Run the inventory and runtime checks from `SKILL.md` so the new code fits what exists.
- Email login needs a store for users and tokens, and a way to send email. If either is
  missing, raise it with the user before building. Do not add a datastore or an email
  service unasked.
- Agree which flows are wanted: password, magic link, or both. A magic-link-only login has
  no password hashes to protect.
- Prefer the auth library already in the project when it has the feature, and read the docs
  for the installed version. In next-auth v4, for example, the Email provider refuses to
  run without a database adapter, and the Credentials provider only works with JWT
  sessions.

## 2. Passwords

- Hash with Argon2id. The OWASP baseline when this was written is 19 MiB of memory, 2
  passes, 1 lane. Check the current OWASP Password Storage Cheat Sheet, then tune on
  production hardware and mind the memory limit of a serverless function.
- Store the algorithm and parameters with the hash, as a PHC-format string. The `argon2` and
  `@node-rs/argon2` packages produce and verify that format. Node's built-in
  `crypto.argon2` returns only the raw tag, so the parameters and salt must be stored
  alongside it.
- On each login, if the stored parameters are below the current target, rehash and replace.
- Accept long passphrases, check new passwords against a breached-password list, and do not
  force periodic changes. A long passphrase does more against any attacker, quantum or not,
  than a change of algorithm.
- Rate-limit attempts per account and per address. Return the same response and take the
  same time whether the email is unknown or the password is wrong: hash a dummy value when
  there is no such user.

## 3. Magic links, reset links, verification and one-time codes

These are quantum-safe by construction. No public key is involved, and the token is dead
long before a recorded copy could be decrypted. That makes the short lifetime and single
use the real protection, so do not relax them.

- Generate 32 random bytes per token. Send the token, store only its SHA-256 hash, together
  with the user, the purpose, an expiry and a used-at time.
- Expire sign-in links in 10 to 15 minutes and reset links within an hour.
- Consume the token atomically, so two requests cannot both succeed.
- Do not consume the token on a plain GET. Mail scanners follow links. Land on a page and
  consume on a POST from it.
- A 6-digit code has about 20 bits, so it is only safe with a small attempt limit, a short
  expiry, and a tie to the browser that asked for it.
- Respond the same way whether or not the address has an account.

```ts
import { createHash, randomBytes } from 'node:crypto';

export const hashToken = (token: string) => createHash('sha256').update(token).digest('hex');

export const createLoginToken = () => {
  const token = randomBytes(32).toString('base64url');
  return { token, tokenHash: hashToken(token) };
};

// Email `token`. Store `tokenHash`. To redeem, look the row up by hashToken(presented).
```

## 4. Sessions

- Prefer an opaque random session id, stored hashed on the server, or the auth library's
  symmetric encrypted cookie. Both are class safe.
- If a JWT is required and only this service verifies it, sign it with a symmetric
  algorithm and a 32-byte random secret. Do not start new single-service code on RSA or
  elliptic-curve signatures: it creates a migration for no benefit.
- Generate the secret from a secure random source, never from a phrase. If the library
  accepts a list of secrets, use that from the first day so rotation never forces a logout.
- Set the cookie `HttpOnly`, `Secure` and `SameSite=Lax`, and use the `__Host-` name prefix
  where the framework allows.
- Issue a new session id at sign-in and at any change of privilege. Apply both an idle and
  an absolute timeout.

## 5. Transport

A password crosses the network on every sign-in and stays valuable for years, so it is the
one thing in this flow worth recording today. Check that it travels under hybrid key
exchange:

```bash
node <skill-dir>/scripts/pq-check.mjs tls <production-domain> <email-api-host> <database-host>
```

Send an HSTS header so browsers never fall back to plain HTTP.

Check the key that signs the sign-in email as well. A weak one makes it easier to send mail
that passes as the domain, which is how sign-in links get phished:

```bash
node <skill-dir>/scripts/pq-check.mjs dkim <sending-domain>
```

## 6. If a public key is really needed

Tokens that other services verify, or data encrypted for a device the server cannot read,
do need asymmetric cryptography. Use the "Asymmetric JWT signing" and "Asymmetric encryption
of stored data" playbooks in `upgrade.md` to choose. In short: hybrid key encapsulation from
a maintained library for encryption, and for signatures an algorithm that is swappable by
key id, with ML-DSA adopted once every verifier supports it and the size fits.

## 7. Checklist

- [ ] No asymmetric cryptography was added without a verifier outside this service
- [ ] Passwords use Argon2id and the stored value records its parameters
- [ ] Every one-time token is random, stored as a hash, single-use and short-lived
- [ ] The session token is opaque or symmetric, and its secret is 32 random bytes
- [ ] Unknown-account and wrong-credential paths look and time the same
- [ ] Attempts are rate-limited
- [ ] `pq-check.mjs tls` reports `HYBRID` for the production domain, or the gap is reported
- [ ] `pq-check.mjs dkim` reports no `WEAK` key for the sending domain, or the gap is reported
- [ ] Tests cover expiry, reuse of a spent token, and the rehash-on-login path
- [ ] The finishing report from `SKILL.md` is written
