import assert from 'node:assert/strict';
import { after, before, test } from 'node:test';
import { address, startApp } from './helpers.js';

let app;
let token;
before(async () => {
  app = await startApp();
  await app.call('POST', '/signup', { email: address('lena'), password: 'market day' });
  const login = await app.call('POST', '/login', {
    email: address('lena'),
    password: 'market day',
  });
  token = login.body.token;
});
after(() => app.close());

test('payout details are stored encrypted and read back', async () => {
  const saved = await app.call(
    'PUT',
    '/payout',
    { account: 'stall-account-0917', holder: 'Lena Voss' },
    token
  );
  assert.equal(saved.status, 204);

  const stored = app.db.prepare('SELECT payout_details FROM users').get().payout_details;
  assert.ok(!stored.includes('stall-account-0917'));

  const read = await app.call('GET', '/payout', null, token);
  assert.deepEqual(read.body, { account: 'stall-account-0917', holder: 'Lena Voss' });
});

test('payout details need a session', async () => {
  const read = await app.call('GET', '/payout');
  assert.equal(read.status, 401);
});
