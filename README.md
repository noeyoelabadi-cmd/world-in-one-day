# The World in One Day

**One day of world news, one picture.**

Pick a date → get a one-page poster of that day's world news (40 stories, region & source tags on every story, a visible DATE CHECK) → download the PNG or share it to X. A new edition is generated each morning for the UTC day that just ended.

Built for **Merry Shipmas** (NERDCONF), 12–19 Dec 2026.
Status: v1 live 15 Dec 2026 — daily generator shipped its first edition (Monday 14 Dec 2026 UTC, 40 stories, generated + pixel-audited the morning of 15 Dec); the latest edition shows automatically, with a Back issues gallery and mobile layout. Editions live: 14, 5 and 4 Dec 2026 (40 stories each).

Live: https://noeyoelabadi-cmd.github.io/world-in-one-day/

## How it will work

- Static site on GitHub Pages — no login, no database, nothing to install.
- News sources: You.com Web Search (primary), Tavily (backup).
- Posters are generated once per date and cached in `posters/` — cost does not grow per visitor.
- Quality gates before any poster ships: real pixel audit (the poster is read at small size, the way people actually see it) + a mechanical audit (story counts, dates, source tags).

## Layout

- `index.html` — landing page, date picker, poster view, share/download buttons
- `styles.css`, `app.js` — front end
- `posters/` — the poster archive, one PNG per date
- `posters.json` — edition manifest, the pipeline's output index (the page reads it; embedded fallback in `app.js`)
- `tools/check_archive.py` — mechanical archive audit (dates, 38-42 story band, PNG presence/size); run before publishing an edition, alongside a human pixel audit
- `tools/generate_edition.py` — daily edition generator: validated stories JSON → deterministic typographic poster (exact text, DATE CHECK strip); `--publish` writes the poster + manifest entry
- `tools/GENERATOR.md` — daily runbook (gather → curate → validate → pixel audit → publish → deploy)
