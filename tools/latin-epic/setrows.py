"""setrows.py BOOK FILE [--work W]: apply word fixes from a file, one in a row: `1.16.3 | lengths | gloss | lemma | tag | reason`.
An empty field keeps what is there. Keep FILE in the book's audit/ folder: it is the record of what the audits changed."""
from llib import *
work, book, a = args(1, "FILE"); pre = manifest(work)["prefix"]; fixes = {}; done = set()
for r in open(a[0], encoding="utf-8"):
    if r.strip() and not r.startswith("#"):
        p = [x.strip() for x in r.rstrip("\n").split("|")]
        if len(p) != 6: sys.exit(f"cannot read: {r}")
        fixes[f"{pre}.{p[0].removeprefix(pre + '.')}"] = p[1:]
for b in batches(work, book):
    p = bdir(work, book) / "spec" / f"{b['batch']}.txt"; rows = p.read_text().split("\n"); lid = ""
    for i, r in enumerate(rows):
        if r.startswith("## "): lid = r.split()[1]
        m = re.match(r"(\d+) \S+ \|", r); f = fixes.get(f"{lid}.{m[1]}") if m else None
        if not f: continue
        old = [x.strip() for x in r.split("|")]; old += [""] * (6 - len(old))
        rows[i] = " | ".join([old[0]] + [x or y for x, y in zip(f, old[1:])]); done.add(f"{lid}.{m[1]}"); print(f"{lid}: {r}\n      -> {rows[i]}")
    p.write_text("\n".join(rows))
print(len(done), "rows set;", "not found: " + ", ".join(sorted(set(fixes) - done)) if set(fixes) - done else "all found")
