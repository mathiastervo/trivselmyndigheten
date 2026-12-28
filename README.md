# Trivselmyndigheten

A small micro frontend setup: a shell that loads independent apps as web components. No dependencies and no build step. The interface is in Swedish; code and docs are in English.

```sh
npm run dev  # shell on http://localhost:4000, interval timer on http://localhost:4001
npm test
```

| Folder | What it is |
|---|---|
| `shell/` | Start page for `trivselmyndigheten.se`. Its README describes how to add an app |
| `apps/interval-timer/` | The timer. Works on its own and inside the shell |
| `infra/` | AWS CDK, managed by Kiro. See `infra/AGENTS.md` |
| `branding/` | Logo and icons for the shell |
| `tools/` | Local servers |

## Licence
The code is under the [MIT licence](LICENSE), with these exceptions:

- **Name and logo:** all rights reserved. This covers the name Trivselmyndigheten, everything in `branding/`, and the logo and icons in `shell/public/`.
- **Fonts:** Barlow, Barlow Condensed and Marcellus are under the SIL Open Font License. The licence text is in `fonts-license.txt` next to each `fonts/` folder, and in `branding/archive/source/Marcellus-OFL.txt`.
