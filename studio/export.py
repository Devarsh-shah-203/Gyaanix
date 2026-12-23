"""Command-line rendering for reproducible exports."""
import argparse
import json
from pathlib import Path

from .render.video import render


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lesson", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    if args.output.suffix.lower() != ".mp4" or args.output.exists():
        parser.error("Give a new .mp4 output path.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    data = json.loads(args.lesson.read_text(encoding="utf-8-sig"))
    try:
        duration = render(data, args.output, full=not args.preview)
    except Exception:
        args.output.unlink(missing_ok=True)
        raise
    print(f"{args.output} • {duration:g} seconds")


if __name__ == "__main__":
    main()
