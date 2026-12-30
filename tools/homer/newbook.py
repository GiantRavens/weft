"""newbook.py BOOK [NBATCH] [--work W]: every mechanical step that starts a new book. Safe to run again.

  1. finds the book in the pinned edition: its lines, and any gap or repeat in their numbers
  2. saves a baseline of the published books (unchanged.py), then reads the manifest: the book must be named under
     `pilot: also:` and have a `pages:` row. If not, prints the rows to add and stops (manifest before pipeline)
  3. drafts the book: gen/bookNN.yaml and gen/bookNN.run.yaml
  4. cuts the translations into units (tr_units.py) and writes al/lines.txt
  5. writes worksheets and the files to annotate, with the known corrections prefilled (mkws.py); a file that is
     already there is left alone
  6. proposes the ranges for the alignment (al/ranges.txt) and lists the lines whose meter needs a ruling (metre-todo.txt)"""
import subprocess, sys, time
import xml.etree.ElementTree as ET
from hlib import *
from weft import draft, greek

t0 = time.time()
work, book, rest = args(0, "[NBATCH]")
m = manifest(work)
missing = [s["file"] for s in [m["edition"], m["treebank"], *m["translations"]] if not (wdir(work) / s["file"]).exists()]
if missing: sys.exit(f"sources missing: {missing}. Run in the repo: uv run weft acquire {work} --accept-licenses")

nums = []
for div in ET.parse(wdir(work) / m["edition"]["file"]).getroot().iter(f"{draft.TEI}div"):
    if (div.get("subtype") or "").lower() == "book" and div.get("n") == str(book):
        nums = [l.get("n") for l in div.iter(f"{draft.TEI}l")]
if not nums: sys.exit(f"book {book} is not in {m['edition']['file']}")
odd = [n for n in nums if not n.isdigit()]; ints = [int(n) for n in nums if n.isdigit()]
last = max(ints)
gaps = sorted(set(range(1, last + 1)) - set(ints)); twice = sorted({n for n in ints if ints.count(n) > 1})
print(f"{work} book {book}: {len(nums)} lines, numbered to {last}; numbers missing {gaps}, repeated {twice}, not plain numbers {odd}")
if gaps: print("  ! the edition leaves these numbers out (often lines that only ancient quotations preserve). The draft counts each as\n"
                "    line-missing-in-edition: that is expected. Say so in the manifest's comment, and see what each translation prints there")
if twice or odd: print("  ! the draft reads whole numbers and keeps one line for each: settle these against the printed page before going on")

subprocess.run([sys.executable, str(HERE / "unchanged.py"), str(book), "save", "--work", work])      # says so and leaves it when there is one
p = m["pilot"]
named = p["book"] == book or any(x["book"] == book for x in p.get("also", []))
paged = any(str(x["first"]) == str(book) for x in m.get("pages") or [])
if not (named and paged):
    also = sorted([*p.get("also", []), {"book": book, "first": 1, "last": last}] if not named else p.get("also", []), key=lambda x: x["book"])
    print("manifest.yaml must name the book before it is drafted. Set:")
    print("  pilot: {book: %d, first: %d, last: %d, also: [%s]}" % (p["book"], p["first"], p["last"], ", ".join("{book: %d, first: %d, last: %d}" % (x["book"], x["first"], x["last"]) for x in also)))
    print(f"  and under pages:, in the order of the books:\n  - {{label: \"Book {book}\", first: '{book}', last: '{book}', number: {book}}}")
    print("  and in extent: the books and the line total")
    sys.exit(1)

r = draft.run(wdir(work), book, 1, last)
print("draft:", r["counts"], "failures:", r["failures"], "shift_left:", r["shift_left"])
if r["counts"]["lines"] != len(nums): print("  ! the draft does not hold every line of the edition")
tb = {}
for w in ET.parse(wdir(work) / m["treebank"]["file"]).getroot().iter("word"):
    c = (w.get("cite") or "").rsplit(":", 1)[-1].split(".")
    if len(c) == 2 and c[0] == str(book) and c[1].isdigit(): tb.setdefault(int(c[1]), []).append(w.get("form") or "")
letters = lambda ws: len(re.sub(r"[^α-ω]", "", "".join(bare(x) for x in ws)))
short = [n for l in gen(work, book) if (n := line_no(l["id"])) and letters(t["surface"] for t in l["tokens"]) - letters(tb.get(n, [])) > 1]
if short: print(f"  ! the treebank lacks words of lines {short}. If the parses after one of them stand off by a word or more (many\n"
                "    form-mismatch and tb-line-borrow), name that line under treebank: incomplete: in the manifest and run this again")
bad = ["source-hash-drift"] if r["failures"].get("source-hash-drift") else []
if r["failures"].get("line-missing-in-edition", 0) != len(gaps): bad.append("line-missing-in-edition")
if bad: sys.exit(f"stop: {bad}")

d = bdir(work, book); lines = gen(work, book)
(d / "al" / "lines.txt").write_text("".join(f"{line_no(l['id'])}  {l['text']}\n" for l in lines))
q = quantities(work); todo = []
for l in lines:
    mt, fl = greek.scan_hexameter(l["text"].split(), q)[:2]
    todo += [f"{line_no(l['id'])}: {l['text']}  | {c} {s}" for c, s in greek.scan_hexameter(l["text"].split(), q, detail=True)[1] if c in ("metre-ambiguous", "metre-no-fit")]
    own = "" if l.get("metre") in (None, mt) else f"; the draft, which has the lengths by lemma too, reads {l['metre']}"
    todo += [f"{line_no(l['id'])}: {l['text']}  | synizesis-assumed {s}: scanner has {mt}{own}" for c, s in fl if c == "metre-synizesis-assumed"]
(d / "metre-todo.txt").write_text("\n".join(todo) + "\n")
print(f"meter: {len(todo)} lines to look at, listed in metre-todo.txt; rule on them in metre.yaml")
for cmd in (["tr_units.py", str(book)], ["mkws.py", str(book), *rest]):
    subprocess.run([sys.executable, str(HERE / cmd[0]), *cmd[1:], "--work", work], check=True)

# three ranges for the aligners, cut at sentence ends
cuts, size = [], len(lines) / 3
for k in (1, 2):
    w = round(k * size)
    cuts.append(min((j for j in range(w - 15, w + 15) if lines[j - 1]["text"].rstrip()[-1:] in ".;"), key=lambda j: abs(j - w), default=w))
b = [0, *cuts, len(lines)]
rng = [f"{line_no(lines[b[i]]['id'])}-{line_no(lines[b[i + 1] - 1]['id'])}" for i in range(3)]
(d / "al" / "ranges.txt").write_text("\n".join(rng) + "\n")
print("alignment ranges:", rng, f"\nfolder: {d}\n{time.time() - t0:.0f} s")
