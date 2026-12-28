"""The words of the tale against the shared lexicon (pipeline/weft/data/enm_lexicon.yaml).

  (no option)     lists every spelling the lexicon lacks, in lex/missing.txt: its first line, how often it occurs, and the
                  sound of known spellings that differ only as Middle English spellings do (y for i, a final -e, a double
                  letter). A new spelling of a known word takes the known word's sound.
  --homographs    lists each spelling that is two words, or that an earlier work sounded in two ways, with the lines here
                  where it stands. One entry cannot be right for both: the rarer word gets its sound in the edition.
  --add           adds lex/new*.txt (spelling, tab, sound) to the lexicon, in order. A third column, after another tab, becomes
                  a comment on the entry: a dialect form, for instance. It adds and never changes: a spelling that is there
                  already with the same sound is passed over, and with another sound it is refused.
"""
import collections
import json
import re
from pathlib import Path

import yaml

import tale
from tale import me


def loose(k: str) -> str:
    """A spelling with the differences that carry no sound taken out."""
    k = k.replace("-", "").replace("ë", "e").replace("y", "i").replace("sch", "sh").replace("ou", "u").replace("ow", "u")
    k = re.sub(r"(.)\1", r"\1", k)
    return re.sub(r"(?<=..)e(?=s$|$)", "", k)


def new_entries(d: Path) -> tuple[dict, dict, list[str]]:
    """({spelling: sound}, {spelling: comment}, problems)"""
    out, why, problems = {}, {}, []
    for f in sorted((d / "lex").glob("new*.txt")):
        for k, ln in tale.rows(f):
            p = re.split(r"\t|\s{2,}", ln)
            if len(p) < 2:
                problems.append(f"{f.name}:{k}: need spelling, tab, sound: {ln!r}")
                continue
            problems += [f"{f.name}:{k}: {p[0]} = {p[1]}: {x}" for x in me.entry_problems(p[1])]
            if out.get(p[0], p[1]) != p[1]:
                problems.append(f"{f.name}:{k}: {p[0]} given twice, as {out[p[0]]} and {p[1]}")
            out[p[0]] = p[1]
            if len(p) > 2:
                why[p[0]] = p[2]
    return out, why, problems


if __name__ == "__main__":
    a, cfg = tale.args(__doc__, ("--homographs", dict(action="store_true")), ("--add", dict(action="store_true")))
    L, lex = tale.lines(a.dir), me.lexicon()
    where = collections.defaultdict(list)
    for l in L:
        for j, w in enumerate(tale.words(l["t"]), 1):
            where[me.key(w)].append((l["n"], j))
    text = {l["n"]: l["t"] for l in L}
    new, why, problems = new_entries(a.dir)
    print("\n".join(problems), end="\n" if problems else "")
    if a.add:
        clash = [k for k in new if lex.get(k, new[k]) != new[k]]
        if problems or clash:
            raise SystemExit(f"nothing added; in the lexicon with another sound: {clash}")
        new = {k: v for k, v in new.items() if k not in lex}
        src = me.LEXICON_PATH.read_text(encoding="utf-8")
        head = src[:re.search(r'^"', src, re.M).start()]
        rows = [r for r in src[len(head):].split("\n") if r.strip()]
        rows += [f"{json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}" + (f"   # {why[k]}" if k in why else "") for k, v in new.items()]
        me.LEXICON_PATH.write_text(head + "\n".join(sorted(rows, key=lambda r: json.loads(r[:r.index('": ') + 1]))) + "\n", encoding="utf-8")
        print(f"added {len(new)}; the lexicon has {len(rows)} spellings")
    elif a.homographs:
        said, meant = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
        for f in (tale.REPO / "texts").glob("*/edition.yaml"):
            s = f.read_text(encoding="utf-8")
            if "weft.middleenglish" in s and f.parent.name != cfg["work"]:
                for sec in yaml.safe_load(s)["sections"]:
                    for l in sec["lines"]:
                        for t in l["tokens"]:
                            if str(t.get("n", "")).startswith("/"):
                                said[me.key(t["t"])][t["n"]] += 1
        ann = tale.annotations(a.dir)[0] if (a.dir / "proposals.json").exists() else {}
        marks = tale.fixes(a.dir)[0]
        for k, places in where.items():
            for n, j in places:
                meant[k][(ann.get(f"{n}.{j}") or {}).get("lemma")] += 1
        for k in sorted(where):
            if len(meant[k]) > 1 or k in said:
                print(f"\n{k}  lexicon {lex.get(k) or new.get(k)}  elsewhere {dict(said[k]) or '-'}")
                for n, j in where[k]:
                    t = ann.get(f"{n}.{j}") or {}
                    print(f"   {n}.{j} {t.get('lemma')} '{t.get('gloss')}' {marks.get(f'{n}.{j}', {}).get('n', '')}  {text[n]}")
    else:
        near = collections.defaultdict(list)
        for k in lex:
            near[loose(k)].append(k)
        miss = [k for k in where if k not in lex and k not in new]
        (a.dir / "lex").mkdir(exist_ok=True)
        with open(a.dir / "lex" / "missing.txt", "w", encoding="utf-8") as f:
            for k in sorted(miss, key=lambda k: where[k][0]):
                n = where[k][0][0]
                f.write(f"{k}\t{len(where[k])}\t{n} {text[n]}\t{'; '.join(f'{x} {lex[x]}' for x in near[loose(k)][:4])}\n")
        print(f"{len(where)} spellings; {len(miss)} not in the lexicon, written to lex/missing.txt; {len(new)} in lex/new*.txt")
