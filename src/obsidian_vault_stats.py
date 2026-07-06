#!/usr/bin/env python3
"""
Obsidian Vault Statistics

Scans an Obsidian vault and generates useful statistics for
cleanup, organization and LLM planning.

Usage:
    python obsidian_vault_stats.py
    python obsidian_vault_stats.py "D:/Vault"
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

IMAGE_EXTS = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg",
    ".bmp", ".tif", ".tiff", ".ico"
}

AUDIO_EXTS = {
    ".mp3", ".wav", ".ogg", ".flac", ".m4a", ".aac"
}

VIDEO_EXTS = {
    ".mp4", ".mov", ".avi", ".mkv", ".webm"
}

DOCUMENT_EXTS = {
    ".pdf", ".doc", ".docx", ".xls", ".xlsx",
    ".ppt", ".pptx", ".odt"
}

ARCHIVE_EXTS = {
    ".zip", ".rar", ".7z", ".tar", ".gz"
}

EXCLUDED_DIRS = {
    ".git",
    ".obsidian",
}


def human_size(size: int) -> str:
    units = ["B", "KB", "MB", "GB", "TB"]

    value = float(size)

    for unit in units:
        if value < 1024 or unit == units[-1]:
            return f"{value:.2f} {unit}"
        value /= 1024


def estimate_tokens(characters: int) -> int:
    return round(characters / 4)


def attachment_type(ext: str) -> str:
    ext = ext.lower()

    if ext in IMAGE_EXTS:
        return "images"

    if ext in AUDIO_EXTS:
        return "audio"

    if ext in VIDEO_EXTS:
        return "video"

    if ext in DOCUMENT_EXTS:
        return "documents"

    if ext in ARCHIVE_EXTS:
        return "archives"

    return "other"


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "vault",
        nargs="?",
        default=".",
        help="Vault path (default: current directory)"
    )

    args = parser.parse_args()

    vault = Path(args.vault).resolve()

    if not vault.exists():
        print("Vault does not exist.")
        return

    total_files = 0
    total_dirs = 0
    total_size = 0

    md_files = 0
    empty_notes = 0

    total_words = 0
    total_chars = 0

    attachments = Counter()

    largest_notes = []
    largest_files = []

    notes_csv = []

    for item in vault.rglob("*"):
        if any(part in EXCLUDED_DIRS for part in item.parts):
            continue

        if item.is_dir():
            total_dirs += 1
            continue

        total_files += 1

        size = item.stat().st_size
        total_size += size

        largest_files.append((size, item))

        if item.suffix.lower() != ".md":
            attachments[attachment_type(item.suffix)] += 1
            continue

        md_files += 1

        try:
            text = item.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue

        chars = len(text)
        words = len(text.split())

        total_chars += chars
        total_words += words

        if chars == 0:
            empty_notes += 1

        largest_notes.append((words, item))

        notes_csv.append({
            "path": str(item.relative_to(vault)),
            "words": words,
            "characters": chars,
            "estimated_tokens": estimate_tokens(chars),
            "size_bytes": size,
        })

    largest_notes.sort(reverse=True)
    largest_files.sort(reverse=True)

    avg_words = total_words / md_files if md_files else 0
    avg_chars = total_chars / md_files if md_files else 0

    estimated_tokens = estimate_tokens(total_chars)

    print("=" * 60)
    print("OBSIDIAN VAULT REPORT")
    print("=" * 60)

    print(f"Vault               : {vault}")
    print()

    print("GENERAL")
    print(f"Folders             : {total_dirs:,}")
    print(f"Files               : {total_files:,}")
    print(f"Markdown notes      : {md_files:,}")
    print(f"Attachments         : {total_files - md_files:,}")
    print(f"Vault size          : {human_size(total_size)}")

    print()

    print("CONTENT")
    print(f"Words               : {total_words:,}")
    print(f"Characters          : {total_chars:,}")
    print(f"Estimated tokens    : {estimated_tokens:,}")
    print(f"Average words/note  : {avg_words:.1f}")
    print(f"Average chars/note  : {avg_chars:.1f}")
    print(f"Empty notes         : {empty_notes}")

    print()

    print("ATTACHMENTS")

    for key in [
        "images",
        "audio",
        "video",
        "documents",
        "archives",
        "other",
    ]:
        print(f"{key.capitalize():18} {attachments[key]:>8}")

    print()

    print("TOP 10 LARGEST NOTES")

    for words, path in largest_notes[:10]:
        print(f"{words:>8,} words   {path.relative_to(vault)}")

    print()

    print("TOP 10 LARGEST FILES")

    for size, path in largest_files[:10]:
        print(f"{human_size(size):>10}   {path.relative_to(vault)}")

    print()

    print("LLM ESTIMATE")

    contexts = [
        8_000,
        32_000,
        128_000,
        200_000,
        1_000_000,
    ]

    for context in contexts:
        chunks = (estimated_tokens + context - 1) // context
        print(f"{context:>8,} tokens : {chunks} chunk(s)")

    stats = {
        "vault": str(vault),
        "folders": total_dirs,
        "files": total_files,
        "markdown_notes": md_files,
        "attachments": dict(attachments),
        "vault_size_bytes": total_size,
        "vault_size_human": human_size(total_size),
        "words": total_words,
        "characters": total_chars,
        "estimated_tokens": estimated_tokens,
        "average_words_per_note": avg_words,
        "average_characters_per_note": avg_chars,
        "empty_notes": empty_notes,
    }

    with open("vault_stats.json", "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)

    with open(
        "notes.csv",
        "w",
        newline="",
        encoding="utf-8",
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=notes_csv[0].keys() if notes_csv else []
        )

        if notes_csv:
            writer.writeheader()
            writer.writerows(notes_csv)

    print()
    print("Generated:")
    print("  vault_stats.json")
    print("  notes.csv")


if __name__ == "__main__":
    main()