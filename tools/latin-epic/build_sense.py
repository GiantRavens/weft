"""build_sense.py BOOK [--check] [--work W]: turn the alignments into sense/<translation>-bookNN.yaml.

Reads al/<short>.*.txt (rows `FIRST-LAST = Ea-Eb`: these Latin lines are rendered by these units of tr/<short>.units.txt), and checks
that the spans cover every line once and in order, use every unit once and in order, and that nothing of the translation is lost.
--check writes nothing. The first book's file is sense/<translation>.yaml, as in the library's other works; later books have the number."""
from llib import *
from tr_units import book_units, TIGHT, clean, joined, short

only = "--check" in sys.argv
if only: sys.argv.remove("--check")
work, book, _ = args(); m = manifest(work); pre = m["prefix"]; d = bdir(work, book); by = {} if only else credit(d)
nums = [line_no(l["id"]) for l in gen(work, book)]; nxt = dict(zip(nums, nums[1:] + [None])); ok = True
for t in m["translations"]:
    n = short(t["id"]); us, fixes = book_units(work, book, t); units = {i: clean(u) for i, u in enumerate(us, start=1)}; spans, bad = [], []
    files = sorted((d / "al").glob(f"{n}.*.txt"))
    for f in files:
        for row in f.read_text().splitlines():
            row = row.split("#")[0].strip()
            if not row: continue
            mm = re.fullmatch(r"(\d+)(?:-(\d+))?\s*=\s*E(\d+)(?:-E?(\d+))?", row)
            if not mm: bad.append(f"{f.name}: cannot read {row!r}"); continue
            spans.append((int(mm[1]), int(mm[2] or mm[1]), int(mm[3]), int(mm[4] or mm[3]), f.name))
    nl, nu = nums[0], 1
    for a, b, x, y, fn in spans:
        if a != nl or b < a or b not in nxt: bad.append(f"{fn}: lines {a}-{b}: expected to start at line {nl}")
        if x != nu or y < x or y > len(units): bad.append(f"{fn}: lines {a}-{b}: units E{x}-E{y}: expected to start at E{nu}")
        nl, nu = nxt.get(b, b + 1), y + 1
    if nl is not None: bad.append(f"spans stop before line {nl}; the book ends at {nums[-1]}")
    if nu != len(units) + 1: bad.append(f"spans end at unit E{nu - 1}, the translation has E{len(units)}")
    big = [f"{a}-{b}" for a, b, *_ in spans if b - a + 1 > 6]
    print(f"{t['id']}: {len(spans)} spans from {len(files)} file(s); over 6 lines: {big}; {'FAIL' if bad else 'OK'}")
    for x in bad[:20]: print("  ", x)
    ok = ok and not bad
    if bad or only: continue
    out = [f"# {t['translator']} ({t['year']}), book {book}, from the pinned file {t['file']}, whole and in its order. {len(spans)} spans.",
           f"# {by['alignment']}"]
    if fixes: out += ["# Slips of the file put right from the printed book:"] + [f"#   {r['line']} (p. {r['page']}): {r['old']!r} is {r['new']!r}" for r in fixes]
    out += [f"translation: {t['id']}", f"aligned_by: {quote(by['alignment_short'])}", "spans:"]
    for a, b, x, y, _ in spans:
        s = joined(units[k] for k in range(x, y + 1)).replace(TIGHT, "").strip()
        s = re.sub(r"\s*\n\n\s*", "\n\n", s); s = "\n".join(" ".join(z.split()) for z in re.sub(r"(^|\s*)/ ", "\n", s).strip().split("\n"))
        out += [f"  - lines: [{pre}.{book}.{a}, {pre}.{book}.{b}]", "    text: |-"] + [f"      {z}" if z else "" for z in s.split("\n")]
    p = wdir(work) / "sense" / (f"{t['id']}.yaml" if book == m["pilot"]["book"] else f"{t['id']}-book{book:02d}.yaml"); p.parent.mkdir(exist_ok=True); p.write_text("\n".join(out) + "\n", encoding="utf-8")
    w = lambda s: re.findall(r"\w+", s); assert w(" ".join(x["text"] for x in load(p)["spans"])) == w(joined(units.values())), "words lost"
sys.exit(0 if ok else 1)
