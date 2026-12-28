"""check_spec.py BOOK bNN [--work W]: mechanical check of one annotated batch (spec/bNN.txt) against the draft.

A batch that passes cannot be malformed: every line and word is there in order with the draft's own spelling,
every word has a one-word gloss, every correction has a well-formed lemma and tag and a reason, every word
whose treebank tag is empty or partial has been given one, and every note hangs on a word or line of the batch.
Last line of output: `OK ...` or `FAIL ...`. Used by the annotator, the reviewer and build_curated.py."""
import re, sys
from hlib import *

GREEK = r"\u0370-\u03ff\u1f00-\u1fff"


def parse(path):
    """-> (lines: [(line_id, [(n, surface, gloss, lemma, tag, why)])], notes: [(attach, slug, text, leans)], problems)"""
    lines, notes, bad = [], [], []
    for k, raw in enumerate(path.read_text().splitlines(), start=1):
        s = raw.rstrip()
        if not s.strip(): continue
        if s.startswith("## "):
            lines.append((s.split()[1], [])); continue
        if s.startswith("@"):
            mm = re.match(r"@\s*(\S+)\s+([a-z0-9][a-z0-9-]*)\s*\|\s*(.+)$", s)
            if not mm: bad.append(f"row {k}: note is not `@ id slug | text [|| leans on]`"); continue
            text, _, leans = mm.group(3).partition("||")
            notes.append((mm.group(1), mm.group(2), text.strip(), leans.strip())); continue
        if s.startswith("#"): continue        # a comment for the reviewer
        parts = [x.strip() for x in s.split("|")]
        head = parts[0].split()
        if len(head) != 2 or not head[0].isdigit() or not lines:
            bad.append(f"row {k}: not a token row: {s[:60]}"); continue
        if len(parts) not in (2, 5):
            bad.append(f"row {k}: a token row has 2 fields (word | gloss) or 5 (word | gloss | lemma | tag | reason)"); continue
        gl, lem, tag, why = parts[1], *(parts[2:5] if len(parts) == 5 else ("", "", ""))
        lines[-1][1].append((int(head[0]), head[1], gl, lem, tag, why))
    return lines, notes, bad


def check(work, book, batch):
    d = bdir(work, book)
    b = next(x for x in batches(work, book) if x["batch"] == batch)
    want = [ln for ln in gen(work, book) if b["first"] <= line_no(ln["id"]) <= b["last"]]
    lines, notes, bad = parse(d / "spec" / f"{batch}.txt")
    ids, ncorr = set(), 0
    if [l[0] for l in lines] != [w["id"] for w in want]:
        bad.append("the lines are not exactly the batch's lines in order")
    for (lid, toks), w in zip(lines, want):
        ids.add(lid)
        if [(n, s) for n, s, *_ in toks] != [(i, t["surface"]) for i, t in enumerate(w["tokens"], start=1)]:
            bad.append(f"{lid}: the words are not the draft's words in order"); continue
        for (n, s, gl, lem, tag, why), t in zip(toks, w["tokens"]):
            tid = f"{lid}.{n}"; ids.add(tid)
            if not gl: bad.append(f"{tid} {s}: no gloss")
            elif re.search(r"\s", gl) or re.search(f"[{GREEK}]", gl) or gl.startswith("-") or gl.endswith("-") or len(gl) > 45 or '"' in gl:
                bad.append(f"{tid} {s}: gloss {gl!r} must be one hyphen-joined English word group, at most 45 characters")
            if lem or tag or why:
                ncorr += 1
                if not why: bad.append(f"{tid} {s}: a correction needs a reason")
                if not (lem or tag): bad.append(f"{tid} {s}: a reason without a lemma or tag")
                if lem and not re.fullmatch(f"[{GREEK}]+", lem): bad.append(f"{tid} {s}: lemma {lem!r} must be Greek letters only")
                if tag and tag_ok(tag): bad.append(f"{tid} {s}: {tag_ok(tag)}")
                if lem == (t.get("lemma") or "") and (not tag or tag == t.get("morph")):
                    bad.append(f"{tid} {s}: the correction changes nothing")
            eff_lem, eff_tag = lem or t.get("lemma") or "", tag or t.get("morph") or ""
            if not eff_lem: bad.append(f"{tid} {s}: the treebank gives no lemma; supply one")
            elif re.search(f"[^{GREEK}]", eff_lem): bad.append(f"{tid} {s}: the treebank lemma {eff_lem!r} has stray characters; correct it")
            if tag_ok(eff_tag) and not (eff_tag[:1] == "p" and len(eff_tag) == 9):
                bad.append(f"{tid} {s}: the treebank tag is empty or partial ({tag_ok(eff_tag)}); supply the whole tag")
    seen = set()
    for attach, slug, text, leans in notes:
        if attach not in ids: bad.append(f"note {slug}: {attach} is not a line or word of this batch")
        if slug in seen: bad.append(f"note {slug}: slug used twice")
        seen.add(slug)
        if not 60 <= len(text) <= 1100: bad.append(f"note {slug}: {len(text)} characters; write 60 to 1100")
        if "—" in text or "–" in leans or "*" in text or "`" in text or "—" in leans: bad.append(f"note {slug}: no em dashes, asterisks or backticks")
    ntok = sum(len(t) for _, t in lines)
    return bad, ntok, ncorr, len(notes)


if __name__ == "__main__":
    work, book, rest = args(1, "bNN")
    bad, ntok, ncorr, nnotes = check(work, book, rest[0])
    for x in bad[:60]: print(x)
    if len(bad) > 60: print(f"... and {len(bad) - 60} more")
    print(f"{'FAIL ' + str(len(bad)) + ' problems' if bad else 'OK'} {rest[0]}: {ntok} words, {ncorr} corrections, {nnotes} notes")
    sys.exit(1 if bad else 0)
