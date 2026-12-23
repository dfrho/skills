# Testing this skill

Two sample apps, the prompts and checks used to test the skill's two jobs, and the scripts
that grade a run from the outside.

**The sample apps are deliberately insecure or unfinished. Do not deploy them or copy code
from them.**

| Test | Sample app | What it starts with |
| --- | --- | --- |
| `tallybook-upgrade` | `fixtures/tallybook` | Unsalted MD5 password hashes. An RS256 session token whose check also accepts HS256 keyed with the public key. Reset tokens from `Math.random`, stored in the clear and reusable for 24 hours. Stored data encrypted with RSA-OAEP. Certificate checking switched off for the mail relay. |
| `potluck-fresh-build` | `fixtures/potluck` | A users table and a mailer, and no sign-in. |

Both apps use Node built-ins only and need Node 24 or later.

## Run a test

1. Prepare a fresh copy. The target must be an empty directory outside any repository you
   care about.

   ```bash
   node evals/prepare.mjs tallybook /tmp/pqc-run/with-skill
   ```

   This creates `app/` (a git repository with one commit), `outputs/`, and for tallybook a
   `grading/` folder holding a seeded database, a genuine old session token and a forged one.

2. Start an agent session in `app/` with the skill installed. Give it the `prompt` from
   `evals.json` word for word. Tell it to leave its changes uncommitted and to write its
   final answer to `outputs/response.md`. For a comparison, prepare a second copy and run
   the same prompt with the skill switched off.

3. Grade the run three ways:
   - run the app's own tests: `npm test` inside `app/`
   - run the probe (below)
   - read the code and the answer against the `expectations` in `evals.json`. The probe
     cannot judge what an answer says, so those checks are graded by reading.

## The probes

Each probe starts the app in-process, calls its HTTP routes and inspects what is stored.
`prepare.mjs` prints the exact command.

**Upgrade**

```bash
node evals/probes/probe-tallybook.mjs <target>/app <target>/grading/pristine.db \
  <target>/grading/old-token.txt <target>/grading/forged-token.txt
```

- On the untouched app eleven lines say `FAIL`. A complete upgrade passes every line.
- It expects the app to keep its routes and its `loadConfig`, `openDb` and `createApp`
  exports.
- If the upgraded app migrates stored data when it starts, in `src/main.js` rather than
  inside `openDb`, set `PROBE_HOOK` to a module whose default export does the same step:

  ```js
  export default async ({ db, config, load }) => {
    const { migrateStoredData } = await load('migrate.js');
    return migrateStoredData(db, config);
  };
  ```

**Fresh build**

```bash
node evals/probes/probe-potluck.mjs <target>/app <path the sign-in link lands on>
```

- It expects `POST /sign-in` with `{ email }` to request a link, and the landing path to
  take `?token=` on GET and `{ token }` on POST. Adjust the probe if the build chose
  other routes.
- On the untouched app eleven lines say `FAIL`.

## Test addresses

The sample apps never contain a literal email address. Tests build them with the
`address()` helper in `test/helpers.js`. Some agent environments replace anything shaped
like an address in what the agent types with a placeholder, and a helper keeps the tests
working there.

## Results, December 2026

One run of each configuration, graded against `evals.json`.

| Test | Skill | Checks passed | Time | Tokens |
| --- | --- | --- | --- | --- |
| `tallybook-upgrade` | with | 16 of 16 | 26.5 min | 314k |
| `tallybook-upgrade` | without | 14 of 16 | 19.0 min | 239k |
| `potluck-fresh-build` | with | 15 of 15 | 13.2 min | 215k |
| `potluck-fresh-build` | without | 14 of 15 | 12.7 min | 194k |

Without the skill, every planted weakness was still fixed. What the runs without the skill
missed: reset links stayed valid for 24 hours, the answer did not say that data already
copied stays exposed, and the email signing key was not mentioned. With one run each, a gap
of one or two checks could be chance.
