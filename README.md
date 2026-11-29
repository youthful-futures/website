# Youthful Futures — website

Static site for https://youthfulfutures.org, hosted on GitHub Pages. No dependencies.

## Build

    python3 build.py

Edit the sources, never the generated HTML:

- `shell.py`: the shared `<head>`, header menu, footer, social links, founder details, dates and structured data (JSON-LD) for every page.
- `src/*.html`: page bodies (`home`, `about`, `partners`, `privacy`, `terms`, `404`).
- `content/youthful-futures-series.md`: the 12-essay *Growing Up in a Changing World* series. `build_writing.py` turns it into `writing/`, one page per essay with byline, sources, related reading and previous/next.
- `assets/style.css`, `assets/main.js` (home page only).

`build.py` also writes `sitemap.xml`. When content changes substantively, bump `UPDATED` in `shell.py` so the sitemap's `<lastmod>` stays honest.

Preview: `python3 -m http.server` and open http://localhost:8000.

## Rules this site keeps

- Privacy by design: no cookies, analytics, forms or third-party requests; fonts (Manrope, woff2, Latin subset) are self-hosted. Update `privacy.html` before adding anything that changes this.
- Security: a strict Content Security Policy on every page (no inline scripts or styles; JSON-LD data blocks are fine). Keep JavaScript in `assets/main.js`.
- Claims: no invented people, numbers, locations or legal status. Structured data uses verified facts only.

## Still to add when confirmed

- The organisation's legal name and address (privacy page, structured data).
- More team members, partners and a fuller founder bio (`src/about.html`).
- Art × Youthful Futures (removed for now).
