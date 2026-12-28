"""stops.py BOOK [--work W]: where a translation has the same word as the scan of its printed book, but another stop after it or a small letter
after a full stop. Run `tr_units.py` first. Scans drop many stops, so each row is a place to look at on the page, not an error."""
from llib import *
import difflib
from tr_units import short
work, book, _ = args(); m = manifest(work)
key = lambda w: re.sub(r"[^a-z]", "", w.lower().replace("æ", "ae")); stop = lambda w: "".join(c for c in w if c in ",;:.!?—")
for t in m["translations"]:
    n = short(t["id"]); row = next(s for s in m["sources_extra"] if s["id"].startswith(n) and s["id"].endswith("-scan"))
    G = re.sub(r"\[\d+\.\d+\] ", "", (bdir(work, book) / "tr" / f"{n}.txt").read_text()).replace("—", " — ").split()
    P = re.sub(r"-\s*\n\s*(?=[a-z])", "", (wdir(work) / row["file"]).read_text(errors="ignore")).replace("—", " — ").split()
    g, p = [key(w) for w in G], [key(w) for w in P]; at = {tuple(p[i:i + 5]): i for i in range(len(p) - 1, -1, -1)}
    a = next(at[tuple(g[i:i + 5])] - i for i in range(80) if tuple(g[i:i + 5]) in at); P, p = P[max(0, a):a + len(g) + 900], p[max(0, a):a + len(g) + 900]; k = 0
    print(f"== {n}")
    for op, i, j, x, y in difflib.SequenceMatcher(None, p, g, autojunk=False).get_opcodes():
        for q, r in zip(range(i, j), range(x, y)) if op == "equal" else ():
            s, f = (stop(W[z]) + (stop(W[z + 1]) if z + 1 < len(W) and not w[z + 1] else "") for W, w, z in ((P, p, q), (G, g, r)))
            low = re.sub(r"[^A-Za-z]", "", P[q])[:1].isupper() and re.sub(r"[^A-Za-z]", "", G[r])[:1].islower() and G[r - 1][-1] in ".!?"   # the book begins every verse with a capital, the file does not
            if g[r] and (s != f or low): k += 1; print(f"  {' '.join(G[max(0, r - 4):r + 3])} | print: {P[q]} {s} | file: {G[r]} {f}")
    print(f"   {k} places")
