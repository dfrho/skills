import { loadConfig } from './config.js';
import { openDb } from './db.js';
import { createMailer } from './mailer.js';
import { createApp } from './server.js';

const config = loadConfig();
const app = createApp({ db: openDb(config.dbPath), config, mailer: createMailer(config) });

app.listen(config.port, () => console.warn(`tallybook listening on ${config.port}`));
