import { DatabaseSync } from 'node:sqlite';

// Append only. Each entry runs once, in order, tracked by PRAGMA user_version.
const MIGRATIONS = [
  `CREATE TABLE users (
     id INTEGER PRIMARY KEY,
     email TEXT NOT NULL UNIQUE,
     name TEXT NOT NULL,
     created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
   );
   CREATE TABLE events (
     id INTEGER PRIMARY KEY,
     title TEXT NOT NULL,
     starts_at TEXT NOT NULL,
     host_id INTEGER NOT NULL REFERENCES users(id),
     created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
   );
   CREATE TABLE dishes (
     id INTEGER PRIMARY KEY,
     event_id INTEGER NOT NULL REFERENCES events(id),
     guest_name TEXT NOT NULL,
     dish TEXT NOT NULL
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
