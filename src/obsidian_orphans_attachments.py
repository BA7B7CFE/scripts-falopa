from pathlib import Path
import shutil
import re

# ----------------------------
# Configuration
# ----------------------------

VAULT = Path(r"C:\Users\SJ\Documents\SJ\Vault")
DESTINATION = Path(r"C:\Users\SJ\Documents\SJ\Vault\Orphaned_Attachments")

# Extensions considered attachments
ATTACHMENT_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg",
    ".pdf",
    ".mp3", ".wav", ".ogg", ".m4a",
    ".mp4", ".mov", ".avi",
    ".zip", ".7z", ".rar",
    ".doc", ".docx",
    ".xls", ".xlsx",
    ".ppt", ".pptx",
    ".canvas",
}

DRY_RUN = False

# ----------------------------

wikilink_pattern = re.compile(r"!\[\[([^\]]+)\]\]|\[\[([^\]]+)\]\]")
markdown_pattern = re.compile(r"!\[[^\]]*]\(([^)]+)\)|\[[^\]]*]\(([^)]+)\)")


def normalize_target(target):
    target = target.split("|")[0]
    target = target.split("#")[0]
    return Path(target).name.lower()


referenced = set()

for md in VAULT.rglob("*.md"):
    try:
        text = md.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        text = md.read_text(encoding="utf-8", errors="ignore")

    for m in wikilink_pattern.finditer(text):
        target = m.group(1) or m.group(2)
        if target:
            referenced.add(normalize_target(target))

    for m in markdown_pattern.finditer(text):
        target = m.group(1)
        if not target:
            continue
        if target.startswith("http"):
            continue
        referenced.add(normalize_target(target))

attachments = []

for file in VAULT.rglob("*"):
    if (
        file.is_file()
        and file.suffix.lower() in ATTACHMENT_EXTENSIONS
    ):
        attachments.append(file)

orphans = [
    f for f in attachments
    if f.name.lower() not in referenced
]

print(f"Attachments: {len(attachments)}")
print(f"Referenced : {len(referenced)}")
print(f"Orphans    : {len(orphans)}")
print()

for orphan in orphans:
    print(orphan.relative_to(VAULT))

if not DRY_RUN:
    DESTINATION.mkdir(parents=True, exist_ok=True)

    for orphan in orphans:
        target = DESTINATION / orphan.name

        # Avoid overwriting files with same name
        if target.exists():
            stem = orphan.stem
            suffix = orphan.suffix
            i = 1
            while True:
                candidate = DESTINATION / f"{stem}_{i}{suffix}"
                if not candidate.exists():
                    target = candidate
                    break
                i += 1

        shutil.move(str(orphan), str(target))

    print(f"\nMoved {len(orphans)} orphan attachments.")
else:
    print("\nDRY RUN ONLY. Nothing was moved.")
