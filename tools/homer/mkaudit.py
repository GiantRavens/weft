"""mkaudit.py BOOK [--work W]: audit samples from the built work (run after build_curated.py and build_sense.py).

Writes in the book's audit/ folder:
  gloss-A.txt, gloss-B.txt, gloss-C.txt   three interleaved samples that together cover the whole book
                                          (line n goes to sample n mod 3): rows as published
  notes-A.txt, notes-B.txt                the notes, alternately, each with its line
  align-<short>.txt                       every 3rd span of each translation with a line of context either side
Give each file to a reader who did not make or review the annotation; README.md, step 7, says how to report."""
from hlib import *
from tr_units import SHORT
from weft.build import assemble

work, book, _ = args()
d = bdir(work, book) / "audit"
data = assemble(wdir(work))
lines = [l for l in data["lines"] if l["id"].split(".")[1] == str(book)]
by = {l["id"]: l for l in lines}
out = {0: [], 1: [], 2: []}
for l in lines:
    o = out[line_no(l["id"]) % 3]
    o.append(f"## {l['id']}  {l['text']}")
    for t in l["tokens"]:
        o.append(f"  {t['id'].split('.')[-1]} {t['surface']} | {t.get('gloss')} | {t.get('lemma')} | {t.get('morph')} ({decode(t.get('morph') or '')})")
    o.append("")
for k, name in zip((1, 2, 0), "ABC"):
    (d / f"gloss-{name}.txt").write_text("\n".join(out[k]))
notes = [n for n in data["notes"] if n["attach"].split(".")[1] == str(book)]
for k, name in enumerate("AB"):
    o = []
    for n in notes[k::2]:
        lid = ".".join(n["attach"].split(".")[:3]); tok = n["attach"].split(".")[3:]
        word = by[lid]["tokens"][int(tok[0]) - 1]["surface"] if tok else "(whole line)"
        o.append(f"## {n['id']}  on {n['attach']} {word}\n   {lid}  {by[lid]['text']}\n   NOTE: {n['text']}" + (f"\n   LEANS ON: {n['leans_on']}" if n.get("leans_on") else "") + "\n")
    (d / f"notes-{name}.txt").write_text("\n".join(o))
idx = {l["id"]: i for i, l in enumerate(lines)}
for s in data["sense"]:
    spans = [sp for sp in s["spans"] if sp["lines"][0] in idx]
    o = []
    for sp in spans[1::3]:
        a, b = idx[sp["lines"][0]], idx[sp["lines"][1]]
        o.append(f"## {s['tr']} {sp['lines'][0]} to {sp['lines'][1]}")
        if a: o.append(f"   (before) {lines[a - 1]['text']}")
        for l in lines[a:b + 1]: o.append(f"   {line_no(l['id'])}  {l['text']}")
        if b + 1 < len(lines): o.append(f"   (after)  {lines[b + 1]['text']}")
        o.append(f"   ENGLISH: {sp['text']}\n")
    (d / f"align-{SHORT.get(s['tr'], s['tr'])}.txt").write_text("\n".join(o))
    print(s["tr"], len(spans), "spans, sampled", len(spans[1::3]))
print(len(lines), "lines;", len(notes), "notes")
