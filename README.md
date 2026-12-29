# Trivselmyndigheten

A small micro frontend setup: a shell that loads independent apps as web components. No dependencies and no build step. The interface is in Swedish; code and docs are in English.

**AI-driven development**
- **Ideas and direction:** Mathias Tervo
- **Code and apps:** Claude Code
- **AWS and infra:** Kiro

Live at [trivselmyndigheten.se](https://trivselmyndigheten.se).

## How it works
![The browser gets the shell from trivselmyndigheten.se. The shell then loads the timer's manifest and script from intervall-timer.trivselmyndigheten.se and shows the timer inside its own page. Aziz, ljus! is loaded in the same way from aziz.trivselmyndigheten.se.](docs/architecture.svg)

1. The browser gets the shell, and `apps.json` with the list of apps.
2. When you open an app, the shell reads the app's `manifest.json`, which names its script.
3. The shell loads the script and adds the app to the page as a web component.

Each app has its own address and also works there without the shell. It can be deployed without touching the shell or the other apps.

## Run it locally
```sh
npm run dev  # shell on http://localhost:4000, interval timer on http://localhost:4001, Aziz on http://localhost:4002
npm test
```

| Folder | What it is |
|---|---|
| `shell/` | Start page for `trivselmyndigheten.se`. Its README describes how to add an app |
| `apps/interval-timer/` | The timer. Works on its own and inside the shell |
| `apps/aziz/` | "Aziz, ljus!", a tally counter. Works on its own and inside the shell |
| `infra/` | AWS CDK, managed by Kiro. See `infra/AGENTS.md` |
| `branding/` | Logo and icons for the shell |
| `tools/` | Local servers |

## Licence
The code is under the [MIT licence](LICENSE), with these exceptions:

- **Name and logo:** all rights reserved. This covers the name Trivselmyndigheten, everything in `branding/`, and the logo and icons in `shell/public/`.
- **Fonts:** Barlow, Barlow Condensed and Marcellus are under the SIL Open Font License. The licence text is in `fonts-license.txt` next to each `fonts/` folder, and in `branding/archive/source/Marcellus-OFL.txt`.
