# Word Alive Bible app

Word Alive Bible Version (WABV): a 66-book Bible reading app with search, bookmarks, highlights, daylight/sepia/night themes and cross references. *Faithful to the Word. Alive in English.*

Single-file web app (vanilla JS, no framework), installable as a PWA. Draft text, under review.

## Layout
- `src/app.html`: app template (placeholders `/*DATA*/`, `/*REFS*/`, `/*HERO*/`, `/*MARK*/`, `/*FAV*/`, `/*ICON*/`)
- `data/bible.json`: WABV text, 66 books
- `data/refs.json`: cross references parsed from each book's Appendix B (authored references only)
- `appendix-b/`: source Appendix B exports per book
- `img/`: hero, mark and icons
- `deploy/`: manifest, service worker, icons for eobibles.com
- `tools/`: `parse_refs.py`, `flatten_refs.py`, `build.py`, `make_deploy.py`

## Build
```
python3 tools/parse_refs.py && python3 tools/flatten_refs.py
mkdir -p dist && python3 tools/build.py      # dist/WordAliveBible.html
python3 tools/make_deploy.py                 # dist/WordAliveBible-deploy.zip
```
Bump the cache name in `deploy/sw.js` on each release.

## Status
- Cross references cover all 66 books (from the Appendix B tables).
- Planned: footnotes, BCLS word studies, reading plans, Play Store and App Store wrappers.

## Hosting on Cloudflare (wabv.eobibles.com)
The `site/` folder is the finished deploy package, served by Cloudflare Workers static assets (`wrangler.jsonc`).
- Build command: leave empty. Deploy command: `npx wrangler deploy`.
- Custom domain: Worker > Settings > Domains & Routes > Add > Custom domain > `wabv.eobibles.com`.
- After changing `src/app.html`, run `python3 tools/build.py && python3 tools/make_deploy.py`, commit `site/` and push.

## Risten Premium Interface and The Living Word Daily Affirmations (branch `premium-interface-and-affirmations`)

- `src/app.html` is now the Risten Premium Interface (navy / gold / ivory, Day-Sepia-Night themes, five-tab bar, left rail on desktop, self-hosted fonts in `deploy/fonts`, read-aloud player, share-as-image, Study hub, Plans).
- `content/affirmations/` holds the independent affirmation collection: `batches/` (source), `master.json`, `schedule.json`, `app.json` (embedded in the app), `verification-report.json` and the Markdown manuscript. One affirmation per local calendar day, 29 Dec 2026 to 31 Dec 2027 (368). Days 1-7 are owner-supplied and await owner confirmation.
- Rebuild and verify: `python3 tools/build_affirmations.py -v [--eo PATH_TO_EO_TEXT]`, then `python3 tools/build.py && python3 tools/make_deploy.py`.
- Nothing on this branch is live. Production (`main`, wabv.eobibles.com) changes only on the owner's explicit "Deploy".

## WABV plum identity (branch `wabv-plum-identity`, preview only)
A distinct WABV look, separate from EO Bibles: royal plum, warm ivory, champagne gold, soft charcoal. Cormorant (display italics), Newsreader (reading), Hanken Grotesk (interface), all self-hosted in `deploy/fonts`. Home is a plum dawn masthead; the affirmation page is an immersive reading page with a botanical header, drop cap, scriptural foundation and Listen/Copy/Share/Favourite/Focus. Artwork is drawn in code; set the `IMGS` entries in `src/app.html` to a URL to swap in a licensed or own photograph. Service worker cache is `wab-v10`.
