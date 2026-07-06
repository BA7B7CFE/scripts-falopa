from pathlib import Path

VAULT = Path(r"C:\Users\SJ\Documents\SJ\Vault")

# Files to ignore when deciding if a directory is empty
IGNORE_FILES = {
    ".DS_Store",
    "desktop.ini",
    "Thumbs.db",
}

# Directories to ignore
IGNORE_DIRS = {
    ".obsidian",
    ".git",
}

DELETE = False


def is_effectively_empty(directory: Path) -> bool:
    """
    Returns True if the directory contains nothing except ignored files.
    """
    for child in directory.iterdir():

        if child.name in IGNORE_FILES:
            continue

        if child.is_dir():
            if child.name in IGNORE_DIRS:
                return False

            # Any non-ignored subdirectory means it's not empty
            return False

        # Any non-ignored file means it's not empty
        return False

    return True


dirs = sorted(
    (d for d in VAULT.rglob("*") if d.is_dir()),
    key=lambda p: len(p.parts),
    reverse=True,
)

empty_dirs = []

for d in dirs:
    if is_effectively_empty(d):
        empty_dirs.append(d)

print(f"Empty directories: {len(empty_dirs)}")

for d in empty_dirs:
    print(d.relative_to(VAULT))

if DELETE:
    for d in empty_dirs:
        # Delete ignored files first
        for child in d.iterdir():
            if child.is_file() and child.name in IGNORE_FILES:
                child.unlink()

        d.rmdir()
