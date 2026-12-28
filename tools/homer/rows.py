"""rows.py BOOK WORD [WORD...] [--work W]: every word of a book, the one in hand or a published one, whose bare form (no accents) or lemma
matches one of the WORDs: id, word, gloss, final lemma and tag, the treebank's lemma and tag, the line.
For reading a sensor's class across the whole book, and for settling a finding by what the published books do."""
from hlib import *
from check_spec import parse
work, book, words = args(1, "WORD...")
want = {bare(w) for w in words}
spec = {}
bl = batches(work, book) if (WORK / f"{work}-book{book:02d}" / "batches.json").exists() else None
for b in bl or []:
    for lid, toks in parse(bdir(work, book) / "spec" / f"{b['batch']}.txt")[0]:
        for n, s, gl, lem, tag, why in toks: spec[f"{lid}.{n}"] = {k: v for k, v in (("gloss", gl), ("lemma", lem), ("morph", tag)) if v}
cur = spec if bl else curated(work, only_book=book)
for ln in gen(work, book):
    for t in ln["tokens"]:
        c = cur.get(t["id"], {}); lem = c.get("lemma", t.get("lemma")) or ""
        if bare(t["surface"]) in want or bare(lem) in want:
            print(f"{t['id']} {t['surface']} | {c.get('gloss')} | {lem} {c.get('morph', t.get('morph'))} | treebank {t.get('lemma')} {t.get('morph')} | {ln['text']}")
