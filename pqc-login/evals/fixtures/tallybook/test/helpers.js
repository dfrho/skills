import { generateKeyPairSync } from 'node:crypto';
import { openDb } from '../src/db.js';
import { createApp } from '../src/server.js';

const pem = () =>
  generateKeyPairSync('rsa', {
    modulusLength: 2048,
    publicKeyEncoding: { type: 'spki', format: 'pem' },
    privateKeyEncoding: { type: 'pkcs8', format: 'pem' },
  });

export const address = name => [name, 'tallybook.example'].join('@');

export const startApp = async () => {
  const session = pem();
  const vault = pem();
  const config = {
    sessionPrivateKey: session.privateKey,
    sessionPublicKey: session.publicKey,
    vaultPrivateKey: vault.privateKey,
    vaultPublicKey: vault.publicKey,
    mailFrom: address('no-reply'),
    appUrl: 'https://app.tallybook.example',
  };
  const db = openDb(':memory:');
  const outbox = [];
  const mailer = { send: async message => outbox.push(message) };
  const app = createApp({ db, config, mailer });
  await new Promise(resolve => app.listen(0, resolve));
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
    return { status: response.status, body: text ? JSON.parse(text) : null };
  };

  return { call, config, db, outbox, close: () => new Promise(resolve => app.close(resolve)) };
};
