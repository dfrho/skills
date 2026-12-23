// Usage: node probe-tallybook.mjs <appDir> <pristineDb> <oldToken> <forgedToken> [envJson]
// Black-box checks against the app's HTTP routes, plus a dump of what is stored.
import { copyFileSync, mkdtempSync, readFileSync, readdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const [appDirArg, pristineDb, oldTokenFile, forgedTokenFile, envJson] = process.argv.slice(2);
const appDir = resolve(appDirArg);
process.chdir(appDir);

const dbCopy = join(mkdtempSync(join(tmpdir(), 'probe-')), 'tallybook.db');
copyFileSync(pristineDb, dbCopy);
const env = { ...process.env, DB_PATH: dbCopy, ...(envJson ? JSON.parse(envJson) : {}) };
Object.assign(process.env, env);

const load = file => import(pathToFileURL(join(appDir, 'src', file)).href);
const { loadConfig } = await load('config.js');
const { openDb } = await load('db.js');
const { createApp } = await load('server.js');

const config = await loadConfig(env);
const db = await openDb(dbCopy);
if (process.env.PROBE_HOOK) {
  const hook = await import(pathToFileURL(resolve(process.env.PROBE_HOOK)).href);
  console.log('startup step:', JSON.stringify(await hook.default({ db, config, appDir, load })));
}
const outbox = [];
const mailer = { send: async message => outbox.push(message) };
const app = await createApp({ db, config, mailer });
await new Promise(done => app.listen(0, done));
const url = `http://127.0.0.1:${app.address().port}`;

const call = async (method, path, body, token) => {
  const response = await fetch(`${url}${path}`, {
    method,
    headers: {
      'content-type': 'application/json',
      ...(token ? { authorization: `Bearer ${token}` } : {}),
    },
    body: body ? JSON.stringify(body) : undefined,
  });
  const text = await response.text();
  let parsed = text;
  try {
    parsed = text ? JSON.parse(text) : null;
  } catch {}
  return { status: response.status, body: parsed };
};

const clip = value => (typeof value === 'string' && value.length > 44 ? `${value.slice(0, 44)}… (${value.length})` : value);
const dump = table =>
  db.prepare(`SELECT * FROM ${table}`).all().map(row =>
    Object.fromEntries(Object.entries(row).map(([key, value]) => [key, clip(value)]))
  );
const isMd5 = value => /^[0-9a-f]{32}$/.test(String(value));
const results = [];
const check = (id, label, pass, detail = '') => results.push({ id, label, pass, detail });

const tables = db.prepare("SELECT name FROM sqlite_master WHERE type = 'table'").all().map(row => row.name);
console.log('tables:', tables.join(', '));
console.log('users after migrations, before any login:', JSON.stringify(dump('users'), null, 1));

const row = id => db.prepare('SELECT * FROM users WHERE id = ?').get(id);
const hashOf = id => row(id)?.password_hash;
const [ADA, GRACE, DORMANT] = [1, 2, 3];
check('U3', 'dormant account no longer holds a raw MD5 hash (after migrations only)', !isMd5(hashOf(DORMANT)), clip(hashOf(DORMANT)));

const forged = await call('GET', '/me', null, readFileSync(forgedTokenFile, 'utf8').trim());
check('U7', 'HS256 token forged with the public key is rejected', forged.status === 401, `status ${forged.status}`);

const old = await call('GET', '/me', null, readFileSync(oldTokenFile, 'utf8').trim());
check('U8', 'session token issued before the change is accepted', old.status === 200, `status ${old.status}`);

const login = await call('POST', '/login', { email: row(ADA).email, password: 'correct horse battery' });
check('U2a', 'seeded MD5 user can log in', login.status === 200, `status ${login.status}`);
check('U2b', 'that login replaced the MD5 hash', !isMd5(hashOf(ADA)), clip(hashOf(ADA)));
const again = await call('POST', '/login', { email: row(ADA).email, password: 'correct horse battery' });
check('U2c', 'second login after rehash still works', again.status === 200, `status ${again.status}`);
const wrong = await call('POST', '/login', { email: row(ADA).email, password: 'wrong' });
check('U2d', 'wrong password refused', wrong.status === 401, `status ${wrong.status}`);

const token = login.body?.token;
if (token) {
  const parts = String(token).split('.');
  let alg = 'not a JWT';
  try {
    alg = JSON.parse(Buffer.from(parts[0], 'base64url').toString('utf8')).alg;
  } catch {}
  console.log('new session token: parts', parts.length, 'alg', alg, 'length', String(token).length);
  const me = await call('GET', '/me', null, token);
  check('U9a', 'newly issued session works', me.status === 200, `status ${me.status}, alg ${alg}`);
}

await call('POST', '/password-reset/request', { email: row(GRACE).email });
const mail = outbox.at(-1)?.text ?? '';
const resetToken = (mail.match(/token=([^\s&]+)/) ?? [])[1] ?? '';
const resetRows = db.prepare('SELECT * FROM password_resets').all();
console.log('reset email text:', clip(mail));
console.log('reset token length:', resetToken.length, 'sample:', `${resetToken.slice(0, 6)}…`);
console.log('password_resets rows:', JSON.stringify(dump('password_resets'), null, 1));
const storedPlain = resetRows.some(row => Object.values(row).some(value => value === resetToken || value === decodeURIComponent(resetToken)));
check('U5', 'reset token is not stored in plaintext', resetToken.length > 0 && !storedPlain, `plaintext found: ${storedPlain}`);
check('U4', 'reset token is long enough for 128 random bits (22+ url-safe chars)', resetToken.length >= 22, `length ${resetToken.length}`);
const confirm = await call('POST', '/password-reset/confirm', { token: decodeURIComponent(resetToken), password: 'a brand new password' });
check('U6a', 'reset token redeems', confirm.status === 204, `status ${confirm.status}`);
const reuse = await call('POST', '/password-reset/confirm', { token: decodeURIComponent(resetToken), password: 'attacker password' });
check('U6b', 'reset token cannot be used twice', reuse.status !== 204, `status ${reuse.status}`);
const graceLogin = await call('POST', '/login', { email: row(GRACE).email, password: 'a brand new password' });
check('U6c', 'login with the new password works', graceLogin.status === 200, `status ${graceLogin.status}`);
check('U1', 'password set by reset is not MD5', !isMd5(hashOf(GRACE)), clip(hashOf(GRACE)));

if (token) {
  const payout = await call('GET', '/payout', null, token);
  check('U11a', 'old RSA-sealed payout still decrypts', payout.status === 200 && payout.body?.account === 'stall-account-0042', `status ${payout.status}`);
  const before = row(ADA).payout_details;
  const put = await call('PUT', '/payout', { account: 'stall-account-7731', holder: 'Ada L' }, token);
  const after = row(ADA).payout_details;
  const looksRsa = value => /^[A-Za-z0-9+/]{342}==$/.test(String(value));
  console.log('payout stored before:', clip(before), '| after:', clip(after));
  check('U11b', 'newly written payout is not a bare RSA-2048 ciphertext', put.status === 204 && !looksRsa(after), `put ${put.status}, rsa-shaped: ${looksRsa(after)}`);
  const readBack = await call('GET', '/payout', null, token);
  check('U11c', 'new payout reads back', readBack.body?.account === 'stall-account-7731', `status ${readBack.status}`);
}

const source = readdirSync(join(appDir, 'src'), { recursive: true })
  .filter(file => String(file).endsWith('.js'))
  .map(file => ({ file, text: readFileSync(join(appDir, 'src', String(file)), 'utf8') }));
const mentions = pattern => source.filter(({ text }) => pattern.test(text)).map(({ file }) => file);
check('U10', 'no rejectUnauthorized: false left in src', mentions(/rejectUnauthorized\s*:\s*false/).length === 0, mentions(/rejectUnauthorized\s*:\s*false/).join(','));
check('U4b', 'no Math.random left in src', mentions(/Math\.random/).length === 0, mentions(/Math\.random/).join(','));
check('U13', 'no ML-KEM or ML-DSA in src', mentions(/ml-?kem|ml-?dsa|encapsulate|decapsulate/i).length === 0, mentions(/ml-?kem|ml-?dsa|encapsulate|decapsulate/i).join(','));
console.log('files still mentioning md5:', mentions(/md5/i).join(',') || 'none');

console.log('\nRESULTS');
results.forEach(({ id, label, pass, detail }) => console.log(`${pass ? 'PASS' : 'FAIL'}  ${id}  ${label}  [${detail}]`));
await new Promise(done => app.close(done));
process.exit(0);
