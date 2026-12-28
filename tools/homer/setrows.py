"""setrows.py BOOK FILE [--work W]: apply many word fixes at once.

FILE holds one fix per row: `ID | gloss | lemma | tag | reason`. An empty gloss keeps the gloss there. Give only
`ID | gloss` to leave any correction alone; give `-` as the lemma to remove a correction and return to the treebank.
An empty lemma or tag keeps the treebank's. A `#` row is a comment. Keep FILE in the book's audit/ folder: it is
the record of what the audits changed."""
import re
from hlib import *
work, book, a = args(1, "FILE")
fixes = {}
for r in open(a[0], encoding="utf-8"):
    if r.strip() and not r.startswith("#"):
        p = [x.strip() for x in r.rstrip("\n").split("|")]
        if len(p) not in (2, 3, 5): sys.exit(f"cannot read: {r}")
        fixes[p[0]] = p[1:]
d, done = bdir(work, book), set()
for b in batches(work, book):
    p = d / "spec" / f"{b['batch']}.txt"; rows = p.read_text().split("\n"); lid = ""
    for i, r in enumerate(rows):
        if r.startswith("## "): lid = r.split()[1]
        m = re.match(r"(\d+) \S+ \|", r)
        f = fixes.get(f"{lid}.{m[1]}") if m else None
        if not f: continue
        old = [x.strip() for x in r.split("|")]
        new = [old[0], f[0] or old[1]] + (old[2:] if len(f) == 1 else [] if f[1] == "-" else f[1:])
        rows[i] = " | ".join(new); done.add(f"{lid}.{m[1]}")
        print(f"{b['batch']} {lid}: {r}\n      -> {rows[i]}")
    p.write_text("\n".join(rows))
print(len(done), "rows set;", "not found: " + ", ".join(sorted(set(fixes) - done)) if set(fixes) - done else "all found")
