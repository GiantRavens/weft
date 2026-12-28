"""mkaudit.py BOOK [--whole] [--work W]: samples of the built book for the audits, in audit/: gloss-A/B/C.txt (every third line each, so that together
they hold the book), notes-A/B.txt (the notes in turn, with their lines), align-<translation>.txt (every third span, with a line either side).
With --whole the gloss files are three runs of lines, and the alignment files hold every span: for an audit that reads the whole book."""
from llib import *
from weft.build import assemble
work, book, rest = args(); whole = "--whole" in rest; d = bdir(work, book) / "audit"; data = assemble(wdir(work)); tab = {}
for f in manifest(work)["quantities"]: tab.update(load(REPO / f))
lines = [l for l in data["lines"] if l["id"].split(".")[1] == str(book)]; by = {l["id"]: l for l in lines}; out = {0: [], 1: [], 2: []}
for k, l in enumerate(lines):
    o = out[(k * 3 // len(lines) + 1) % 3 if whole else line_no(l["id"]) % 3]; o.append(f"## {l['id']}  {l['text']}   [{l.get('metre')}]")
    for t in l["tokens"]: o.append(f"  {t['id'].split('.')[-1]} {t['surface']} | {tab.get(t['id']) or tab.get(nfc(t['surface'].lower()))} | {t.get('gloss')} | {t.get('lemma')} | {t.get('morph')} ({decode(t.get('morph') or '')})")
for k, name in zip((1, 2, 0), "ABC"): (d / f"gloss-{name}.txt").write_text("\n".join(out[k]))
notes = [n for n in data["notes"] if n["attach"].split(".")[1] == str(book)]
for k, name in enumerate("AB"):
    o = []
    for n in notes[k::2]:
        p = n["attach"].split("."); lid = ".".join(p[:3]); word = by[lid]["tokens"][int(p[3]) - 1]["surface"] if len(p) > 3 else "(whole line)"
        o.append(f"## {n['id']}  on {word}\n   {lid}  {by[lid]['text']}\n   NOTE: {n['text']}" + (f"\n   LEANS ON: {n['leans_on']}" if n.get("leans_on") else "") + "\n")
    (d / f"notes-{name}.txt").write_text("\n".join(o))
idx = {l["id"]: i for i, l in enumerate(lines)}
for s in data["sense"]:
    spans = [sp for sp in s["spans"] if sp["lines"][0] in idx]; o = []
    took = spans if whole else spans[1::3]
    for sp in took:
        a, b = idx[sp["lines"][0]], idx[sp["lines"][1]]; o.append(f"## {s['tr']} {sp['lines'][0]} to {sp['lines'][1]}")
        o += [f"   {'(before) ' if i < a else '(after) ' if i > b else ''}{line_no(lines[i]['id'])} {lines[i]['text']}" for i in range(*((a, b + 1) if whole else (max(0, a - 1), min(len(lines), b + 2))))] + [f"   ENGLISH: {sp['text']}\n"]
    (d / f"align-{re.sub(r'[0-9]+$', '', s['tr'])}.txt").write_text("\n".join(o)); print(s["tr"], len(spans), "spans, sampled", len(took))
print(len(lines), "lines;", len(notes), "notes")
