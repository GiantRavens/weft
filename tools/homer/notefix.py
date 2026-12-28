"""notefix.py BOOK FILE [--work W]: exact text replacements inside the note rows (`@ ...`) of a book's specs.

FILE holds one replacement per row: `slug | old text | new text`; the old text must stand exactly once in that
note. A row `* | old | new` replaces the word in every note of the book (spelling). Keep FILE in audit/."""
import re
from hlib import *
work, book, a = args(1, "FILE")
d = bdir(work, book); ok = True
specs = {b["batch"]: (d / "spec" / f"{b['batch']}.txt") for b in batches(work, book)}
rows = {k: p.read_text().split("\n") for k, p in specs.items()}
for r in open(a[0], encoding="utf-8"):
    if not r.strip() or r.startswith("#"): continue
    slug, old, new = [x.strip() for x in r.rstrip("\n").split(" | ")]
    n = 0
    for k in rows:
        for i, s in enumerate(rows[k]):
            if not s.startswith("@"): continue
            if slug == "*": c = len(re.findall(rf"\b{old}", s)); rows[k][i] = re.sub(rf"\b{old}", new, s); n += c
            elif s.split()[2] == slug and s.count(old) == 1: rows[k][i] = s.replace(old, new); n += 1
    print(f"{slug}: {n} replaced ({old[:40]} -> {new[:40]})")
    if slug != "*" and n != 1: ok = False; print("   PROBLEM: expected exactly one")
for k, p in specs.items(): p.write_text("\n".join(rows[k]))
sys.exit(0 if ok else 1)
