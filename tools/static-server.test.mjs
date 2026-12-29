import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';
import { createStaticServer } from './static-server.mjs';

const dir = (path) => fileURLToPath(new URL(`../${path}`, import.meta.url));

const servers = {};
const get = (name, path) => fetch(`http://127.0.0.1:${servers[name].address().port}${path}`);

before(async () => {
  for (const [name, roots] of [
    ['plain', [dir('shell/public')]],
    ['demo', [dir('shell/demo'), dir('shell/public')]],
    ['timer', [dir('apps/interval-timer/public')]],
    ['aziz', [dir('apps/aziz/public')]],
  ]) {
    servers[name] = createStaticServer(...roots);
    await new Promise((done) => servers[name].listen(0, '127.0.0.1', done));
  }
});
after(() => Object.values(servers).forEach((s) => { s.close(); s.closeAllConnections(); }));

test('the shell runs without any apps', async () => {
  assert.match(await (await get('plain', '/')).text(), /Trivselmyndigheten/);
  assert.ok(Array.isArray((await (await get('plain', '/apps.json')).json()).apps));
});
test('deep links get the shell page', async () => {
  const res = await get('plain', '/hello');
  assert.equal(res.status, 200);
  assert.match(res.headers.get('content-type'), /text\/html/);
});
test('missing files are 404, not the shell page', async () => {
  assert.equal((await get('plain', '/missing.js')).status, 404);
});
test('files outside the public folder are not served', async () => {
  assert.equal((await get('plain', '/..%2fpackage.json')).status, 404);
});
test('demo apps are only served in demo mode', async () => {
  assert.equal((await get('demo', '/apps/hello/manifest.json')).status, 200);
  assert.equal((await get('plain', '/apps/hello/manifest.json')).status, 404);
});
for (const name of ['timer', 'aziz']) test(`${name} can be loaded from another origin`, async () => {
  const { script } = await (await get(name, '/manifest.json')).json();
  const res = await get(name, `/${script}`);
  assert.equal(res.status, 200);
  assert.match(res.headers.get('content-type'), /javascript/);
  assert.equal(res.headers.get('access-control-allow-origin'), '*');
});
