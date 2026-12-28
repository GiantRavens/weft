"""lookup.py: open a source for a note. Every outside fact in a note is looked up here (or on the web) when it is written.

  lookup.py il 9.410 [416]          lines of the Iliad (the pinned edition); `od 24.15 22` the Odyssey
  lookup.py find REGEX [il|od]      every line of both poems whose text matches, without accents or capitals (final
                                    sigma is σ): counts first. For "only here", "elsewhere", "always"
  lookup.py schol 9.182 [9.183 ...] ancient scholia on lines of the Iliad (Dindorf and Maass, First1KGreek)
  lookup.py lsj WORD [WORD ...] [WIDTH]   dictionary entries (LSJ; fetch it once with `uv run weft lexica`)
Give `lsj` and `schol` a whole list in one call: each call reads the whole file, however many words it answers.
  lookup.py files                   the sources on disk, with their titles
  lookup.py src FILE REGEX [WIDTH] [N]   text of a source around a match, with the section it stands in
The poems are the pinned editions of homer-iliad and homer-odyssey. Everything else is a file you put in
<work folder>/sources/ or in the book's own src/ (README.md, step 3, says where the scholia come from)."""
import re, sys
import xml.etree.ElementTree as etree
from hlib import REPO, WORK, bare
from weft import lexica
DIRS = [d for d in (WORK / "sources", *sorted(WORK.glob("homer-*/src"))) if d.is_dir()]
IL, OD = REPO / "texts/homer-iliad/sources/perseus-grc2.xml", REPO / "texts/homer-odyssey/sources/perseus-grc2.xml"
def tags(root, name): return (e for e in root.iter() if isinstance(e.tag, str) and e.tag.rsplit("}", 1)[-1] == name)
def poem(p):
    if not p.exists(): sys.exit(f"{p.name} is missing: uv run weft acquire {p.parent.parent.name} --accept-licenses")
    o = {}
    for d in tags(etree.parse(str(p)).getroot(), "div"):
        if (d.get("subtype") or "").lower() == "book":
            for l in tags(d, "l"):
                if (l.get("n") or "").isdigit(): o.setdefault((int(d.get("n")), int(l.get("n"))), " ".join("".join(l.itertext()).split()))
    return o
def path(n):
    for d in DIRS:
        for q in (d / n, *d.glob(n + "*")):
            if q.is_file(): return q
    sys.exit(f"no source {n}; run: lookup.py files")
a = sys.argv[1:]
if not a: sys.exit(__doc__)
c = a.pop(0)
if c in ("il", "od"):
    t = poem(IL if c == "il" else OD); b, x = map(int, a[0].split(".")); y = int(a[1].split(".")[-1]) if len(a) > 1 else x
    for i in range(x, y + 1): print(f"{b}.{i} {t.get((b, i), '(no such line in the edition)')}")
elif c == "find":
    rx = bare(a[0])
    for nm, p in (("Iliad", IL), ("Odyssey", OD)):
        if len(a) > 1 and not nm.lower().startswith(a[1]): continue
        h = [(k, v) for k, v in poem(p).items() if re.search(rx, bare(v))]; print(f"{nm}: {len(h)} lines")
        for k, v in h[:40]: print(f"  {k[0]}.{k[1]} {v}")
elif c == "schol":
    want = {k: [] for k in a}
    for d in tags(etree.fromstring(path("tlg5026.tlg001.1st1K-grc1.xml").read_bytes()), "div"):
        k = (d.get("corresp") or "").split(":")[-1]
        if d.get("subtype") == "section" and k in want: want[k].append(" ".join("".join(d.itertext()).split()))
    for k, v in want.items():
        print(f"### {k}: {len(v)} sections (some notes on nearby lines stand under the line before)")
        for t in v: print("-", t)
elif c == "files":
    for d in DIRS:
        for q in sorted(d.iterdir()):
            if q.is_file():
                h = q.open(errors="ignore").read(4000); m = re.search(r"<title[^>]*>([^<]+)", h); print(f"{q.name:34} {m.group(1).strip() if m else ''}")
elif c == "lsj":
    w = int(a.pop()) if a[-1].isdigit() else 1500
    want = {lexica.bare_grc(x): (x, []) for x in a}
    for q in sorted(lexica.CACHE.glob("*.xml")) or sys.exit("fetch LSJ once: uv run weft lexica"):
        s = q.read_text(errors="ignore")
        for m in re.finditer(r'<(entryFree|div2)\b[^>]*?\bkey="([^"]*)"', s):
            k = lexica.bare_beta(re.sub(r"\d+$", "", m[2]))
            if k in want: want[k][1].append(" ".join(re.sub(r"<[^>]+>", "", s[m.start():s.find(f"</{m[1]}>", m.start())]).split()))
    for x, v in want.values():
        if not v: print("**", x, "no entry under this spelling")
        for t in v: print("**", t[:w], "\n")
elif c == "src":
    q = path(a[0]); w = int(a[2]) if len(a) > 2 else 500; n = int(a[3]) if len(a) > 3 else 4; s = q.read_text(errors="ignore")
    if q.suffix == ".xml":
        s = s[s.find("<body"):]
        s = re.sub(r"<(?:div|milestone)\b([^>]*)>", lambda m: "[" + ".".join(re.findall(r'\bn="([^"]*)"', m.group(1)))[:40] + "]", s); s = re.sub(r"<note\b.*?</note>|<[^>]+>", " ", s, flags=re.S)
    s = " ".join(s.split()); h = list(re.finditer(a[1], s)); print(q.name, len(h), "matches")
    for m in h[:n]: print(">>", s[max(0, m.start() - w):m.end() + w], "\n")
