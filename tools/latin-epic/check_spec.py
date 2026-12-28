"""check_spec.py BOOK bNN [--work W]: mechanical check of one annotated batch (spec/bNN.txt) against the draft.

A batch that passes cannot be malformed: every line and word is there in order, every word has a one-word gloss, a
dictionary lemma, a whole tag and its vowel lengths, every change to the treebank's reading has a reason, and every line
scans with those lengths. A line that needs a licence (a lengthened ending, hiatus, a shortened vowel) is a problem until a
row `~ LINE reason` under it says why it is right. Last line of output: `OK ...` or `FAIL ...`."""
import re, sys
from llib import *
from mkws import tidy, bad as unquiet

ALPHA = r"A-Za-z"
FORM = re.compile(r"[a-z+\u0304\u0308\u0361]+")


def plain(q):
    """the letters as the text has them: without marks, the doubled c of hocc and hicc, a doubled j, or the j that is said and not written in objiciunt"""
    return re.sub(r"(?<=[bdns])ji(?=[ce])", "i", re.sub(r"^(hoc|hic)c$", r"\1", bare(q).replace("+", "").replace("jj", "j"))).replace("j", "i").replace("v", "u")


def parse(path):
    """-> (lines: [(line_id, text, [(n, surface, lengths, gloss, lemma, tag, why)])], licences {line_id: reason}, problems)"""
    lines, lic, bad = [], {}, []
    for k, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        s = raw.rstrip()
        if not s.strip() or s.startswith("#") and not s.startswith("## "): continue
        if s.startswith("## "):
            a = s.split(None, 2); lines.append((a[1], a[2] if len(a) > 2 else "", [])); continue
        if s.startswith("~"):
            a = s[1:].split(None, 1)
            if len(a) != 2 or not lines or a[0] not in (lines[-1][0], lines[-1][0].split(".", 1)[1]): bad.append(f"row {k}: write `~ {lines[-1][0] if lines else 'LINE'} reason`")
            else: lic[lines[-1][0]] = a[1].strip()
            continue
        p = [nfc(x.strip()) for x in s.split("|")]
        head = p[0].split()
        if len(head) != 2 or not head[0].isdigit() or not lines or len(p) not in (5, 6):
            bad.append(f"row {k}: a word row is `N word | lengths | gloss | lemma | tag | reason`: {s[:70]}"); continue
        lines[-1][2].append((int(head[0]), head[1], *p[1:5], p[5] if len(p) == 6 else ""))
    return lines, lic, bad


def check(work, book, batch):
    d = bdir(work, book); m = manifest(work)
    b = next(x for x in batches(work, book) if x["batch"] == batch)
    want = [ln for ln in gen(work, book) if b["first"] <= line_no(ln["id"]) <= b["last"]]
    lines, lic, bad = parse(d / "spec" / f"{batch}.txt"); ncorr = nlic = 0
    if [l[0] for l in lines] != [w["id"] for w in want]: bad.append("the lines are not exactly the batch's lines in order")
    for (lid, _, toks), w in zip(lines, want):
        if [(r[0], r[1]) for r in toks] != [(i, nfc(t["surface"])) for i, t in enumerate(w["tokens"], start=1)]:
            bad.append(f"{lid}: the words are not the draft's words in order"); continue
        for (n, s, q, gl, lem, tag, why), t in zip(toks, w["tokens"]):
            tid = f"{lid}.{n} {s}"
            if not gl: bad.append(f"{tid}: no gloss")
            elif re.search(r"[^A-Za-z'’\-éëïö]", gl) or gl.startswith("-") or gl.endswith("-") or len(gl) > 40: bad.append(f"{tid}: gloss {gl!r} must be one hyphen-joined English word group, at most 40 letters")
            if not re.fullmatch(r"[A-Za-z]+", lem): bad.append(f"{tid}: lemma {lem!r} must be letters only (a dictionary headword, no marks)")
            if "j" in lem.lower(): bad.append(f"{tid}: lemma {lem!r}: write i, not j")
            if tag_ok(tag): bad.append(f"{tid}: {tag_ok(tag)}")
            if not FORM.fullmatch(unicodedata.normalize("NFD", q)) or plain(q) != bare(s).replace("v", "u").replace("j", "i"):
                bad.append(f"{tid}: lengths {q!r} do not spell the word")
            t0 = tidy(t); t0 = (t0[0].rstrip("?"), t0[1])
            if (lem.lower(), tag) != (t0[0].lower(), t0[1]) and not tag_ok(t0[1]) and t0[0]:
                ncorr += 1
                if not why: bad.append(f"{tid}: you changed the treebank's {t0[0]} {t0[1]} to {lem} {tag}: say why in the last field")
        if not toks: continue
        mt, fl = scan(w["text"], [(r[1], r[2], r[4], r[5]) for r in toks], lid=lid.split(".", 1)[1], man=m); fl = unquiet(fl)
        if mt is None: bad.append(f"{lid}: does not scan as a hexameter with these lengths")
        elif fl and lid not in lic: bad.append(f"{lid}: scans as {mt} only with a licence: " + "; ".join(f"{a.removeprefix('metre-')} {c}" for a, c in fl))
        elif fl: nlic += 1
        elif lid in lic: bad.append(f"{lid}: scans with no licence, so its ~ row has nothing to explain: delete it")
    return bad, sum(len(t) for *_, t in lines), ncorr, nlic


if __name__ == "__main__":
    work, book, rest = args(1, "bNN")
    bad, ntok, ncorr, nlic = check(work, book, rest[0])
    for x in bad[:60]: print(x)
    if len(bad) > 60: print(f"... and {len(bad) - 60} more")
    print(f"{'FAIL ' + str(len(bad)) + ' problems' if bad else 'OK'} {rest[0]}: {ntok} words, {ncorr} corrections to the treebank, {nlic} lines with a licence")
    sys.exit(1 if bad else 0)
