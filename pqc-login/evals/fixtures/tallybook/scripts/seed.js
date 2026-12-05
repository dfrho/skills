import { loadConfig } from '../src/config.js';
import { openDb } from '../src/db.js';
import { hashPassword } from '../src/passwords.js';
import { sealPayout } from '../src/vault.js';

const config = loadConfig();
const db = openDb(config.dbPath);

const address = name => [name, 'tallybook.example'].join('@');

const traders = [
  { name: 'ada', password: 'correct horse battery', account: 'stall-account-0042' },
  { name: 'grace', password: 'tr0ub4dor&3 stall', account: null },
  { name: 'dormant', password: 'not logged in since 2022', account: null },
];

traders.forEach(({ name, password, account }) => {
  const payout = account ? sealPayout({ account, holder: name }, config) : null;
  db.prepare(
    'INSERT OR IGNORE INTO users (email, password_hash, payout_details) VALUES (?, ?, ?)'
  ).run(address(name), hashPassword(password), payout);
});

console.warn(`seeded ${traders.length} traders into ${config.dbPath}`);
