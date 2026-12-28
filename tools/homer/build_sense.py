"""build_sense.py BOOK [--check] [--work W]: turn the alignments into sense/<translation>-bookNN.yaml.

Reads the book's al/<short>.*.txt (rows `FIRST-LAST = Ea-Eb`: these Greek lines are rendered by these
units of tr/<short>.units.txt), and checks that the spans cover every line of the book once and in order, use
every unit once and in order, and that each span's text stands verbatim in the pinned translation file
(white space aside, footnote marks removed, and the passages of tr/<short>.restore.yaml put back). With --check it
writes nothing. Each book has its own file, and the build reads them as one alignment."""
import re, sys
import yaml
from hlib import *
from tr_units import SHORT, ROMAN, book_paras, restored

check_only = "--check" in sys.argv
if check_only: sys.argv.remove("--check")
work, book, _ = args()
m = manifest(work); pre = m["prefix"]; d = bdir(work, book)
nums = [line_no(l["id"]) for l in gen(work, book)]; nxt = dict(zip(nums, nums[1:] + [None]))   # an edition may skip numbers
ok = True; who = {} if check_only else credit(d)
for t in m["translations"]:
    short = SHORT.get(t["id"], t["id"])
    units = {}
    for row in (d / "tr" / f"{short}.units.txt").read_text().splitlines():
        k, _, text = row.partition(" | "); units[int(k[1:])] = text
    spans, bad = [], []
    files = sorted((d / "al").glob(f"{short}.*.txt"))
    for f in files:
        for row in f.read_text().splitlines():
            row = row.split("#")[0].strip()
            if not row: continue
            mm = re.fullmatch(r"(\d+)(?:-(\d+))?\s*=\s*E(\d+)(?:-E?(\d+))?", row)
            if not mm: bad.append(f"{f.name}: cannot read {row!r}"); continue
            a, b, x, y = int(mm[1]), int(mm[2] or mm[1]), int(mm[3]), int(mm[4] or mm[3])
            spans.append((a, b, x, y, f.name))
    nl, nu = nums[0], 1
    for a, b, x, y, fn in spans:
        if a != nl or b < a: bad.append(f"{fn}: lines {a}-{b}: expected to start at line {nl}")
        if x != nu or y < x: bad.append(f"{fn}: lines {a}-{b}: units E{x}-E{y}: expected to start at E{nu}")
        if a not in nxt or b not in nxt: bad.append(f"{fn}: lines {a}-{b}: a number the edition does not have")
        nl, nu = nxt.get(b, b + 1), y + 1
    if nl is not None: bad.append(f"spans stop before line {nl}; the book ends at {nums[-1]}")
    if nu != len(units) + 1: bad.append(f"spans end at unit E{nu - 1}, the translation has E{len(units)}")
    paras, rows = restored(book_paras(wdir(work) / t["file"], book)[0], d / "tr" / f"{short}.restore.yaml")
    src = " ".join(" ".join(paras).split())
    out = []
    for a, b, x, y, fn in spans:
        if any(k not in units for k in range(x, y + 1)): continue
        text = " ".join(" ".join(units[k] for k in range(x, y + 1)).split())
        if text not in src: bad.append(f"lines {a}-{b}: text not verbatim in {t['file']}: {text[:50]}")
        out.append({"lines": [f"{pre}.{book}.{a}", f"{pre}.{book}.{b}"], "text": text})
    sizes = [b - a + 1 for a, b, *_ in spans]
    print(f"{t['id']}: {len(spans)} spans from {len(files)} file(s); longest {max(sizes, default=0)} lines; "
          f"over 6 lines: {[f'{a}-{b}' for a, b, *_ in spans if b - a + 1 > 6]}; {'FAIL' if bad else 'OK'}")
    for x in bad[:30]: print("  ", x)
    ok = ok and not bad
    if bad or check_only: continue
    left = (d / "tr" / f"{short}.left-out.txt").read_text().splitlines()
    nfoot = sum(1 for r in left if r.startswith("footnote:"))
    head = (f"# {t['translator']} ({t['year']}), book {ROMAN[book]}, verbatim from the pinned file {t['file']}.\n"
            f"# {len(spans)} spans, by sentence, or by clause where a clause boundary of the English falls on a Greek line boundary.\n"
            f"# Left out: the argument printed under the book's heading" + (f", the footnote marks and the {nfoot} footnotes" if nfoot else "") + ".\n"
            f"# {who['aligned']}\n"
            f"# A script checks that the spans cover every line once and that each text stands in the pinned file{', as corrected below' if rows else ''}.\n")
    if rows: head += "# The pinned file lacks words that the printed book has. Put back from the page (the scan is named under sources_extra\n# in manifest.yaml), by Greek line and printed page:\n" + \
        "".join(f"#   {r['lines']} (p. {r['page']}): {r['why']}\n" for r in rows)
    body = yaml.dump({"translation": t["id"], "aligned_by": f"{who['aligned'].rstrip('.')} (book {book})", "spans": out},
                     allow_unicode=True, sort_keys=False, width=100)
    (wdir(work) / "sense" / f"{t['id']}-book{book:02d}.yaml").write_text(head + body)
    print(f"   wrote sense/{t['id']}-book{book:02d}.yaml")
sys.exit(0 if ok else 1)
