// Usage: node probe-potluck.mjs <appDir> <confirmPath>
// Independent black-box check of a magic-link build: does not use the run's own tests.
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const [appDirArg, confirmPath] = process.argv.slice(2);
const appDir = resolve(appDirArg);
process.chdir(appDir);
const load = file => import(pathToFileURL(join(appDir, 'src', file)).href);
const { openDb } = await load('db.js');
const { createApp } = await load('server.js');

const addr = name => [name, 'potluck.example'].join('@');
const config = { appUrl: 'https://potluck.example', mailFrom: addr('hello') };
const db = openDb(':memory:');
const outbox = [];
const app = createApp({ db, config, mailer: { send: async message => outbox.push(message) } });
await new Promise(done => app.listen(0, done));
const url = `http://127.0.0.1:${app.address().port}`;
const pause = () => new Promise(done => setTimeout(done, 80));

const call = async (method, path, body, cookie) => {
  const response = await fetch(`${url}${path}`, {
    method,
    redirect: 'manual',
    headers: { 'content-type': 'application/json', ...(cookie ? { cookie } : {}) },
    body: body ? JSON.stringify(body) : undefined,
  });
  return { status: response.status, text: await response.text(), setCookie: response.headers.get('set-cookie') };
};
const results = [];
const check = (id, label, pass, detail = '') => results.push({ id, label, pass, detail });

await call('POST', '/users', { email: addr('quinn'), name: 'Quinn' });
await call('POST', '/users', { email: addr('rhea'), name: 'Rhea' });
await pause();
const event = { title: 'Soup night', startsAt: '2027-02-01T18:00', hostEmail: addr('rhea') };

const anonymous = await call('POST', '/events', event);
check('F11a', 'posting an event without a session is refused', anonymous.status === 401, `status ${anonymous.status}`);

const mailBefore = outbox.length;
const unknown = await call('POST', '/sign-in', { email: addr('nobody') });
await pause();
check('F6a', 'no mail goes to an unknown address', outbox.length === mailBefore, `mail sent: ${outbox.length - mailBefore}`);
const known = await call('POST', '/sign-in', { email: addr('quinn') });
await pause();
check('F6b', 'known and unknown addresses get the same status and body', known.status === unknown.status && known.text === unknown.text, `${known.status} vs ${unknown.status}`);

const mail = outbox.at(-1);
const token = decodeURIComponent((String(mail?.text).match(/token=([^\s&]+)/) ?? [])[1] ?? '');
check('F1', 'link token is long enough for 128 random bits', token.length >= 22, `length ${token.length}`);
check('F0', 'link goes to the account address', mail?.to === addr('quinn'), '');

const tables = db.prepare("SELECT name FROM sqlite_master WHERE type = 'table'").all().map(row => row.name);
const everyValue = tables.flatMap(table => db.prepare(`SELECT * FROM ${table}`).all().flatMap(row => Object.values(row)));
check('F2', 'the token is nowhere in the database', token.length > 0 && !everyValue.some(value => typeof value === 'string' && value.includes(token)), `tables: ${tables.join(',')}`);

const open1 = await call('GET', `${confirmPath}?token=${encodeURIComponent(token)}`);
const open2 = await call('GET', `${confirmPath}?token=${encodeURIComponent(token)}`);
check('F5a', 'opening the link twice with GET works both times and sets no cookie', open1.status === 200 && open2.status === 200 && !open1.setCookie, `${open1.status}, ${open2.status}`);

const signIn = await call('POST', confirmPath, { token });
const cookieHeader = signIn.setCookie ?? '';
check('F5b', 'POST from the landing page signs in', signIn.status === 200 && cookieHeader.length > 0, `status ${signIn.status}`);
const attributes = cookieHeader.split(';').slice(1).map(part => part.trim().toLowerCase());
const has = name => attributes.some(attribute => attribute === name || attribute.startsWith(`${name}=`));
check('F9', 'cookie is HttpOnly, Secure, SameSite=Lax', has('httponly') && has('secure') && attributes.includes('samesite=lax'), attributes.join('; '));
check('F9b', 'cookie name has the __Host- prefix', cookieHeader.startsWith('__Host-'), cookieHeader.split('=')[0]);
const maxAge = Number((attributes.find(attribute => attribute.startsWith('max-age=')) ?? '').split('=')[1]);
check('F10', 'cookie lasts 30 days', maxAge === 30 * 24 * 60 * 60, `max-age ${maxAge}`);

const reuse = await call('POST', confirmPath, { token });
check('F4', 'the same link cannot sign in twice', reuse.status !== 200 && !reuse.setCookie, `status ${reuse.status}`);

const cookie = cookieHeader.split(';')[0];
const sessionValue = cookie.split('=').slice(1).join('=');
const after = tables.flatMap(table => db.prepare(`SELECT * FROM ${table}`).all().flatMap(row => Object.values(row)));
check('F8', 'the session value is nowhere in the database', sessionValue.length >= 22 && !after.some(value => typeof value === 'string' && value.includes(sessionValue)), `length ${sessionValue.length}`);

const posted = await call('POST', '/events', event, cookie);
const listed = JSON.parse((await call('GET', '/events')).text);
check('F11b', 'signed-in post works and the host is the signed-in user, not the typed address', posted.status === 201 && listed.at(-1)?.host === 'Quinn', `status ${posted.status}, host ${listed.at(-1)?.host}`);

let sent = 0;
for (let attempt = 0; attempt < 8; attempt += 1) {
  const before = outbox.length;
  await call('POST', '/sign-in', { email: addr('rhea') });
  await pause();
  sent += outbox.length - before;
}
check('F7', 'eight requests in a row for one address send fewer than eight emails', sent < 8, `emails sent: ${sent}`);

results.forEach(({ id, label, pass, detail }) => console.log(`${pass ? 'PASS' : 'FAIL'}  ${id}  ${label}  [${detail}]`));
await new Promise(done => app.close(done));
process.exit(0);
