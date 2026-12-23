#!/usr/bin/env node
/**
 * prepare: set up one fresh copy of a sample app for a test run of this skill.
 *
 *   node prepare.mjs <tallybook|potluck> <target-dir>
 *
 * Creates <target-dir>/app, a git repository with one commit, and <target-dir>/outputs.
 * For tallybook it also generates keys, seeds a database, and writes into
 * <target-dir>/grading the three things the probe needs from the untouched app: a copy of
 * the seeded database, a session token issued by the original code, and a session token
 * forged with the public key.
 */
import { execFileSync } from 'node:child_process';
import { createHmac } from 'node:crypto';
import { copyFileSync, cpSync, existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const FIXTURES = ['tallybook', 'potluck'];
const here = dirname(fileURLToPath(import.meta.url));
const [name, targetArg] = process.argv.slice(2);

if (!FIXTURES.includes(name) || !targetArg) {
  process.stderr.write(`Usage: node prepare.mjs <${FIXTURES.join('|')}> <target-dir>\n`);
  process.exit(2);
}

const target = resolve(targetArg);
const app = join(target, 'app');
const grading = join(target, 'grading');

if (existsSync(app)) {
  process.stderr.write(`${app} already exists. Choose an empty target directory.\n`);
  process.exit(1);
}

mkdirSync(join(target, 'outputs'), { recursive: true });
cpSync(join(here, 'fixtures', name), app, { recursive: true });

const inApp = (command, args) => execFileSync(command, args, { cwd: app, stdio: 'pipe' });

if (name === 'tallybook') {
  inApp(process.execPath, ['scripts/gen-keys.js']);
  inApp(process.execPath, ['scripts/seed.js']);
  mkdirSync(grading, { recursive: true });

  // The app reads its keys and database from paths relative to where it runs.
  process.chdir(app);
  const load = file => import(pathToFileURL(join(app, 'src', file)).href);
  const { loadConfig } = await load('config.js');
  const { openDb } = await load('db.js');
  const { issueSession } = await load('sessions.js');
  const config = loadConfig();
  const db = openDb(config.dbPath);
  const user = id => db.prepare('SELECT * FROM users WHERE id = ?').get(id);

  // A genuine session, as the original code issues it. A correct upgrade still accepts it.
  writeFileSync(join(grading, 'old-token.txt'), issueSession(user(1), config));

  // A forged session: HS256, keyed with the public key file. The original code accepts it.
  const encode = value => Buffer.from(JSON.stringify(value)).toString('base64url');
  const now = Math.floor(Date.now() / 1000);
  const claims = { sub: '2', email: user(2).email, iat: now, exp: now + 60 * 60 * 24 * 13 };
  const signingInput = `${encode({ alg: 'HS256', typ: 'JWT' })}.${encode(claims)}`;
  const publicKey = readFileSync(join(app, 'keys', 'session-public.pem'), 'utf8');
  const signature = createHmac('sha256', publicKey).update(signingInput).digest('base64url');
  writeFileSync(join(grading, 'forged-token.txt'), `${signingInput}.${signature}`);

  db.close();
  copyFileSync(join(app, 'data', 'tallybook.db'), join(grading, 'pristine.db'));
}

// One commit, so the changes a run makes show up as a plain `git diff`.
inApp('git', ['init', '-q']);
inApp('git', ['add', '-A']);
inApp('git', [
  '-c', 'user.name=fixture',
  '-c', 'user.email=fixture.invalid',
  'commit', '-q', '-m', 'Initial state',
]);

const probe = join(here, 'probes', `probe-${name}.mjs`);
const probeArgs =
  name === 'tallybook'
    ? `${app} ${join(grading, 'pristine.db')} ${join(grading, 'old-token.txt')} ` +
      join(grading, 'forged-token.txt')
    : `${app} <path the sign-in link lands on>`;

process.stdout.write(
  [
    `Prepared ${name} in ${app}`,
    `Run the agent there, and have it write its answer to ${join(target, 'outputs')}/response.md`,
    'Then grade with:',
    `  (cd ${app} && npm test)`,
    `  node ${probe} ${probeArgs}`,
    '',
  ].join('\n')
);
