# Generator v1 runbook (target live: Tue 15 Dec 2026)

Scaffolded Day 3 (14 Dec). The deterministic half is code; the judgement
half (gather + curate) is an agent step each morning. Nothing publishes
without both audits.

## Daily flow
1. **Gather** the edition date's news (UTC day just ended): You.com Web
   Search primary, Tavily backup; per-region queries (Europe, Asia-Pacific,
   Americas, Africa, Middle East, Science, Culture, Sport, Business).
   Keep only stories whose source date IS the edition date.
2. **Curate** 38-42 stories into `stories-YYYY-MM-DD.json`:
   `{"date": "...", "stories": [{"headline", "region", "source",
   "confidence": OFFICIAL|REPORTED|CLAIM, "date"}]}`.
   Headlines must fit 2 lines at 13px in a 294px column (~80 chars);
   shorten upstream, the renderer refuses to clip. Group by region.
3. **Validate + preview**: `python3 tools/generate_edition.py stories-*.json`
   (mechanical DATE CHECK: every story date == edition date, dedupe,
   tags, 38-42 band). Dry run writes a /tmp preview only.
4. **Pixel audit** the preview: full view + 300px render + 2x crops of
   top/middle/bottom. Check masthead date, DATE CHECK strip, no overlap,
   meta lines legible. Fix and re-render until clean.
5. **Publish**: `python3 tools/generate_edition.py stories-*.json --publish`
   then `python3 tools/check_archive.py`, deploy to GitHub Pages, verify
   the live `?date=` URL renders the new edition.
6. **Only after live**: X post from @bean_wijaya with the poster.

## Honest boundaries (Day 3 state)
- Gather/curate is NOT automated yet — no cron, no auto-posting. v1 =
  a human/agent-run morning edition using this pipeline, same day.
- Render is typographic (exact text, zero invented detail) — it does not
  yet draw the world map the archive posters have. Map is a later polish,
  not a v1 blocker; do not claim it on the page until it exists.
- The page copy must match reality: "live generation" wording only goes
  live when step 1-5 has actually produced a same-day edition.
