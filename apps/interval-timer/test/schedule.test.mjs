import { test } from 'node:test';
import assert from 'node:assert/strict';
import { times, due, upcoming } from '../public/schedule.js';

test('spreads the times evenly, rounded to 5 minutes', () => {
  assert.deepEqual(times({ n: 6, from: '08:00', to: '20:00' }), ['08:00', '10:25', '12:50', '15:10', '17:35', '20:00']);
  assert.deepEqual(times({ n: 2, from: '07:03', to: '21:58' }), ['07:03', '21:58']);
  assert.deepEqual(times({ n: 1, from: '08:00', to: '07:00' }), ['08:00']);
});
test('refuses times that do not fit', () => {
  assert.equal(times({ n: 2, from: '20:00', to: '08:00' }), null);
  assert.equal(times({ n: 24, from: '08:00', to: '09:00' }), null);
});
test('never gives the same time twice', () => {
  for (let n = 2; n <= 24; n++) for (let span = 5 * (n - 1); span < 5 * (n - 1) + 12; span++) {
    const end = 8 * 60 + 3 + span;
    const to = `${String(Math.floor(end / 60)).padStart(2, '0')}:${String(end % 60).padStart(2, '0')}`;
    const list = times({ n, from: '08:03', to });
    assert.equal(new Set(list).size, n, `${n} until ${to}: ${list}`);
    assert.deepEqual(list, [...list].sort());
  }
});
test('reminds once for each time, and skips old ones', () => {
  const at = (h, m, day = 28) => new Date(2026, 11, day, h, m).getTime();
  const list = ['08:00', '10:25', '10:35'];
  assert.equal(due(list, at(7, 59), at(8, 0)), '08:00');
  assert.equal(due(list, at(8, 0), at(8, 1)), undefined);
  assert.equal(due(list, at(8, 1), at(10, 40)), '10:35');
  assert.equal(due(list, at(8, 1), at(11, 30)), undefined);
  assert.equal(due(list, at(22, 0, 27), at(8, 5)), '08:00');
});
test('tells which time is next', () => {
  const at = (h, m) => new Date(2026, 11, 28, h, m).getTime();
  assert.equal(upcoming(['08:00', '20:00'], at(8, 0)), 'kl. 20:00');
  assert.equal(upcoming(['08:00', '20:00'], at(20, 0)), 'i morgon kl. 08:00');
});
