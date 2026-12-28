"""Check what has been written so far for a range of lines, or for the whole tale: annotation, notes and alignment."""
import collections

import align
import tale

if __name__ == "__main__":
    a, cfg = tale.args(__doc__, ("--lines", dict(help="only these lines, as 859-1032")),
                       ("--spread", dict(action="store_true", help="list spellings with more than one lemma, and lemmas that differ only in spelling")))
    L = tale.lines(a.dir)
    lo, hi = (int(x) for x in a.lines.split("-")) if a.lines else (L[0]["n"], L[-1]["n"])
    A, problems = tale.annotations(a.dir)
    N, more = tale.notes(a.dir)
    problems += more
    empty = [k for k, t in A.items() if lo <= int(k.split(".")[0]) <= hi and not (t["gloss"] and t["lemma"] and t["morph"])]
    if empty:
        problems.append(f"{len(empty)} words have no annotation yet: {' '.join(empty[:20])}")
    if (a.dir / "english.json").exists() and not a.lines:
        problems += align.spans(a.dir, cfg)[1]
    if a.spread:
        lemmas, near = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
        for t in A.values():
            if t["lemma"]:
                lemmas[tale.me.key(t["t"])][t["lemma"]] += 1
                near[t["lemma"].lower().replace("-", "").replace("y", "i").replace("ë", "e").rstrip("e")][t["lemma"]] += 1
        for name, table in (("ONE SPELLING, SEVERAL LEMMAS", lemmas), ("LEMMAS THAT LOOK ALIKE", near)):
            print(name, *(f"  {k}: " + ", ".join(f"{x} {c}" for x, c in v.most_common()) for k, v in sorted(table.items()) if len(v) > 1), sep="\n")
    print("\n".join(problems[:60]) or "OK")
    here = [x for x in N if lo <= x[0][0] <= hi]
    print(f"{sum(lo <= int(k.split('.')[0]) <= hi for k in A)} words, {len(here)} notes, {sum(1 for x in here if x[1]['source'])} of them with a source, {len(problems)} problems")
