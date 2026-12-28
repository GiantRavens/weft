"""build_curated.py BOOK [--work W]: write a book's curated/, notes/ and vowel-length table from its checked batches.

Reads spec/b*.txt (each must pass check_spec.py), notes/*.txt (one note in a row: `ID slug | text | what it leans on`) and
by.yaml. Writes three files, wholly and every time: curated/bookNN.yaml (gloss, lemma, tag, enclitic), notes/bookNN.yaml and
pipeline/weft/data/lat_quantities_<poem>-<book>.yaml. In the table a form stands once, with its commonest lengths; a word whose
lengths differ (rēgīnā beside rēgīna) stands under its own id. A form that another book's table has is left out: the tables are merged,
so the table of a book that fills a gap must not change a form of a later book either."""
import datetime
from llib import *
from check_spec import parse, check
from mkws import tidy

NOTE = re.compile(r"(\d+\.\d+(?:\.\d+)?) ([a-z0-9][a-z0-9-]*)$")


def read_notes(d, pre):
    out, bad = [], []
    for f in sorted((d / "notes").glob("*.txt")):
        for k, r in enumerate(f.read_text(encoding="utf-8").splitlines(), start=1):
            if not r.strip() or r.startswith("#"): continue
            p = [nfc(x.strip()) for x in r.split(" | ")]; h = NOTE.match(p[0])
            if not h or len(p) not in (2, 3): bad.append(f"{f.name}:{k}: a note is `1.16.3 slug | text | what it leans on`: {r[:60]}"); continue
            out.append((f"{pre}.{h[1]}", h[2], p[1], p[2] if len(p) == 3 else "", f"{f.name}:{k}"))
    return out, bad


if __name__ == "__main__":
    work, book, _ = args(); m = manifest(work); pre = m["prefix"]; d = bdir(work, book); by = credit(d)
    today = by.get("date") or datetime.date.today().isoformat(); BY = quote(by["annotation"]); g = {t["id"]: t for ln in gen(work, book) for t in ln["tokens"]}
    out = [f"# {m['title']}, book {book}: gloss, lemma and tag of each word. Wins over gen/. Written by tools/latin-epic from the annotated batches;\n# a correction to the treebank has its reason beside it.\n"]
    forms, tot, failed, odd = collections.defaultdict(lambda: collections.defaultdict(list)), collections.Counter(), False, []
    for b in batches(work, book):
        bad, ntok, ncorr, _ = check(work, book, b["batch"])
        if bad: print(f"{b['batch']}: FAIL {len(bad)} problems (run check_spec.py)"); failed = True; continue
        lines, lic, _ = parse(d / "spec" / f"{b['batch']}.txt"); rng = f"{book}.{b['first']}-{b['last']}"; corr = []
        out.append(f"- by: {BY}\n  date: {today}\n  why: {quote(f'gloss of {rng}')}\n  status: draft\n  set:")
        for lid, _, toks in lines:
            for n, s, q, gl, lem, tag, why in toks:
                tid = f"{lid}.{n}"; t = g[tid]; out.append(f"    {tid}: {{gloss: {quote(gl)}}}")
                forms[nfc(s.lower())][q].append(tid); f = []
                if lem != t.get("lemma"): f.append(f"lemma: {quote(lem)}")
                if tag != t.get("morph") or tag == "m--------": f.append(f"morph: {quote(tag)}")
                e = enclitic_of(q)
                if e != t.get("enclitic"): f.append("enclitic: " + (json.dumps(e) if e else "null"))
                if f: corr.append((tid, ", ".join(f), s, why or ("spelling of the headword" if len(f) == 1 or f[0].startswith("lemma") else "the enclitic's own headword")))
        out.append("")
        if corr:
            out.append(f"- by: {BY}\n  date: {today}\n  why: {quote(f'lemma, tag and enclitic put right against the treebank in {rng}')}\n  status: draft\n  set:")
            out += [f"    {tid}: {{{f}}}   # {s}: {why}" for tid, f, s, why in corr] + [""]
        odd += [(k, v) for k, v in lic.items()]; tot["words"] += ntok; tot["entries put right"] += len(corr); tot["readings changed"] += ncorr
    notes, bad = read_notes(d, pre); seen = set()
    lids = {ln["id"] for ln in gen(work, book)}
    for at, slug, text, leans, where in notes:
        if at not in g and at not in lids: bad.append(f"{where}: no word or line {at}")
        if (at.split(".")[2], slug) in seen: bad.append(f"{where}: {slug} stands twice on that line")
        seen.add((at.split(".")[2], slug))
        if re.search(r"[—–]| - ", text): bad.append(f"{where}: a dash in the text; use a full stop or a comma")
        if "`" in text: bad.append(f"{where}: a backtick in the text; the page shows it as it is")
        if len(text.split()) > 110: bad.append(f"{where}: {len(text.split())} words; cut to 110")
    for x in bad: print(x)
    if failed or bad: sys.exit(1)
    nout = [f"# Notes for {m['title']}, book {book}, for a general reader. {by['notes']}\n"]
    for at, slug, text, leans, _ in sorted(notes, key=lambda x: [int(y) for y in x[0].split(".")[1:]]):
        nout.append(f"- id: n.{'.'.join(at.split('.')[:3])}.{slug}\n  attach: {at}\n  kind: editorial\n  status: draft\n  by: {BY}\n" + (f"  leans_on: {quote(leans)}\n" if leans else "") + f"  text: {quote(text)}\n")
    earlier = {}
    for f in sorted((REPO / "pipeline/weft/data").glob(table_path(work, 0).name.replace("-0.", "-*."))):
        if f != table_path(work, book): earlier.update(load(f))
    tab, own = {}, {}
    for s, qs in sorted(forms.items()):
        top = earlier.get(s) or max(qs, key=lambda q: len(qs[q]))
        if s not in earlier: tab[s] = top
        for q, ids in qs.items():
            if q != top: own.update({i: q for i in ids})
    top = (f"# Vowel lengths of every form in {m['title']}, book {book}. Written by tools/latin-epic from the annotated batches; do not edit.\n"
           "# Macron: long vowel. + before an enclitic. j: consonantal i inside a word; jj where it makes the syllable before it heavy. v: u sounded w.\n"
           "# U+0361 joins two vowels the verse runs into one syllable. An entry under a word's id gives that one word other lengths than the form has elsewhere.\n"
           "# Stems from Lewis and Short; vowels before two consonants on the usual teaching (Bennett, Hidden Quantity); every line scans with these lengths.\n")
    table_path(work, book).write_text(top + "\n".join(f"{json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}" for k, v in [*tab.items(), *sorted(own.items(), key=lambda x: [int(y) for y in x[0].split('.')[1:]])]) + "\n", encoding="utf-8")
    cp, np = (wdir(work) / k / f"book{book:02d}.yaml" for k in ("curated", "notes"))
    for p, o in ((cp, out), (np, nout)): p.parent.mkdir(exist_ok=True); p.write_text("\n".join(o), encoding="utf-8"); load(p)
    print(dict(tot), "| forms", len(tab), "| words with lengths of their own", len(own), "| notes", len(notes))
    for k, v in odd: print("  licence", k, v)
