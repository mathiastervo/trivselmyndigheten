# Trivselmyndigheten shell

The start page for `trivselmyndigheten.se`. It lists apps and can load them into its own page.
It has no dependencies and no build step, and works with zero apps. Needs Node.js for local use.

```sh
npm start    # the real shell, http://localhost:4000
npm run demo # the same shell with demo apps
```

Only `public/` is meant to be deployed. `demo/` and `local/` are for local use: `local/apps.json` is the app list used by `npm run dev` in the project root.

## Adding an app
Add it to `public/apps.json`, as either:

```json
{ "title": "Timer", "description": "Opens its own site", "url": "https://timer.example.com/" }
{ "title": "Timer", "description": "Runs inside the shell", "path": "/timer", "manifest": "https://timer.example.com/manifest.json" }
```

`icon` is optional: the address of a square image shown on the app's card.

## What an app must provide to run inside the shell
- A `manifest.json`: `{ "tag": "interval-timer", "script": "interval-timer.js" }`. `script` is relative to the manifest.
- A script (ES module) that defines that custom element.
- `connectedCallback` starts the app, and `disconnectedCallback` stops timers, listeners and sound.
- Styles in Shadow DOM, so they do not leak. `@font-face` rules must be in the page itself; the shell provides Barlow and Barlow Condensed.
- CORS headers on the manifest and script, if they are on another domain.

`demo/apps/hello` is a minimal example, and `../apps/interval-timer` is a real one. An app's script has full access to the page, so only list apps you trust.

## Hosting
Paths without a file extension must return `index.html`. Missing files must return an error (403 or 404), never `index.html`. `../tools/static-server.mjs` does the same locally.
