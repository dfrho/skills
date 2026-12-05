import assert from 'node:assert/strict';
import { after, before, test } from 'node:test';
import { address, startApp } from './helpers.js';

let app;
before(async () => {
  app = await startApp();
});
after(() => app.close());

test('an account can be created and gets a welcome email', async () => {
  const created = await app.call('POST', '/users', { email: address('ines'), name: 'Ines' });
  assert.equal(created.status, 201);
  assert.equal(app.outbox.length, 1);
  assert.equal(app.outbox[0].to, address('ines'));
});

test('the same email cannot be used twice', async () => {
  const again = await app.call('POST', '/users', { email: address('ines'), name: 'Ines' });
  assert.equal(again.status, 409);
});

test('health check answers', async () => {
  const health = await app.call('GET', '/health');
  assert.deepEqual(health.body, { ok: true });
});
