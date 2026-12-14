# The World in One Day

**One day of world news, one picture.**

Pick a date → get a one-page poster of that day's world news (40 stories, a map, region & source tags, a visible DATE CHECK) → download the PNG or share it to X.

Built for **Merry Shipmas** (NERDCONF), 12–19 Dec 2026.
Status: Day 3 (14 Dec 2026) — date → poster service live over the archive with a Back issues gallery (thumbnail per edition, synced with the date chips) and a mobile-polished layout: pick a date (or open `?date=YYYY-MM-DD`), the edition opens instantly with download/share/copy-link for that date; a date with no edition says so honestly instead of inventing a poster. Editions live: 4 + 5 Dec 2026 (40 stories each). Daily generator v1 is scaffolded (`tools/generate_edition.py` + `tools/GENERATOR.md`, dry-run verified); first generated edition targets 15 Dec.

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
