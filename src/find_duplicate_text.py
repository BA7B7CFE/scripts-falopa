#!/usr/bin/env python3

"""
find_duplicate_text.py

Recursively scans a directory looking for duplicate UTF-8 text files.

Normalization:
- Remove UTF-8 BOM
- CRLF -> LF
- CR -> LF

Default behavior:
    Dry run (nothing is modified).

Use --delete to move duplicate files to the operating system's Trash
(Windows Recycle Bin / Linux Trash / macOS Trash).

The oldest file (by modification time) is kept.
All newer duplicates are removed.

Examples

    python find_duplicate_text.py .
    python find_duplicate_text.py D:\Obsidian
    python find_duplicate_text.py . --delete
"""

from pathlib import Path
from collections import defaultdict
from datetime import datetime
import argparse
import hashlib

from send2trash import send2trash


TEXT_EXTENSIONS = {
    ".md", ".txt", ".json", ".yaml", ".yml", ".toml",
    ".ini", ".cfg", ".conf", ".csv", ".tsv",
    ".py", ".js", ".ts", ".jsx", ".tsx",
    ".html", ".css", ".scss", ".xml",
    ".sql", ".sh", ".bat", ".ps1",
    ".go", ".rs", ".java",
    ".c", ".cpp", ".h", ".hpp",
}


def is_text_file(path: Path):
    if path.suffix.lower() in TEXT_EXTENSIONS:
        return True

    try:
        with open(path, "rb") as f:
            return b"\x00" not in f.read(4096)
    except Exception:
        return False


def normalized_bytes(path: Path):
    try:
        data = path.read_bytes()
    except Exception:
        return None

    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return None

    text = text.replace("\r\n", "\n").replace("\r", "\n")

    return text.encode("utf-8")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def fmt_time(ts):
    return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")


def main():

    parser = argparse.ArgumentParser(
        description="Find duplicate text files ignoring line endings."
    )

    parser.add_argument(
        "directory",
        nargs="?",
        default=".",
        help="Directory to scan.",
    )

    parser.add_argument(
        "--delete",
        action="store_true",
        help="Move duplicate files to the OS Trash.",
    )

    args = parser.parse_args()

    root = Path(args.directory)

    hashes = defaultdict(list)

    checked = 0
    skipped = 0

    for path in root.rglob("*"):

        if not path.is_file():
            continue

        if not is_text_file(path):
            skipped += 1
            continue

        checked += 1

        data = normalized_bytes(path)

        if data is None:
            skipped += 1
            continue

        hashes[sha256(data)].append(path)

    groups = 0
    files_to_delete = 0
    bytes_to_delete = 0

    print()

    for files in hashes.values():

        if len(files) < 2:
            continue

        groups += 1

        files = sorted(
            files,
            key=lambda p: p.stat().st_mtime
        )

        keep = files[0]
        duplicates = files[1:]

        print("=" * 80)
        print(f"Duplicate group #{groups}")
        print("-" * 80)

        st = keep.stat()
        print(f"[KEEP]   {fmt_time(st.st_mtime)}  {keep}")

        for dup in duplicates:

            st = dup.stat()

            print(f"[DELETE] {fmt_time(st.st_mtime)}  {dup}")

            files_to_delete += 1
            bytes_to_delete += st.st_size

            if args.delete:
                try:
                    send2trash(str(dup))
                except Exception as e:
                    print(f"    ERROR: {e}")

        print()

    print("=" * 80)

    print(f"Files checked     : {checked}")
    print(f"Files skipped     : {skipped}")
    print(f"Duplicate groups  : {groups}")
    print(f"Files to delete   : {files_to_delete}")
    print(f"Space recovered   : {bytes_to_delete / 1024 / 1024:.2f} MB")

    if args.delete:
        print("\nDuplicates have been moved to the OS Trash.")
    else:
        print("\nDry run only. Use --delete to move duplicates to the Trash.")


if __name__ == "__main__":
    main()