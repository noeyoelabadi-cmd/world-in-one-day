# The World in One Day

**One day of world news, one picture.**

Pick a date → get a one-page poster of that day's world news (40 stories, a map, region & source tags, a visible DATE CHECK) → download the PNG or share it to X.

Built for **Merry Shipmas** (NERDCONF), 12–19 Dec 2026.
Status: Day 1 (12 Dec 2026) — landing page live with the 5 Dec 2026 archive poster, download/share, and an archive date picker. Live generation is the Day-2 pipeline; v1 target 15 Dec.

Live: https://zaenulhusen8-bit.github.io/world-in-one-day/

## How it will work

- Static site on GitHub Pages — no login, no database, nothing to install.
- News sources: You.com Web Search (primary), Tavily (backup).
- Posters are generated once per date and cached in `posters/` — cost does not grow per visitor.
- Quality gates before any poster ships: real pixel audit (the poster is read at small size, the way people actually see it) + a mechanical audit (story counts, dates, source tags).

## Layout

- `index.html` — landing page, date picker, poster view, share/download buttons
- `styles.css`, `app.js` — front end
- `posters/` — the poster archive, one PNG per date
