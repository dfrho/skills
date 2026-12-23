import { DatabaseSync } from 'node:sqlite';

// Append only. Each entry runs once, in order, tracked by PRAGMA user_version.
const MIGRATIONS = [
  `CREATE TABLE users (
     id INTEGER PRIMARY KEY,
     email TEXT NOT NULL UNIQUE,
     password_hash TEXT NOT NULL,
     payout_details TEXT,
     created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
   );
   CREATE TABLE password_resets (
     id INTEGER PRIMARY KEY,
     user_id INTEGER NOT NULL REFERENCES users(id),
     token TEXT NOT NULL,
     created_at INTEGER NOT NULL
   );`,
];

export const openDb = path => {
  const db = new DatabaseSync(path);
  const { user_version: current } = db.prepare('PRAGMA user_version').get();
  MIGRATIONS.slice(current).forEach((sql, index) => {
    db.exec(sql);
    db.exec(`PRAGMA user_version = ${current + index + 1}`);
  });
  return db;
};
