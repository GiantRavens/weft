"""unchanged.py BOOK save|compare [--work W]: prove that adding BOOK leaves the published books as they were.

save (before the manifest or any file is touched; newbook.py does it if there is no baseline yet) writes
<work folder>/baseline/<work>-before-bookNN.json: the sha256 of every gen/ file, and the assembled lines, translation spans
and notes of every book but BOOK. compare rebuilds the same and prints what differs. The section field that
`pages:` adds to a line is left out: it is how a book finds its page, not part of the text."""
import hashlib, json, sys
from hlib import *
from weft.build import assemble

work, book, a = args(1, "save|compare")
p = WORK / "baseline" / f"{work}-before-book{book:02d}.json"
keep = lambda i: i.split(".")[1] != str(book)
def state():
    x = assemble(wdir(work))
    lines = [{k: v for k, v in l.items() if k not in ("stanza", "stanza_title")} for l in x["lines"] if keep(l["id"])]
    s = {"gen": {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted((wdir(work) / "gen").glob("book*.yaml")) if not f.name.startswith(f"book{book:02d}.")},
         "lines": lines, "sense": {t["tr"]: [sp for sp in t["spans"] if keep(sp["lines"][0])] for t in x["sense"]},
         "notes": [n for n in x["notes"] if keep(n["attach"])]}
    return json.loads(json.dumps(s, ensure_ascii=False, default=str))
if a[0] == "save":
    if p.exists(): sys.exit(f"{p.name} exists, left alone")
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(state(), ensure_ascii=False)); print("saved", p.name)
else:
    old, new = json.loads(p.read_text()), state(); bad = [k for k in old if old[k] != new[k]]
    print(f"{work} without book {book}: {len(new['gen'])} draft files, {len(new['lines'])} lines, {sum(map(len, new['sense'].values()))} spans, {len(new['notes'])} notes: "
          + ("CHANGED in " + ", ".join(bad) if bad else "unchanged"))
    sys.exit(1 if bad else 0)
