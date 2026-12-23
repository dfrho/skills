import assert from 'node:assert/strict';
import { after, before, test } from 'node:test';
import { address, startApp } from './helpers.js';

let app;
before(async () => {
  app = await startApp();
});
after(() => app.close());

test('a trader can sign up, log in and read their profile', async () => {
  const signup = await app.call('POST', '/signup', {
    email: address('mina'),
    password: 'seven stalls of fruit',
  });
  assert.equal(signup.status, 201);

  const login = await app.call('POST', '/login', {
    email: address('mina'),
    password: 'seven stalls of fruit',
  });
  assert.equal(login.status, 200);

  const me = await app.call('GET', '/me', null, login.body.token);
  assert.equal(me.status, 200);
  assert.equal(me.body.email, address('mina'));
});

test('a wrong password is refused', async () => {
  const login = await app.call('POST', '/login', {
    email: address('mina'),
    password: 'not the password',
  });
  assert.equal(login.status, 401);
});

test('a made-up token is refused', async () => {
  const me = await app.call('GET', '/me', null, 'aaa.bbb.ccc');
  assert.equal(me.status, 401);
});

test('signing up twice with one email is refused', async () => {
  const again = await app.call('POST', '/signup', {
    email: address('mina'),
    password: 'another password',
  });
  assert.equal(again.status, 409);
});
