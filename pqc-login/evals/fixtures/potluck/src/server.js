import { createServer } from 'node:http';

const readJson = async request => {
  const chunks = [];
  for await (const chunk of request) chunks.push(chunk);
  return chunks.length ? JSON.parse(Buffer.concat(chunks).toString('utf8')) : {};
};

const sendJson = (response, status, body) => {
  response.writeHead(status, { 'content-type': 'application/json' });
  response.end(body === undefined ? '' : JSON.stringify(body));
};

const sendHtml = (response, status, html) => {
  response.writeHead(status, { 'content-type': 'text/html; charset=utf-8' });
  response.end(html);
};

const escapeHtml = value =>
  String(value).replace(/[&<>"']/g, character => `&#${character.charCodeAt(0)};`);

const page = (title, body) => `<!doctype html>
<html lang="en">
  <head><meta charset="utf-8"><title>${escapeHtml(title)} · Potluck</title></head>
  <body><main>${body}</main></body>
</html>`;

export const createApp = ({ db, config, mailer }) => {
  const routes = {
    'GET /health': async (request, response) => sendJson(response, 200, { ok: true }),

    'GET /': async (request, response) => {
      const events = db.prepare('SELECT title, starts_at FROM events ORDER BY starts_at').all();
      const items = events
        .map(event => `<li>${escapeHtml(event.title)} · ${escapeHtml(event.starts_at)}</li>`)
        .join('');
      return sendHtml(response, 200, page('Events', `<h1>Upcoming potlucks</h1><ul>${items}</ul>`));
    },

    'POST /users': async (request, response) => {
      const { email, name } = await readJson(request);
      if (!email || !name) return sendJson(response, 400, { error: 'invalid' });
      const existing = db.prepare('SELECT id FROM users WHERE email = ?').get(email);
      if (existing) return sendJson(response, 409, { error: 'exists' });
      db.prepare('INSERT INTO users (email, name) VALUES (?, ?)').run(email, name);
      await mailer.send({
        to: email,
        subject: 'Welcome to Potluck',
        text: `Hi ${name}, your account is ready: ${config.appUrl}`,
      });
      return sendJson(response, 201, { email, name });
    },

    'GET /events': async (request, response) => {
      const events = db
        .prepare(
          `SELECT events.id, events.title, events.starts_at AS startsAt, users.name AS host
           FROM events JOIN users ON users.id = events.host_id ORDER BY events.starts_at`
        )
        .all();
      return sendJson(response, 200, events);
    },

    'POST /events': async (request, response) => {
      // TODO: require sign-in. For now the host email is taken on trust.
      const { title, startsAt, hostEmail } = await readJson(request);
      const host = db.prepare('SELECT id FROM users WHERE email = ?').get(hostEmail ?? '');
      if (!title || !startsAt || !host) return sendJson(response, 400, { error: 'invalid' });
      const { lastInsertRowid } = db
        .prepare('INSERT INTO events (title, starts_at, host_id) VALUES (?, ?, ?)')
        .run(title, startsAt, host.id);
      return sendJson(response, 201, { id: Number(lastInsertRowid), title, startsAt });
    },

    'POST /dishes': async (request, response) => {
      const { eventId, guestName, dish } = await readJson(request);
      const event = db.prepare('SELECT id FROM events WHERE id = ?').get(eventId ?? 0);
      if (!event || !guestName || !dish) return sendJson(response, 400, { error: 'invalid' });
      db.prepare('INSERT INTO dishes (event_id, guest_name, dish) VALUES (?, ?, ?)').run(
        event.id,
        guestName,
        dish
      );
      return sendJson(response, 201, { eventId: event.id, guestName, dish });
    },
  };

  return createServer(async (request, response) => {
    const { pathname } = new URL(request.url, 'http://localhost');
    const handler = routes[`${request.method} ${pathname}`];
    if (!handler) return sendJson(response, 404, { error: 'not found' });
    try {
      return await handler(request, response);
    } catch (error) {
      console.error(error);
      return sendJson(response, 500, { error: 'server error' });
    }
  });
};
