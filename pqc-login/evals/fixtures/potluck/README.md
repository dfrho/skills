# Potluck

Plan a shared meal. Hosts post an event, guests say what they will bring.

## Running

```bash
npm start
npm test
```

## How it fits together

- `src/server.js` holds the HTTP routes and the two HTML pages.
- `src/db.js` opens the SQLite database and applies migrations in order.
- `src/mailer.js` sends email through the mail relay's HTTP API.
- `src/config.js` reads the environment.

There are no runtime dependencies by design. Everything uses Node built-ins.

Tests build their addresses with the `address()` helper in `test/helpers.js`.

## Sign-in

There is none yet. A host is whoever types a host email when posting an event, which is
taken on trust. Accounts are created with `POST /users` and are not verified.

## Configuration

| Variable | Default |
| --- | --- |
| `PORT` | `3000` |
| `DB_PATH` | `./data/potluck.db` |
| `APP_URL` | `https://potluck.example` |
| `MAIL_API_URL` | `https://api.mailrelay.example/v1/send` |
| `MAIL_API_KEY` | none |
| `MAIL_DOMAIN` | `mail.potluck.example` (mail is sent from `hello` at this domain) |

Production runs on Node 24 behind the host's load balancer, which terminates TLS.
