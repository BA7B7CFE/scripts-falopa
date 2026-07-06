from pathlib import Path

VAULT = Path(r"C:\Users\SJ\Documents\SJ\Vault")

DELETE = False  # Change to True once you've reviewed the list

empty_files = []

for md in VAULT.rglob("*.md"):
    if md.stat().st_size == 0:
        empty_files.append(md)

print(f"Empty Markdown files: {len(empty_files)}")

for md in empty_files:
    print(md.relative_to(VAULT))

if DELETE:
    for md in empty_files:
        md.unlink()

    print(f"\nDeleted {len(empty_files)} empty Markdown files.")
