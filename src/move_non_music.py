#!/usr/bin/env python3

from pathlib import Path
import shutil
import argparse

MUSIC_EXTENSIONS = {
    ".mp3",
    ".flac",
    ".m4a",
    ".aac",
    ".ogg",
    ".opus",
    ".wav",
    ".aiff",
    ".ape",
    ".wv",
    ".mpc",
    ".wma",
    ".alac",
    ".dsf",
    ".dff",
    ".mid",
    ".midi",
    ".mod",
    ".xm",
    ".it",
    ".s3m",
    #".cue",   # keep
    #".m3u",   # keep
    #".m3u8",  # keep
}

def should_move(path: Path) -> bool:
    return path.suffix.lower() not in MUSIC_EXTENSIONS


def main():
    parser = argparse.ArgumentParser(
        description="Move non-music files while preserving the directory structure."
    )
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be moved without doing it.",
    )

    args = parser.parse_args()

    source = args.source.resolve()
    destination = args.destination.resolve()

    moved = 0

    for path in sorted(source.rglob("*")):
        if not path.is_file():
            continue

        if not should_move(path):
            continue

        relative = path.relative_to(source)
        target = destination / relative

        print(f"{relative}")

        if not args.dry_run:
            target.parent.mkdir(parents=True, exist_ok=True)

            # Fast if same volume; copy+delete if different.
            shutil.move(path, target)

        moved += 1

    print()
    print(f"{moved} files {'would be moved' if args.dry_run else 'moved'}.")


if __name__ == "__main__":
    main()
