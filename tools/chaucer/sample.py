"""Print a random sample of the finished work for someone to check against the text, who did not make it.

Kinds: words (each word of a line with its gloss, lemma, grammar), notes, align (lines and the English under them), sound.
The seed fixes the sample, so that a second reader sees the same one."""
import random

import align
import sweep
import tale
from tale import me

if __name__ == "__main__":
    a, cfg = tale.args(__doc__, ("--kind", dict(choices=["words", "notes", "align", "sound"], required=True)),
                       ("--n", dict(type=int, default=40, help="lines, notes or spans to print")),
                       ("--seed", dict(type=int, default=1)), ("--lines", dict(help="only these lines, as 859-1032")))
    L = tale.lines(a.dir)
    lo, hi = (int(x) for x in a.lines.split("-")) if a.lines else (L[0]["n"], L[-1]["n"])
    L = [l for l in L if lo <= l["n"] <= hi]
    text, pick = {l["n"]: l["t"] for l in L}, random.Random(a.seed)
    some = lambda xs: sorted(pick.sample(xs, min(a.n, len(xs))))
    if a.kind == "words":
        A = tale.annotations(a.dir)[0]
        for n in some(list(text)):
            print(f"\n{n} {text[n]}")
            for j, w in enumerate(tale.words(text[n]), 1):
                x = A[f"{n}.{j}"]
                print(f"   {n}.{j} {w} | {x['gloss']} | {x['lemma']} | {x['morph']}")
    elif a.kind == "notes":
        N = [x for x in tale.notes(a.dir)[0] if lo <= x[0][0] <= hi]
        for i in some(list(range(len(N)))):
            (n, j), x = N[i]
            print(f"\n{n}{'.' + str(j) + ' (' + tale.words(text[n])[j - 1] + ')' if j else ''} {text[n]}\n   {x['text']}\n   source: {x['source'] or '(none given)'}")
    elif a.kind == "align":
        S = [s for s in align.spans(a.dir, cfg)[0] if lo <= s[0] <= hi]
        for i in some(list(range(len(S)))):
            x, y, e = S[i]
            print(f"\n   ({text.get(x - 1, '')})", *(f"{n} {text[n]}" for n in range(x, y + 1)), f"   ({text.get(y + 1, '')})", f"   = {e or '(no English)'}", sep="\n")
    else:
        me.lexicon().update(sweep.new_entries(a.dir)[0])
        marks = tale.fixes(a.dir)[0]
        by = {l["n"]: l for l in L}
        for n in some(list(text)):
            T = tale.tokens(by[n], marks)
            S = [me.resolve(t.get("n") or t["t"], t, T[j + 1] if j + 1 < len(T) else None)[0] for j, t in enumerate(T)]
            print(f"\n{n} {text[n]}\n   {' '.join('.'.join(s) for s in S)}   [{me.scan(T)[0]}]")
