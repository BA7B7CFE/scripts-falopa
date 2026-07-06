#!/usr/bin/env python3

from pathlib import Path
from collections import Counter, defaultdict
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
}


def human_size(num):
    units = ["B", "KB", "MB", "GB", "TB"]
    size = float(num)

    for unit in units:
        if size < 1024 or unit == units[-1]:
            return f"{size:.1f} {unit}"
        size /= 1024


def main():
    parser = argparse.ArgumentParser(
        description="List every non-music file under a directory."
    )
    parser.add_argument("root", type=Path)
    args = parser.parse_args()

    root = args.root.resolve()

    if not root.is_dir():
        raise SystemExit(f"{root} is not a directory")

    extension_counts = Counter()
    extension_sizes = defaultdict(int)

    total_files = 0
    total_bytes = 0

    print("=== Non-music files ===\n")

    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue

        ext = path.suffix.lower()

        if ext in MUSIC_EXTENSIONS:
            continue

        rel = path.relative_to(root)
        size = path.stat().st_size

        print(rel)

        ext = ext or "<no extension>"
        extension_counts[ext] += 1
        extension_sizes[ext] += size

        total_files += 1
        total_bytes += size

    print("\n")
    print("=" * 60)
    print("Summary by extension")
    print("=" * 60)

    print(f"{'Extension':<18}{'Files':>8}{'Size':>14}")
    print("-" * 40)

    for ext, count in extension_counts.most_common():
        print(
            f"{ext:<18}"
            f"{count:>8}"
            f"{human_size(extension_sizes[ext]):>14}"
        )

    print("-" * 40)
    print(f"{'TOTAL':<18}{total_files:>8}{human_size(total_bytes):>14}")


if __name__ == "__main__":
    main()