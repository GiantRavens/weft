"""tr_units.py BOOK [--work W]: cut each translation's book into numbered units for the alignment, and compare it with a scan.

Two translations are known here: Mackail's prose (Project Gutenberg 22456; `BOOK FIRST` headings; the bracketed [20-53] are the
Latin lines on each printed page) and Williams' verse (Perseus eng2; each <div subtype="card"> gives the Latin line it starts from).
Writes in the book's tr/ folder:
  mackail.txt, williams.txt   the book, for reading beside the Latin
  <short>.units.txt           one unit in a row, `E12 | text`, cut at sentence ends, semicolons, colons, commas and dashes. In the verse
                              ` / ` is a line end, and a unit that starts with `/ ` begins a line. `# Latin 1.20` marks an anchor of the file:
                              a hint only, true to within a line or two
  <short>.diff.txt            every place where the file and the scan text of the printed book differ in a word (a stop set apart by
                              the scan is passed over, so compare the stops of doubtful places on the page). The scan text is read by a
                              machine: look at the page image before you change anything
A slip of the file is put right with a row in tr/<short>.fix.yaml: {line: "1.70", page: 5, old: ..., new: ..., why: ...}; `old` must stand
exactly once in the book. build_sense.py repeats the cut from the pinned file and names the fixes at the head of what it writes."""
import difflib
import xml.etree.ElementTree as ET
from llib import *

ORD = "FIRST SECOND THIRD FOURTH FIFTH SIXTH SEVENTH EIGHTH NINTH TENTH ELEVENTH TWELFTH".split()
TEI = "{http://www.tei-c.org/ns/1.0}"
TIGHT = "\ue000"
short = lambda tid: re.sub(r"\d+$", "", tid)


def raw(path, book):
    """the book as one string: paragraphs parted by a blank line, verse lines by ` / `, anchors as {1.20}"""
    if path.suffix == ".xml":
        for d in ET.parse(path).getroot().iter(f"{TEI}div"):
            if d.get("subtype") == "book" and d.get("n") == str(book):
                out = []
                for card in d.iter(f"{TEI}div"):
                    if card.get("subtype") != "card": continue
                    for i, l in enumerate(card.iter(f"{TEI}l")):
                        out.append((f"{{{book}.{card.get('n')}}}" if i == 0 else "") + " ".join("".join(l.itertext()).split()))
                return " / ".join(x for x in out if x)
    rows = path.read_text(encoding="utf-8").splitlines(); start = rows.index(f"BOOK {ORD[book - 1]}")
    end = rows.index(f"BOOK {ORD[book]}") if book < 12 else next(i for i, r in enumerate(rows) if r.strip() == "NOTES")
    paras = [" ".join(p.split()) for p in "\n".join(rows[start + 1:end]).split("\n\n")]
    paras = [p for p in paras if p and not re.fullmatch(r"[* ]+", p)][1:]            # the first is the book's title
    paras = [p.replace("_", "") for p in paras]            # the plain-text file's _marks_ for the print's italics
    return "\n\n".join(re.sub(r"\[(\d+)-\d+\]", lambda m: f"{{{book}.{m[1]}}}", p) for p in paras)


def fixed(s, path):
    rows = load(path) if path.exists() else []
    for r in rows:
        if s.count(r["old"]) != 1: sys.exit(f"{path.name}: {r['old']!r} stands {s.count(r['old'])} times")
        s = s.replace(r["old"], r["new"])
    return s, rows


def units(s):
    """a unit that ends in TIGHT is followed by the next one with no space (`fed—so long`)"""
    out = []
    for p in s.split("\n\n"):
        s2 = re.sub(r"(?<=[.!?;:,—])([”’\"')]*)\s+(?=[^\s.])|((?<=--)|(?<=—))(?=\w)", lambda m: (m[1] or "") + ("\n" if m[2] is None else TIGHT + "\n"), p); cur = ""
        for x in s2.split("\n"):
            cur = cur[:-1] + x if cur.endswith(TIGHT) else f"{cur} {x}".strip()
            if re.search(r"[A-Za-z]", re.sub(r"\{.*?\}", "", cur)): out.append(cur); cur = ""
        if cur: out[-1:] = [out[-1][:-1] + cur if out[-1].endswith(TIGHT) else out[-1] + " " + cur]
        out[-1] += "\n\n"
    # a line end belongs to the unit that begins the next line
    for i in range(len(out) - 1):
        if out[i].endswith(" /"): out[i] = out[i][:-2]; out[i + 1] = "/ " + out[i + 1]
    return out


def book_units(work, book, t):
    s, rows = fixed(raw(wdir(work) / t["file"], book), bdir(work, book) / "tr" / f"{short(t['id'])}.fix.yaml")
    return units(s), rows


joined = lambda us: "".join(u + " " for u in us).replace(TIGHT + " ", "")
clean = lambda u: re.sub(r"\{[^}]*\}", "", u)
if __name__ == "__main__":
    work, book, _ = args(); m = manifest(work); d = bdir(work, book)
    (d / "al" / "lines.txt").write_text("".join(f"{line_no(l['id'])}  {l['text']}\n" for l in gen(work, book)))
    for t in m["translations"]:
        n = short(t["id"]); us, rows = book_units(work, book, t); out = []
        for i, u in enumerate(us, start=1):
            for a in re.findall(r"\{([^}]*)\}", u): out.append(f"# Latin {a}")
            out.append(f"E{i} | {clean(u).replace(TIGHT, '').strip()}")
        (d / "tr" / f"{n}.units.txt").write_text("\n".join(out) + "\n")
        whole = joined(us); text = clean(whole)
        (d / "tr" / f"{n}.txt").write_text(re.sub(r"\s*/ ", "\n", re.sub(r"\{(\d+\.\d+)\}", r"[\1] ", whole)))
        row = next(s for s in m["sources_extra"] if s["id"].startswith(n) and s["id"].endswith("-scan"))
        P = re.sub(r"-\s*\n\s*(?=[a-z])", "", (wdir(work) / row["file"]).read_text(errors="ignore")).split(); G = [w for w in text.replace("--", " ").replace("—", " ").split() if w != "/"]
        b = lambda ws: [re.sub(r"[^a-z]", "", w.lower().replace("æ", "ae")) for w in ws]
        p, g = b(P), b(G); at = {tuple(p[i:i + 5]): i for i in range(len(p) - 1, -1, -1)}
        a = next(at[tuple(g[i:i + 5])] - i for i in range(80) if tuple(g[i:i + 5]) in at); last = {tuple(p[i:i + 5]): i for i in range(a, min(len(p), a + 2 * len(g)))}
        z = next(last[tuple(g[i:i + 5])] + len(g) - i for i in range(len(g) - 5, 0, -1) if tuple(g[i:i + 5]) in last)
        P, p = P[max(0, a):z], p[max(0, a):z]; df = []
        for op, i, j, k, l in difflib.SequenceMatcher(None, p, g, autojunk=False).get_opcodes():
            if op != "equal" and (op != "delete" or re.search("[a-z]", re.sub("digitized(by)?(google)?|google", "", "".join(p[i:j])))): df.append(f"after “{' '.join(G[max(0, k - 5):k])}” | print: {' '.join(P[i:j]) or '-'} | file: {' '.join(G[k:l]) or '-'}")
            if op == "equal": df += [f"after “{' '.join(G[max(0, y - 5):y])}” | print: {P[x]} {P[x + 1] if x + 1 < len(P) else ''} | file: {G[y]} | an apostrophe" for x, y in zip(range(i, j), range(k, l)) if re.search(r"s[’'‘]$", P[x]) and not re.search(r"s[’'‘]\W*$", G[y])]
        (d / "tr" / f"{n}.diff.txt").write_text("\n".join(df) + "\n")
        print(f"{n}: {len(us)} units, {len(G)} words; {len(rows)} fixes; {len(df)} places differ from the scan text")
