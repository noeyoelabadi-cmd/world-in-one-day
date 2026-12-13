#!/usr/bin/env python3
"""Mechanical audit for The World in One Day archive.

Checks posters.json against the files on disk: valid unique dates, story
count inside the 38-42 band, file present, real PNG, square 1024x1024.
Run before publishing a new edition; a poster also needs a human pixel
audit (300px render + 2x section crops) before it is listed here.
"""
import json
import struct
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def png_size(path):
    data = path.read_bytes()[:24]
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", data[16:24])


def main():
    manifest = json.loads((ROOT / "posters.json").read_text())
    editions = manifest.get("editions", [])
    errors = []
    seen = set()
    for e in editions:
        d = e.get("date", "")
        try:
            date.fromisoformat(d)
        except ValueError:
            errors.append(f"{d!r}: not an ISO date")
            continue
        if d in seen:
            errors.append(f"{d}: duplicate edition")
        seen.add(d)
        if not (38 <= int(e.get("stories", 0)) <= 42):
            errors.append(f"{d}: stories {e.get('stories')} outside 38-42 band")
        if e.get("status") != "available":
            errors.append(f"{d}: status {e.get('status')!r} is not 'available'")
        f = ROOT / e.get("file", "")
        if not f.is_file():
            errors.append(f"{d}: missing file {e.get('file')}")
            continue
        if f.name != f"{d}.png":
            errors.append(f"{d}: file name {f.name} does not match date")
        size = png_size(f)
        if size != (1024, 1024):
            errors.append(f"{d}: PNG size {size}, expected (1024, 1024)")
    on_disk = {p.stem for p in (ROOT / "posters").glob("*.png")}
    for extra in sorted(on_disk - seen):
        errors.append(f"posters/{extra}.png on disk but not in posters.json")
    if errors:
        print("ARCHIVE AUDIT FAILED")
        for err in errors:
            print(" -", err)
        return 1
    print(f"ARCHIVE AUDIT OK: {len(editions)} edition(s): " +
          ", ".join(sorted(seen, reverse=True)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
