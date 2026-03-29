# Scoop Random Explorer

Randomly discover and explore apps from your [Scoop](https://scoop.sh) buckets.

## What it does

1. Picks a random app from your scoop buckets
2. Opens its homepage in your browser
3. You decide: install it or skip it
4. Skipped apps won't appear again

Tracks explored apps so you don't see the same app twice.

## Requirements

- [Scoop](https://scoop.sh) installed
- Python 3.x

## Usage

```bash
python scoop_random.py              # Interactive bucket selection
python scoop_random.py main         # Use specific bucket
python scoop_random.py --all        # Use all buckets
```

## Keys

| Key | Action |
|-----|--------|
| `y`, `i`, Enter | Install the app |
| `n`, `next` | Skip (won't see again) |
| `q` | Quit |

## Example output

```
==================================================
  Scoop Random Explorer
==================================================

[2026-03-29 23:12:30] Buckets: main, extras, versions, java
[2026-03-29 23:12:30] Installed: 34
[2026-03-29 23:12:30] Explored: 1

[2026-03-29 23:12:30] Using: main

  [Avail: 1477 | Installed: 18 | Explored: 1 | Remaining: 1458]

--------------------------------------------------
[2026-03-29 23:12:30] App: srvman (main)
--------------------------------------------------

Install? [y/i] / Skip [n/next] / Quit [q]:
```

## Data

Explored apps are saved to `explored_apps.json` in the script folder (gitignored).

## Why

Scoop has thousands of apps. Instead of searching for something specific, let the apps come to you.
