# America Life Daily — Stories

This is the **separate source-of-truth repository** for the Stories website
(stories and world-history events). It is a completely separate website from
the America Life Daily newspaper: separate files, data, language module,
sitemap, database and version counting. Changing one site must never affect
the other.

- Public link (unchanged): https://americalifedaily.online/stories/
- Stories sitemap: https://americalifedaily.online/stories/sitemap.xml
- Current live baseline in this repo: **Stories Version 8**

## How the same link works

The public `/stories/` path is served by GitHub Pages from the newspaper
repository (`america-life-daily`, folder `stories/`) because the custom
domain lives there. This repository holds the Stories source of truth; the
newspaper repo only carries a synced publishing copy under `stories/`.

## Update workflow (always in this order)

1. Make the Stories change here first (this repo, root = Stories site files).
2. Sync the exact same files into the newspaper repo under `stories/`
   (only `stories/*` paths there — never edit newspaper files for Stories work).
3. Verify both sides: Stories works at the public link, and the newspaper
   homepage is unchanged.
4. Report the Stories version number (Stories has its own counting).

## Rules

- Language module (`ald-stories-translate.js` / `.css`), the 🌐 button and
  saved language data are **frozen** — change them only when Tanvir
  specifically says "language".
- Story content lives in `data.js`; photos in `images/` (each ≤100 KB,
  credited in `images/CREDITS.md`).
- `build_stories.py` regenerates language pages, per-story pages and the
  separate Stories sitemap after adding a story to `data.js`.
- No passwords or private information in this repo, ever.
