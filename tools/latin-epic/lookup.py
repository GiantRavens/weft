"""lookup.py: open a source while annotating or writing a note.

  lookup.py ls WORD [WORD ...] [WIDTH]    Lewis and Short entries, with their vowel marks (fetch once: uv run weft lexica)
  lookup.py find REGEX                    lines of the poem's pinned edition that match, in every book (no marks, i for j)
  lookup.py text 6.791 [6.807]            lines of the poem's pinned edition
  lookup.py weft WORD [WORD ...]          the word, or lemma, in every published Latin work of the library: gloss, lemma, tag
  lookup.py lib WORK LINE [LINE]          a published work of the library, text and first translation (homer-iliad 20.300 20.308)
  lookup.py files                         the sources on disk; put them in <work folder>/ref/
  lookup.py src FILE REGEX [WIDTH] [N]    text of a source around a match"""
import html
from llib import *
a = sys.argv[1:]
if not a: sys.exit(__doc__)
c = a.pop(0); REF = WORK / "ref"
def poem(work="virgil-aeneid"):
    import xml.etree.ElementTree as ET
    out = {}
    for d in ET.parse(wdir(work) / manifest(work)["edition"]["file"]).getroot().iter("{http://www.tei-c.org/ns/1.0}div"):
        if (d.get("subtype") or "").lower() == "book" and (d.get("n") or "").isdigit():
            for l in d.iter("{http://www.tei-c.org/ns/1.0}l"): out[(int(d.get("n")), int(re.sub(r"\D", "", l.get("n") or "") or 0))] = " ".join("".join(l.itertext()).split())
    return out
if c == "ls":
    w = int(a.pop()) if a[-1].isdigit() else 1400
    from weft import lexica
    s = (next(lexica.CACHE.glob("lat.ls.perseus-eng2.xml"))).read_text(errors="ignore")
    for x in a:
        k = bare(x).replace("v", "[uv]").replace("j", "[ij]").replace("i", "[ij]").replace("u", "[uv]").replace("[[uv]v]", "[uv]").replace("[[ij]j]", "[ij]").replace("[i[ij]]", "[ij]")
        hits = list(re.finditer(rf'<(entryFree|div2)\b[^>]*?\bkey="{k}\d*"', s, flags=re.I))
        if not hits: print("**", x, ": no entry under this spelling")
        for m in hits: print("**", " ".join(html.unescape(re.sub(r"<[^>]+>", "", s[m.start():s.find(f"</{m[1]}>", m.start())])).split())[:w], "\n")
elif c == "find":
    h = [(k, v) for k, v in poem().items() if re.search(a[0].replace("j", "i"), bare(v))]; print(len(h), "lines")
    for k, v in h[:60]: print(f"  {k[0]}.{k[1]} {v}")
elif c == "text":
    t = poem(); b, x = map(int, a[0].split(".")); y = int(a[1].split(".")[-1]) if len(a) > 1 else x
    for i in range(x, y + 1): print(f"{b}.{i} {t.get((b, i))}")
elif c == "weft":
    from weft.build import assemble
    want = {bare(x) for x in a}
    for p in sorted((REPO / "texts").glob("*/manifest.yaml")):
        if not re.search(r"^language: lat", p.read_text(), re.M): continue
        got = collections.Counter()
        for l in assemble(p.parent)["lines"]:
            for t in l["tokens"]:
                if bare(t["surface"]) in want or bare(t.get("lemma") or "").replace("j", "i") in want: got[f"{t['surface']} = {t.get('gloss')} [{t.get('lemma')} {t.get('morph')}]"] += 1
        for k, n in got.most_common(12): print(p.parent.name, k, f"x{n}")
elif c == "lib":
    from weft.build import assemble
    x = assemble(wdir(a[0])); ids = [l["id"] for l in x["lines"]]; full = lambda n: next((i for i in ids if i.split(".", 1)[1] == n), None) or sys.exit(f"{a[0]} has no line {n}: books or sections built {sorted({i.split('.')[1] for i in ids})}")
    i, j = ids.index(full(a[1])), ids.index(full(a[2] if len(a) > 2 else a[1]))
    for l in x["lines"][i:j + 1]: print(l["id"], l["text"])
    for sp in x["sense"][0]["spans"]:
        if ids.index(sp["lines"][0]) <= j and ids.index(sp["lines"][-1]) >= i: print(f"  [{sp['lines'][0]} to {sp['lines'][-1]}] {sp['text']}")
elif c == "files":
    for q in sorted(REF.iterdir()): print(q.name, q.stat().st_size)
elif c == "src":
    q = next(REF.glob(a[0] + "*")); w = int(a[2]) if len(a) > 2 else 500; n = int(a[3]) if len(a) > 3 else 4; s = q.read_text(errors="ignore")
    if q.suffix == ".xml":
        s = re.sub(r"<(?:div|milestone)\b([^>]*)>", lambda m: "[" + ".".join(re.findall(r'\bn="([^"]*)"', m.group(1)))[:40] + "]", s[s.find("<body"):]); s = re.sub(r"<[^>]+>", " ", s)
    s = " ".join(html.unescape(s).split()); h = list(re.finditer(a[1], s)); print(q.name, len(h), "matches")
    for m in h[:n]: print(">>", s[max(0, m.start() - w):m.end() + w], "\n")
