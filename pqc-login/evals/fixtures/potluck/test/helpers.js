import { openDb } from '../src/db.js';
import { createApp } from '../src/server.js';

export const address = name => [name, 'potluck.example'].join('@');

export const startApp = async () => {
  const config = { appUrl: 'https://potluck.example', mailFrom: address('hello') };
  const db = openDb(':memory:');
  const outbox = [];
  const mailer = { send: async message => outbox.push(message) };
  const app = createApp({ db, config, mailer });
  await new Promise(resolve => app.listen(0, resolve));
  const url = `http://127.0.0.1:${app.address().port}`;

  const call = async (method, path, body, headers = {}) => {
    const response = await fetch(`${url}${path}`, {
      method,
      redirect: 'manual',
      headers: { 'content-type': 'application/json', ...headers },
      body: body ? JSON.stringify(body) : undefined,
    });
    const text = await response.text();
    const isJson = (response.headers.get('content-type') ?? '').includes('json');
    return {
      status: response.status,
      headers: response.headers,
      body: isJson && text ? JSON.parse(text) : text,
    };
  };

  return { call, config, db, outbox, url, close: () => new Promise(resolve => app.close(resolve)) };
};
