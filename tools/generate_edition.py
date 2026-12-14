#!/usr/bin/env python3
"""Daily edition generator v1 (scaffolding, Day 3 — target live 15 Dec).

Pipeline contract:
  stories JSON (gathered + date-checked upstream) -> validate -> render
  1024x1024 poster PNG -> (only with --publish) posters/<date>.png +
  posters.json manifest entry.

The render is deterministic typography (PIL), not an AI image: every
headline on the poster is byte-identical to the validated input, so the
pixel audit checks layout, never invented text. A poster is only
published after BOTH audits: this script's mechanical validation
(38-42 stories, every story dated the edition date, dedupe, region/
source/confidence tags) and a human pixel audit (300px + 2x crops).

Usage:
  generate_edition.py stories.json              # dry run -> /tmp preview
  generate_edition.py stories.json --publish    # write poster + manifest
Stories JSON shape:
  {"date": "2026-12-15", "stories": [
     {"headline": "...", "region": "Europe", "source": "Reuters",
      "confidence": "REPORTED", "date": "2026-12-15"}, ...]}
"""
import argparse
import json
import sys
import textwrap
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIDENCE = {"OFFICIAL", "REPORTED", "CLAIM"}
REGIONS = ["World", "Americas", "Europe", "Asia-Pacific", "Africa",
           "Middle East", "Science", "Culture", "Sport", "Business"]

BG, INK, MUTED, ACCENT, RULE = "#faf7f0", "#1a1a1a", "#555555", "#b3261e", "#e3dccb"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def validate(payload):
    errors = []
    try:
        edition = date.fromisoformat(payload["date"])
    except (KeyError, ValueError):
        return ["payload.date missing or not ISO YYYY-MM-DD"]
    stories = payload.get("stories", [])
    if not (38 <= len(stories) <= 42):
        errors.append(f"{len(stories)} stories outside 38-42 band")
    seen = set()
    for i, s in enumerate(stories, 1):
        head = (s.get("headline") or "").strip()
        if not head:
            errors.append(f"story {i}: empty headline")
        key = head.lower()
        if key in seen:
            errors.append(f"story {i}: duplicate headline {head[:60]!r}")
        seen.add(key)
        if s.get("date") != edition.isoformat():
            errors.append(f"story {i}: date {s.get('date')!r} != edition "
                          f"{edition} (DATE CHECK fail)")
        if s.get("confidence") not in CONFIDENCE:
            errors.append(f"story {i}: confidence {s.get('confidence')!r}")
        if not (s.get("region") or "").strip():
            errors.append(f"story {i}: missing region")
        if not (s.get("source") or "").strip():
            errors.append(f"story {i}: missing source")
    return errors


def render(payload, out_path):
    from PIL import Image, ImageDraw, ImageFont

    edition = date.fromisoformat(payload["date"])
    stories = payload["stories"]
    img = Image.new("RGB", (1024, 1024), BG)
    d = ImageDraw.Draw(img)
    f_title = ImageFont.truetype(SERIF_B, 46)
    f_date = ImageFont.truetype(SERIF, 21)
    f_strip = ImageFont.truetype(SANS_B, 15)
    f_head = ImageFont.truetype(SERIF_B, 13)
    f_meta = ImageFont.truetype(SANS, 10)
    f_foot = ImageFont.truetype(SANS, 12)

    d.text((512, 28), "The World in One Day", font=f_title, fill=INK, anchor="ma")
    label = edition.strftime("%A %-d %B %Y (UTC)")
    d.text((512, 88), label, font=f_date, fill=MUTED, anchor="ma")
    d.line([(48, 126), (976, 126)], fill=INK, width=3)
    d.line([(48, 132), (976, 132)], fill=INK, width=1)
    # DATE CHECK strip — the product's signature, always visible.
    d.rectangle([(48, 144), (976, 176)], fill=ACCENT)
    d.text((512, 151),
           f"DATE CHECK — all {len(stories)} stories dated {edition.isoformat()}",
           font=f_strip, fill="#ffffff", anchor="ma")

    # Three columns, stories in input order (upstream groups by region).
    # Pixel-wrapped headlines, max 2 lines: upstream shortens, we never clip.
    col_x = [48, 365, 682]
    col_w = 294
    per = (len(stories) + 2) // 3
    columns = [stories[i * per:(i + 1) * per] for i in range(3)]
    top, bottom = 192, 952

    def wrap_px(text, font, width):
        lines, cur = [], ""
        for word in text.split():
            trial = (cur + " " + word).strip()
            if d.textlength(trial, font=font) <= width or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    for ci, col in enumerate(columns):
        y = top
        for s in col:
            lines = wrap_px(s["headline"].strip(), f_head, col_w)
            if len(lines) > 2:
                raise SystemExit(f"headline over 2 lines, shorten upstream: "
                                 f"{s['headline'][:70]!r}")
            for ln in lines:
                d.text((col_x[ci], y), ln, font=f_head, fill=INK)
                y += 16
            meta = f"{s['region']} \u00b7 {s['source']} \u00b7 {s['confidence']}"
            if d.textlength(meta, font=f_meta) > col_w:
                raise SystemExit(f"meta line too wide: {meta!r}")
            d.text((col_x[ci], y), meta, font=f_meta, fill=MUTED)
            y += 14
            d.line([(col_x[ci], y), (col_x[ci] + col_w, y)], fill=RULE, width=1)
            y += 6
        if y > bottom:
            raise SystemExit(f"render overflow: column {ci} ends at {y} > {bottom}")
    d.line([(48, 962), (976, 962)], fill=INK, width=2)
    d.text((512, 972), "One day of world news, one picture · "
           "noeyoelabadi-cmd.github.io/world-in-one-day",
           font=f_foot, fill=MUTED, anchor="ma")
    img.save(out_path)
    return label


def publish(payload, label):
    edition = payload["date"]
    poster = ROOT / "posters" / f"{edition}.png"
    render(payload, poster)
    manifest_path = ROOT / "posters.json"
    manifest = json.loads(manifest_path.read_text())
    manifest["editions"] = [e for e in manifest["editions"]
                            if e["date"] != edition]
    manifest["editions"].append({
        "date": edition, "file": f"posters/{edition}.png",
        "label": label, "status": "available",
        "stories": len(payload["stories"])})
    manifest["editions"].sort(key=lambda e: e["date"], reverse=True)
    manifest_path.write_text(json.dumps(manifest, indent=4) + "\n")
    return poster


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stories_json")
    ap.add_argument("--publish", action="store_true",
                    help="write posters/<date>.png + manifest (default: dry run)")
    ap.add_argument("--out", default=None, help="dry-run preview path")
    args = ap.parse_args()
    payload = json.loads(Path(args.stories_json).read_text())
    errors = validate(payload)
    if errors:
        print("VALIDATION FAILED — poster not generated")
        for e in errors:
            print(" -", e)
        return 1
    if args.publish:
        label = date.fromisoformat(payload["date"]).strftime("%A %-d %B %Y (UTC)")
        poster = publish(payload, label)
        print(f"PUBLISHED {poster} ({len(payload['stories'])} stories). "
              "Now run tools/check_archive.py + pixel audit before deploy.")
    else:
        out = Path(args.out or f"/tmp/world-in-one-day-{payload['date']}-preview.png")
        render(payload, out)
        print(f"DRY RUN OK: {len(payload['stories'])} stories validated, "
              f"preview at {out} (nothing published)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
