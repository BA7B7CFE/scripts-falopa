#!/usr/bin/env python3

"""
normalize_lf.py

Recursively scans a directory and normalizes text files to Unix (LF) line endings.

Features:
- Converts CRLF (\r\n) and old Mac CR (\r) to LF (\n).
- Preserves file access time (atime) and modification time (mtime).
- Skips files that are already normalized.
- Attempts to process only text files.
- Skips files that are not valid UTF-8.
- Supports --dry-run to preview which files would be modified without
  changing anything.

Examples:

    # Normalize current directory
    python normalize_lf.py

    # Normalize another directory
    python normalize_lf.py "D:\\Obsidian"

    # Preview changes only
    python normalize_lf.py --dry-run

    # Preview another directory
    python normalize_lf.py "D:\\Obsidian" --dry-run
"""

from pathlib import Path
import argparse
import os

TEXT_EXTENSIONS = {
    ".md",
    ".txt",
    ".json",
    ".yaml",
    ".yml",
    ".toml",
    ".ini",
    ".cfg",
    ".conf",
    ".csv",
    ".tsv",
    ".py",
    ".js",
    ".ts",
    ".jsx",
    ".tsx",
    ".html",
    ".css",
    ".scss",
    ".xml",
    ".sql",
    ".sh",
    ".bat",
    ".ps1",
    ".go",
    ".rs",
    ".java",
    ".c",
    ".cpp",
    ".h",
    ".hpp",
}

checked = 0
changed = 0


def is_text_file(path: Path) -> bool:
    """Best-effort detection of text files."""
    if path.suffix.lower() in TEXT_EXTENSIONS:
        return True

    try:
        with open(path, "rb") as f:
            chunk = f.read(4096)
        return b"\x00" not in chunk
    except Exception:
        return False


def normalize(path: Path, dry_run: bool):
    global checked, changed

    checked += 1

    try:
        data = path.read_bytes()
    except Exception:
        return

    if b"\r" not in data:
        return

    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return

    normalized = text.replace("\r\n", "\n").replace("\r", "\n")

    if normalized == text:
        return

    changed += 1

    if dry_run:
        print(f"[DRY RUN] Would normalize: {path}")
        return

    stat = path.stat()

    path.write_text(
        normalized,
        encoding="utf-8",
        newline="\n",
    )

    os.utime(path, (stat.st_atime, stat.st_mtime))

    print(f"Normalized: {path}")


def main():
    parser = argparse.ArgumentParser(
        description="Normalize text files to LF while preserving timestamps."
    )

    parser.add_argument(
        "directory",
        nargs="?",
        default=".",
        help="Directory to scan (default: current directory)",
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show files that would be modified without changing them.",
    )

    args = parser.parse_args()

    root = Path(args.directory)

    if not root.exists():
        print(f"Directory does not exist: {root}")
        return

    for path in root.rglob("*"):
        if path.is_file() and is_text_file(path):
            normalize(path, args.dry_run)

    print()
    print(f"Files checked : {checked}")
    if args.dry_run:
        print(f"Would change  : {changed}")
    else:
        print(f"Files changed : {changed}")


if __name__ == "__main__":
    main()
