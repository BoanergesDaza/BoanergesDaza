#!/usr/bin/env python3
"""Regenerate the README drawings. Use --from-json to skip the GitHub request."""
import json
import os
import sys
from pathlib import Path

from readme_art import data, render

REPO = Path(__file__).resolve().parents[1]


def main(argv: list, root: Path = REPO) -> int:
    fetched = not argv
    try:
        if fetched:
            stats = data.summarize(data.fetch(os.environ["USERNAME"], os.environ["GITHUB_TOKEN"]))
        elif len(argv) == 2 and argv[0] == "--from-json":
            stats = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
        else:
            print("usage: build.py [--from-json FILE]", file=sys.stderr)
            return 2
    except (RuntimeError, KeyError, OSError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1

    # Draw everything before writing so a failure leaves the old files alone.
    files = {
        "assets/readme/hero.svg": render.hero(),
        "assets/readme/equations.svg": render.equations(),
        "assets/readme/skyline.svg": render.skyline(stats),
        "assets/readme/languages.svg": render.languages(stats),
        "assets/readme/stats.svg": render.stats(stats),
    }
    if fetched:
        files["data/stats.json"] = json.dumps(stats, indent=1)
    for name, content in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
