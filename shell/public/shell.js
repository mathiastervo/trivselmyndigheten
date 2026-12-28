// The shell: lists the apps in /apps.json, and mounts them as custom elements.
// See README.md for the contract between the shell and an app.

const NAME = 'Trivselmyndigheten';
const view = document.getElementById('view');
let apps = null; // null means that the list could not be loaded
let visit = 0; // increases on every navigation, so a slow app cannot replace a newer page
let shownPath;

const el = (tag, props = {}, ...children) => {
  const e = Object.assign(document.createElement(tag), props);
  e.append(...children);
  return e;
};
const page = (title, ...content) => el('div', { className: 'page' }, el('h1', {}, title), ...content);
const cleanPath = (p) => p.replace(/\/+$/, '') || '/';
const findApp = (path) => apps?.find((a) => a.path && a.path === cleanPath(path));

async function getJson(url) {
  const res = await fetch(url, { cache: 'no-cache', signal: AbortSignal.timeout(10_000) });
  if (!res.ok) throw new Error(`${url} answered ${res.status}`);
  return res.json();
}

// The app's manifest names its current script, so an app can be released without changing the shell.
async function loadApp(app) {
  const manifestUrl = new URL(app.manifest, location.origin);
  const { tag, script } = await getJson(manifestUrl);
  await import(new URL(script, manifestUrl));
  if (!customElements.get(tag)) throw new Error(`${script} did not define <${tag}>`);
  return document.createElement(tag);
}

// The icon comes from the app's own address, so drop it if the app is down
const icon = (src) => el('img', { src, alt: '', width: 72, height: 72, onerror() { this.remove(); } });

function home() {
  if (!apps) return page('Apparna kunde inte laddas', el('p', {}, 'Ladda om sidan för att försöka igen.'));
  if (!apps.length) return page('Inga appar än', el('p', {}, 'De dyker upp här när de är klara.'));
  return page('Appar', el('ul', { className: 'apps' }, ...apps.map((a) =>
    el('li', {},
      ...(a.icon ? [icon(a.icon)] : []),
      el('div', {},
        el('h2', {}, el('a', { href: a.path ?? a.url }, a.title)),
        el('p', {}, a.description ?? ''))))));
}

function show(title, viewName, content) {
  document.title = title ? `${title} | ${NAME}` : NAME;
  document.body.dataset.view = viewName;
  view.replaceChildren(content); // removing the old app runs its disconnectedCallback
}

async function render() {
  const current = ++visit;
  const path = shownPath = cleanPath(location.pathname);
  if (path === '/') return show('', 'home', home());

  const app = findApp(path);
  if (!app) {
    return show('Sidan finns inte', 'app', apps
      ? page('Sidan finns inte', el('p', {}, el('a', { href: '/' }, 'Gå till startsidan')))
      : home());
  }

  show(app.title, 'app', page(app.title, el('p', {}, 'Laddar…')));
  try {
    const element = await loadApp(app);
    if (current === visit) show(app.title, 'app', element);
  } catch (err) {
    console.error(`Could not load "${app.title}"`, err);
    if (current !== visit) return;
    show(app.title, 'app', page(`${app.title} kunde inte laddas`,
      el('p', {}, 'Ladda om sidan för att försöka igen, eller ', el('a', { href: '/' }, 'gå till startsidan'), '.')));
  }
}

function navigate() {
  render();
  scrollTo(0, 0);
  view.focus({ preventScroll: true }); // tells screen readers that the page changed
}

document.addEventListener('click', (e) => {
  const a = e.target.closest?.('a[href]');
  if (!a || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  if (a.target || a.hasAttribute('download') || a.origin !== location.origin || a.hash) return;
  if (cleanPath(a.pathname) !== '/' && !findApp(a.pathname)) return; // not a shell page
  e.preventDefault();
  if (a.href !== location.href) history.pushState(null, '', a.href);
  navigate();
});
addEventListener('popstate', () => {
  // Also fires for #links inside an app, which must not restart it
  if (cleanPath(location.pathname) !== shownPath) navigate();
});

try {
  ({ apps } = await getJson('/apps.json'));
} catch (err) {
  console.error('Could not load /apps.json', err);
}
render();
