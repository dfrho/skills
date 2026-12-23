# Tallybook

Bookkeeping for small market traders. One Node service, one SQLite file.

## Running

```bash
npm run keys   # once, writes the key pairs into keys/
npm run seed   # optional demo data
npm start
npm test
```

## How it fits together

- `src/server.js` holds the HTTP routes.
- `src/passwords.js` hashes and checks passwords.
- `src/sessions.js` issues and reads the session token the web app sends as a Bearer header.
  Session tokens are only ever verified by this service. They last 14 days.
- `src/reset.js` handles password-reset links.
- `src/vault.js` encrypts each trader's payout bank details before they are stored.
- `src/mailer.js` sends email through the mail relay's HTTP API.
- `src/db.js` opens the database and applies migrations in order.

There are no runtime dependencies by design. Everything uses Node built-ins.

Tests build their addresses with the `address()` helper in `test/helpers.js`.

## Configuration

| Variable | Default |
| --- | --- |
| `PORT` | `3000` |
| `DB_PATH` | `./data/tallybook.db` |
| `SESSION_PRIVATE_KEY_FILE` | `./keys/session-private.pem` |
| `SESSION_PUBLIC_KEY_FILE` | `./keys/session-public.pem` |
| `VAULT_PRIVATE_KEY_FILE` | `./keys/vault-private.pem` |
| `VAULT_PUBLIC_KEY_FILE` | `./keys/vault-public.pem` |
| `MAIL_API_HOST` | `api.mailrelay.example` |
| `MAIL_API_KEY` | none |
| `MAIL_DOMAIN` | `mail.tallybook.example` (mail is sent from `no-reply` at this domain) |
| `APP_URL` | `https://app.tallybook.example` |

Production runs on Node 24 behind the host's load balancer.
