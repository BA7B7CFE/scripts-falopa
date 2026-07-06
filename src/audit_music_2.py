from pathlib import Path

for ext in [".wtno1u", ".pamp", ".ha6da1"]:
    print(f"\n== {ext} ==")
    for f in Path(r"C:\Users\SJ\Documents\SJ\Music\Pop").rglob(f"*{ext}"):
        print(f)
        with open(f, "rb") as fp:
            print(fp.read(32).hex(" "))
