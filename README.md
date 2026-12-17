# Blueback World News

**From Kansas City's Urban Core to the world — local, regional, national.**

Blueback World News is Kansas City's weekly paper — print, web, and on air.
A Howard Rice Media publication, and the first customer of the community
newsroom-in-a-box: build it for this paper, prove it, then sell it to small
community, Black-owned, hyperlocal, and campus papers.

- **Site:** https://bluebackworldnews.com
- **Sections:** Local · Regional · National · Opinion · Community · Sports · Obituaries · Listen / Watch
- **Rhythm:** Mon story meeting · Tue deadline · Wed layout to printer · Thu on the street, web, and radio
- **Print:** free, 12–16 page tabloid, 15–30 pickup spots along Prospect, Troost, and the 3rd District corridors
- **Editorial line:** policies, not personalities · education, not agitation · solutions, not sensationalism

Publisher disclosure: Blueback World News is published by Howard Rice, a City of Kansas City employee. Blueback properties are independent of any political campaign.

## What's in this repo

| File | What it is |
|---|---|
| `index.html` | Web front page wireframe — Issue 0 sample with real curated stories, sources linked |
| `issue-0-print.html` | Full 12-page tabloid layout (11×17), Local / Regional / National spine |
| `issue-0-story-lineup.md` | Issue 0 story picks and why each one made the paper |
| `masthead-sketch.html` | Masthead variants (Variant A classic — locked) |
| `front-page-sketch.html` | First front-page sketch under the locked masthead |
| `printer-quote-sheet.md` | Printer quote specs, landed-cost math, and outreach draft |

Issue 0 is a **sample edition**: stories are curated from published reporting
with sources credited in place. Nothing is reprinted without permission;
syndication slots are marked until Black press agreements are signed.

## Roadmap

- **Late Dec 2026:** foundation, printer quotes, domain (done: bluebackworldnews.com)
- **Early Jan 2027:** template + site skeleton, pickup partners, rate card
- **Late Jan 2027:** Issue 0 sample run, first ads
- **Mid-Feb 2027:** Issue 1
- **Mar–Apr 2027:** steady weekly; then expand pages, distribution, mail subscriptions
- **Spring 2027:** multi-tenant newsroom-in-a-box for pilot papers

## Live links

- Blueback Radio: https://bluebackradio.com
- Developer portfolio: https://therealhowardrice.cricket
- ELI V53 Workstation: https://eliworkstation.com
- AFROLEDGER Nucleus (Base Sepolia rehearsal): https://nucleus.afroledger.org
- KC Fireworks Guide PWA: https://kc-fireworks-guide.pages.dev

## The suite

ELI V53 creates · Blueback Broadcast broadcasts · Blueback World News publishes.
Shared accounts, billing, storage, and backbone under Howard Rice Media.

## Hosting (2026-12-16)
bluebackworldnews.com + www serve from Cloudflare Worker `blueback-world-news-worker` (static assets, worker-level Access bypass). Pages project `blueback-world-news` kept as fallback at blueback-world-news.pages.dev; GitHub pushes auto-deploy Pages only — redeploy Worker with `python3 deploy-worker.py` after content changes.

## Security (2026-12-17)
- The Worker (`deploy-worker.py`) redirects any http:// request to https:// and adds security headers to every response: HSTS, nosniff, SAMEORIGIN framing, referrer policy, permissions policy. `/admin` also gets `noindex` and `no-store`.
- `_headers` applies the same headers to the Pages fallback (blueback-world-news.pages.dev).
- The admin passcode is a convenience gate only. Real protection for `/admin*` is a Cloudflare Access application on that path.
- Cloudflare dashboard → SSL/TLS: Full (strict), Always Use HTTPS, Automatic HTTPS Rewrites, minimum TLS 1.2.
