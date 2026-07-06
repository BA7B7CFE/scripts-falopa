from pathlib import Path

DRY_RUN = False
PATH = "C:\\Users\\SJ\\Documents\\SJ\\Inbox\\txt"

renamed = 0

for txt_file in Path(PATH).rglob("*.txt"):
    target = txt_file.with_suffix(".md")

    # If the target already exists, append _1, _2, ...
    if target.exists():
        i = 1
        while True:
            candidate = target.with_name(f"{target.stem}_{i}.md")
            if not candidate.exists():
                target = candidate
                break
            i += 1

    print(f"{txt_file} -> {target}")

    if not DRY_RUN:
        txt_file.rename(target)

    renamed += 1

print(f"\nFiles processed: {renamed}")

if DRY_RUN:
    print("Dry run only. Set DRY_RUN = False to apply.")