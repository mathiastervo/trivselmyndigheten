# Trivselmyndigheten logo: instructions for AI assistants

Logo and icons for the **Trivselmyndigheten** top domain. They are **not** for the interval timer in `../apps/interval-timer`, which has its own ring icon. Never copy these icons into `../apps/interval-timer`.

## Final files: do not overwrite
Each has a `-white.svg` (white tree on green) and a `-transparent.svg` (tree cut out of the green).

| File | What it is |
|---|---|
| `oak-heart-hub-red.svg` | **Main logo.** Red heart where the branches meet the trunk. Source of the icons |
| `oak-heart-hub-*` | Same with a white heart; use for single-colour printing |
| `oak-heart-solid-*` | Heart lower down, in the trunk |
| `oak-dots-*` | The original oak without a heart. The other finals are built from it |
| `oak-twisted-*` | Swaying version of the oak |

Everything in `archive/` is a draft, including the scripts in `archive/source/` and a gold-heart version. Save new ideas under **new names**, and ask before deleting anything.

## Design
- Colours: moss green `#4f5e1c`, white `#ffffff`, heart red `#d64545`
- An oak: thick trunk clearly heavier than any branch, gnarled and slightly angular limbs, crown covering about 270 degrees, arches between the roots
- Leaves: filled circles in exactly two sizes, the small one 25% of the large one's **area** (half the diameter). They never overlap each other or the tree
- Heart: two circles and a triangle with straight sides, never tapered. Solid, with a green outline that cuts into the tree and ends in a sharp point
- The tree is centred with equal margins. No text in the logo

## What the owner has said
- Prefers the **square icon with rounded corners** and the full, detailed logo
- Did not like the simplified small favicons (now in `archive/experiments/simplified-favicons/`); do not bring them back
- Rejected: bark lines in the trunk, very dense foliage, heavy smoothing that removes the angular character
- Likes small steps: change one thing, keep the rest identical, and show the result

## Changing things
In `oak-heart-hub-white.svg` and its colour versions the heart is a separate element: change `fill` on `id="heart"`. In the transparent version it is `fill="none"` until given a colour.

Setup, from this folder: `python3 -m venv /tmp/logo && /tmp/logo/bin/pip install -r source/requirements.txt`, then use `/tmp/logo/bin/python` as `python` below. Write to a scratch folder first (`OUT`, which must exist) and compare with the final before replacing it.

```sh
python source/oak_dots.py OUT                                                        # oak-dots
python source/oak_heart.py oak-dots-white.svg OUT/oak-heart-hub 66 4.4 -0.6 -1.6 solid   # width, outline, x, y
python source/oak_heart.py oak-dots-white.svg OUT/oak-heart-solid 66 4.4 -0.6 34 solid
python source/oak_art.py oak-dots-white.svg OUT                                      # art-1-movement.svg is the twisted oak
python source/oak_heart.py OUT/art-1-movement.svg OUT/oak-twisted 0
python source/build_icons.py .                                                       # overwrites icons/; needs Google Chrome on macOS
```

- `y` grows downwards, so a smaller `y` moves the heart up
- The red file is a copy of `oak-heart-hub-white.svg` with another heart `fill`; recreate it if that file changes, then rebuild the icons
- `oak-heart-solid-*` was saved before the heart became a separate element. The command gives the same picture with a separate heart

## Icons (`icons/`)
- `favicon.svg`, `favicon.ico`, `icon-192/512/1024.png`: rounded square, transparent corners
- `apple-touch-icon.png`, `app-icon-square-1024.png`: plain square on purpose, because Apple rounds the corners itself
- `icon-maskable-512.png`: extra margin so Android can crop it
- `icon-round-1024.png`: round version, for example for profile pictures
- `head-snippet.html` holds the HTML for the page head; `site.webmanifest` and the icons go in the site root
- `preview.png` is only for looking at

Always render and look at the result, both large and at 32 px, before calling it done.
