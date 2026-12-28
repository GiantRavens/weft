"""rows.py BOOK WORD [WORD...] [--work W]: every word of the annotated book whose form or lemma is one of the WORDs, with its line."""
from llib import *
from check_spec import parse
work, book, words = args(1, "WORD..."); want = {bare(w) for w in words}
for b in batches(work, book):
    for lid, text, toks in parse(bdir(work, book) / "spec" / f"{b['batch']}.txt")[0]:
        for n, s, q, gl, lem, tag, why in toks:
            if bare(s) in want or bare(lem) in want: print(f"{lid}.{n} {s} | {q} | {gl} | {lem} {tag} | {why} | {text}")
