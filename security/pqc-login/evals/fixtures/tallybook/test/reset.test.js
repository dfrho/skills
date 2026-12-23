import assert from 'node:assert/strict';
import { after, before, test } from 'node:test';
import { address, startApp } from './helpers.js';

let app;
before(async () => {
  app = await startApp();
  await app.call('POST', '/signup', { email: address('omar'), password: 'first password' });
});
after(() => app.close());

test('a trader can reset a forgotten password from the emailed link', async () => {
  const request = await app.call('POST', '/password-reset/request', {
    email: address('omar'),
  });
  assert.equal(request.status, 202);
  assert.equal(app.outbox.length, 1);

  const token = new URL(app.outbox[0].text.split(' ').pop()).searchParams.get('token');
  const confirm = await app.call('POST', '/password-reset/confirm', {
    token,
    password: 'second password',
  });
  assert.equal(confirm.status, 204);

  const login = await app.call('POST', '/login', {
    email: address('omar'),
    password: 'second password',
  });
  assert.equal(login.status, 200);
});

test('an unknown reset token is refused', async () => {
  const confirm = await app.call('POST', '/password-reset/confirm', {
    token: 'nope',
    password: 'third password',
  });
  assert.equal(confirm.status, 400);
});

test('asking for a reset for an unknown address looks the same', async () => {
  const request = await app.call('POST', '/password-reset/request', {
    email: address('nobody'),
  });
  assert.equal(request.status, 202);
});
