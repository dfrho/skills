import assert from 'node:assert/strict';
import { after, before, test } from 'node:test';
import { address, startApp } from './helpers.js';

let app;
before(async () => {
  app = await startApp();
  await app.call('POST', '/users', { email: address('tomas'), name: 'Tomas' });
});
after(() => app.close());

test('events are listed with their host', async () => {
  app.db
    .prepare('INSERT INTO events (title, starts_at, host_id) VALUES (?, ?, ?)')
    .run('Harvest supper', '2027-01-09T18:00', 1);

  const listed = await app.call('GET', '/events');
  assert.equal(listed.status, 200);
  assert.deepEqual(listed.body, [
    { id: 1, title: 'Harvest supper', startsAt: '2027-01-09T18:00', host: 'Tomas' },
  ]);
});

test('a guest can say what they will bring', async () => {
  const dish = await app.call('POST', '/dishes', {
    eventId: 1,
    guestName: 'Wren',
    dish: 'Lemon tart',
  });
  assert.equal(dish.status, 201);
});

test('an event needs a title and a start time', async () => {
  const created = await app.call('POST', '/events', { hostEmail: address('tomas') });
  assert.equal(created.status, 400);
});

test('the home page lists events', async () => {
  const home = await app.call('GET', '/');
  assert.equal(home.status, 200);
  assert.ok(home.body.includes('Harvest supper'));
});
