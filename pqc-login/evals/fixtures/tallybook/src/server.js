import { createServer } from 'node:http';
import { hashPassword, verifyPassword } from './passwords.js';
import { createReset, redeemReset } from './reset.js';
import { issueSession, readSession } from './sessions.js';
import { openPayout, sealPayout } from './vault.js';

const readJson = async request => {
  const chunks = [];
  for await (const chunk of request) chunks.push(chunk);
  return chunks.length ? JSON.parse(Buffer.concat(chunks).toString('utf8')) : {};
};

const send = (response, status, body) => {
  response.writeHead(status, { 'content-type': 'application/json' });
  response.end(body === undefined ? '' : JSON.stringify(body));
};

export const createApp = ({ db, config, mailer }) => {
  const currentUser = request => {
    const token = (request.headers.authorization ?? '').replace(/^Bearer /, '');
    const claims = readSession(token, config);
    if (!claims) return null;
    return db.prepare('SELECT * FROM users WHERE id = ?').get(Number(claims.sub)) ?? null;
  };

  const routes = {
    'POST /signup': async (request, response) => {
      const { email, password } = await readJson(request);
      if (!email || !password || password.length < 8) {
        return send(response, 400, { error: 'invalid' });
      }
      const existing = db.prepare('SELECT id FROM users WHERE email = ?').get(email);
      if (existing) return send(response, 409, { error: 'exists' });
      db.prepare('INSERT INTO users (email, password_hash) VALUES (?, ?)').run(
        email,
        hashPassword(password)
      );
      return send(response, 201, { email });
    },

    'POST /login': async (request, response) => {
      const { email, password } = await readJson(request);
      const user = db.prepare('SELECT * FROM users WHERE email = ?').get(email ?? '');
      if (!user || !verifyPassword(password ?? '', user.password_hash)) {
        return send(response, 401, { error: 'invalid credentials' });
      }
      return send(response, 200, { token: issueSession(user, config) });
    },

    'GET /me': async (request, response) => {
      const user = currentUser(request);
      if (!user) return send(response, 401, { error: 'unauthorized' });
      return send(response, 200, { email: user.email });
    },

    'POST /password-reset/request': async (request, response) => {
      const { email } = await readJson(request);
      const user = db.prepare('SELECT * FROM users WHERE email = ?').get(email ?? '');
      if (user) {
        const token = createReset(db, user);
        await mailer.send({
          to: user.email,
          subject: 'Reset your Tallybook password',
          text: `Choose a new password: ${config.appUrl}/reset?token=${token}`,
        });
      }
      return send(response, 202);
    },

    'POST /password-reset/confirm': async (request, response) => {
      const { token, password } = await readJson(request);
      if (!password || password.length < 8) return send(response, 400, { error: 'invalid' });
      const userId = redeemReset(db, token);
      if (!userId) return send(response, 400, { error: 'invalid' });
      db.prepare('UPDATE users SET password_hash = ? WHERE id = ?').run(
        hashPassword(password),
        userId
      );
      return send(response, 204);
    },

    'PUT /payout': async (request, response) => {
      const user = currentUser(request);
      if (!user) return send(response, 401, { error: 'unauthorized' });
      const { account, holder } = await readJson(request);
      if (!account || !holder) return send(response, 400, { error: 'invalid' });
      db.prepare('UPDATE users SET payout_details = ? WHERE id = ?').run(
        sealPayout({ account, holder }, config),
        user.id
      );
      return send(response, 204);
    },

    'GET /payout': async (request, response) => {
      const user = currentUser(request);
      if (!user) return send(response, 401, { error: 'unauthorized' });
      if (!user.payout_details) return send(response, 404, { error: 'none' });
      return send(response, 200, openPayout(user.payout_details, config));
    },
  };

  return createServer(async (request, response) => {
    const { pathname } = new URL(request.url, 'http://localhost');
    const handler = routes[`${request.method} ${pathname}`];
    if (!handler) return send(response, 404, { error: 'not found' });
    try {
      return await handler(request, response);
    } catch (error) {
      console.error(error);
      return send(response, 500, { error: 'server error' });
    }
  });
};
