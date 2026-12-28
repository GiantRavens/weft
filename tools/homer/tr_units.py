"""tr_units.py BOOK [--work W]: cut each pinned prose translation's book into numbered units for alignment.

For every translation in the manifest (a Project Gutenberg text with `BOOK <roman>.` headings) writes, under
the book's tr/ folder:
  <short>.txt        the book as running paragraphs (for the annotators to read)
  <short>.units.txt  one unit per row, `E12 | text`, cut at sentence ends, semicolons, colons and commas
  <short>.left-out.txt  what was left out: the argument under the heading, footnote marks and footnotes, and in the last
                     book whatever is printed after the end of the poem
The units joined by spaces are the book verbatim, less what is listed as left out; build_sense.py checks
every span against the pinned file again.

An electronic text can lack passages that the printed book has. If tr/<short>.restore.yaml exists, it is applied first:
a list of {lines: "306-351", page: 323, old: ..., new: ..., why: ...}, where `old` stands exactly once in the book and
`new`, read from the printed page, takes its place."""
import re
from hlib import *

ROMAN = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI",
         "XVII", "XVIII", "XIX", "XX", "XXI", "XXII", "XXIII", "XXIV"]
SHORT = {"butler1898": "butler", "lang-leaf-myers1883": "lang", "butler1900": "butler", "butcher-lang1879": "lang"}

# a footnote mark: stars after a word, a number in brackets, or (Butler's Odyssey) a bare number after a word or its stop,
# once with a space before it (21.145) and once with a dash behind it (21.416)
MARK = r"(?<=[\w.,;:!?”’])\*+|\[\d+\]|\{\d+\}|(?<=[A-Za-z.,;:!?”’])\s?\d{1,3}(?=\s|—|$)"


def book_paras(path, book):
    """(paragraphs of the book's text, things left out)"""
    rows = path.read_text(encoding="utf-8").splitlines()
    heads = [i for i, r in enumerate(rows) if re.fullmatch(r"BOOK [IVXL]+\.?", r.strip()) and not r.startswith(" ")]
    start = next(i for i in heads if rows[i].strip().rstrip(".") == f"BOOK {ROMAN[book]}")
    later = [i for i in heads if i > start]
    end = later[0] if later else next(i for i, r in enumerate(rows) if r.startswith("*** END OF"))
    after = 0
    if not later:                                                  # the last book: what follows three empty rows is the translator's notes or closing verses
        text = [i for i in range(start + 1, end) if rows[i].strip()]
        cut = next((j for i, j in zip(text, text[1:]) if i > start + 20 and j - i > 3), None)
        if cut: after, end = sum(1 for i in text if i >= cut), cut
    paras, cur = [], []
    for r in rows[start + 1:end] + [""]:
        if r.strip(): cur.append(r.strip())
        elif cur: paras.append(" ".join(cur)); cur = []
    left = []
    left.append("argument: " + paras.pop(0))                       # the summary printed under the heading
    body = []
    for p in paras:
        if re.match(r"\*+ ", p) or re.match(r"\[\d+\]|\{\d+\}", p) or re.fullmatch(r"(FOOTNOTES?:?|THE END\.?)", p):   # a footnote, set between paragraphs
            left.append("footnote: " + p); continue
        marks = re.findall(MARK, p)
        if marks:
            left.append(f"{len(marks)} footnote mark(s) in: " + p[:60])
            p = re.sub(MARK, "", p)
        body.append(p)
    if after: left.append(f"after the end of the poem: {after} printed rows, from: " + rows[end].strip())
    return body, left


def restored(paras, path):
    """the paragraphs with the printed book's missing passages put back, and the rows that did it"""
    if not path.exists(): return paras, []
    rows, text = load(path), "\n".join(paras)
    for r in rows:
        old = r"\s+".join(re.escape(w) for w in r["old"].split())
        if len(re.findall(old, text)) != 1: sys.exit(f"{path.name}, lines {r['lines']}: `old` must stand exactly once in the book: {r['old'][:60]}")
        text = re.sub(old, lambda m: r["new"].strip(), text)
    return [p for p in text.split("\n") if p.strip()], rows


def units(paras):
    out = []
    for p in paras:
        # cut after . ! ? ; : , (with any closing quote) when a space follows
        parts = re.split(r"(?<=[.!?;:,])(?<![A-Z]\.)(?=[”’\"')\]]*\s)", p)
        cur = ""
        for part in parts:
            # closing quotes belong to the unit they close
            mm = re.match(r"([”’\"')\]]*)\s*(.*)$", part, flags=re.S)
            if cur and mm.group(1): cur += mm.group(1); part = mm.group(2)
            if cur and len(cur.split()) >= 3: out.append(cur.strip()); cur = ""
            cur = (cur + " " + part.strip()).strip()
        if cur: out.append(cur.strip())
    return [u for u in out if u]


if __name__ == "__main__":
    work, book, _ = args()
    m = manifest(work); d = bdir(work, book) / "tr"
    for t in m["translations"]:
        short = SHORT.get(t["id"], t["id"])
        paras, left = book_paras(wdir(work) / t["file"], book)
        paras, rows = restored(paras, d / f"{short}.restore.yaml")
        us = units(paras)
        assert " ".join(" ".join(us).split()) == " ".join(" ".join(paras).split()), "units do not rejoin to the book"
        (d / f"{short}.txt").write_text("\n\n".join(paras) + "\n")
        (d / f"{short}.units.txt").write_text("".join(f"E{i} | {u}\n" for i, u in enumerate(us, start=1)))
        (d / f"{short}.left-out.txt").write_text("\n".join(left) + "\n")
        print(f"{t['id']}: {len(paras)} paragraphs, {len(us)} units, {sum(len(u.split()) for u in us)} words; left out {len(left)}; restored from the print {len(rows)}")
