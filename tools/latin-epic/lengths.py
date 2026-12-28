"""lengths.py: propose the long vowels of a form, from the library's tables, Lewis and Short and the word's grammar.

Latin spelling does not show which vowels are long, and the sound row, the stress and the meter all need them. This
script only proposes; the annotator confirms every form and the scan of its line tests it. The marks are written as in
the library's tables: a macron on a long vowel, j for the i of iam inside a word (conjunx), jj where one i between two
vowels makes the first syllable heavy (Trojjae, cujjus), v for a u sounded as w (svādet), + before an enclitic (prīmā+que).

  lengths.py test WORK     how often the proposal agrees with a published work's own table"""
from __future__ import annotations
import functools, re, sys
from llib import *
from weft import latin

LONG = {"a": "ā", "e": "ē", "i": "ī", "o": "ō", "u": "ū", "y": "ȳ"}
SHORT_O = {"ego", "modo", "duo", "quomodo", "cito", "immo"}
SHORT_FINAL = {"mihi", "tibi", "sibi", "ubi", "ibi", "nisi", "quasi", "ita", "quia", "bene", "male", "saepe", "ante", "inde", "unde", "nempe", "quoque", "ne", "ve", "que", "ipse", "ille", "iste"}


def ending(h: str, lemma: str, tag: str) -> str:
    """the form with the vowel of its ending marked by its grammar (the rest untouched)"""
    pos, num, tense, mood, voice, gen, case, deg = tag[0], tag[2], tag[3], tag[4], tag[5], tag[6], tag[7], tag[8]
    decl = pos in "nap" or (pos == "v" and mood in "pgu")
    greek = lemma[:1].isupper() or lemma.endswith(("e", "on", "os"))
    def cut(k, v): return h[:-k] + v
    if h in SHORT_FINAL or len(h) < 2: return h
    if decl:
        if num == "p" and case == "g":
            for a, b in (("arum", "ārum"), ("orum", "ōrum"), ("erum", "ērum" if lemma in ("res", "dies", "species") else "erum")):
                if h.endswith(a) and not (a == "orum" and lemma.endswith(("us", "or", "os")) and gen == "n" and not lemma.endswith("um") and pos == "n"): return cut(4, b)
        if num == "p" and case in "db" and h.endswith("is"): return cut(2, "īs")
        if num == "p" and case in "db" and h.endswith("ebus") and lemma in ("res", "dies"): return cut(4, "ēbus")
        if num == "p" and case in "nav":
            if h.endswith("es"): return h if greek and lemma[:1].isupper() and case == "n" and h[:-2] + "s" != lemma.lower() and h in ("troes", "arcades", "phryges", "oreades", "hyades") else cut(2, "ēs")
            if h.endswith("as"): return cut(2, "ās") if h != "troas" else h
            if h.endswith("os"): return cut(2, "ōs")
            if h.endswith("is"): return cut(2, "īs")
            if h.endswith("us"): return cut(2, "ūs")
            if h.endswith("i"): return cut(1, "ī")
            if h.endswith("u"): return cut(1, "ū")
        if num == "s":
            if case == "b":
                for v in "aiou":
                    if h.endswith(v): return cut(1, LONG[v])
                if h.endswith("e") and (lemma.endswith(("ies", "res", "fides", "spes")) or lemma.lower().endswith("e")): return cut(1, "ē")
            if case in "dg" and h.endswith("i"): return cut(1, "ī")
            if case == "d" and h.endswith(("o", "u")): return cut(1, LONG[h[-1]])
            if case == "g" and h.endswith("us") and pos == "n" and lemma.endswith("us"): return cut(2, "ūs")
            if case == "g" and h.endswith("ius"): return cut(3, "īus")
            if case in "nv" and h.endswith("o"): return cut(1, "ō")
            if case in "nv" and h.endswith("as") and (lemma.lower() == h): return cut(2, "ās")
            if case in "nv" and h.endswith("es") and lemma.lower() == h and h.endswith(("ies", "bes", "des", "les", "ates", "ses")) and lemma not in ("miles", "eques", "pedes", "dives", "hospes", "ales"): return cut(2, "ēs")
            if case in "nv" and h.endswith("e") and lemma[:1].isupper(): return cut(1, "ē")
            if case == "a" and h.endswith("en") and lemma[:1].isupper(): return cut(2, "ēn")
            if case == "a" and h.endswith("an") and lemma[:1].isupper(): return cut(2, "ān")
    elif pos == "v":
        if mood in "is":
            if h.endswith("o"): return cut(1, "ō")
            if h.endswith("i"): return cut(1, "ī")
            if h.endswith("erunt") and tense == "r": return cut(5, "ērunt")
            if h.endswith("ere") and tense == "r": return cut(3, "ēre")
            if h.endswith(("as", "es")) : return cut(2, {"as": "ās", "es": "ēs"}[h[-2:]]) if lemma not in ("sum",) and not lemma.endswith("sum") else h
            if h.endswith("is") and mood == "s" and lemma in ("sum", "volo", "possum"): return cut(2, "īs")
            if h.endswith(("amus", "atis", "etis", "emus")) and tense in "pi" + "f": return cut(4, {"am": "āmus", "at": "ātis", "et": "ētis", "em": "ēmus"}[h[-4:-2]])
            if h.endswith(("amur", "emur", "etur", "atur")): return cut(4, LONG[h[-4]] + h[-3:])
            for a, b in (("bam", "bam"), ("bat", "bat"), ("bant", "bant"), ("bar", "bar"), ("batur", "bātur"), ("bantur", "bantur"), ("bo", "bō"), ("bit", "bit"), ("bunt", "bunt"), ("bitur", "bitur")):
                if h.endswith(a) and h[-len(a) - 1:-len(a)] in ("a", "e") and tense in "if": return h[:-len(a) - 1] + LONG[h[-len(a) - 1]] + b
        if mood == "m" and voice == "a" and num == "s" and h.endswith(("a", "i")) or (mood == "m" and h.endswith("e") and lemma.endswith("eo") and num == "s"): return cut(1, LONG[h[-1]])
        if mood == "m" and num == "p" and h.endswith(("ate", "ete", "ite")):
            if h.endswith("ate") or lemma.endswith("eo") or lemma.endswith("io"): return cut(3, LONG[h[-3]] + "te")
        if mood == "n":
            if voice == "p" and h.endswith("i"): return cut(1, "ī") if not h.endswith(("ari", "eri", "iri")) else cut(3, LONG[h[-3]] + "rī")
            if h.endswith("isse"): return h
            if h.endswith("are") and lemma not in ("do", "circumdo"): return cut(3, "āre")
            if h.endswith("ire"): return cut(3, "īre")
            if h.endswith("ere") and lemma.endswith(("eo", "eor")): return cut(3, "ēre")
    elif pos == "d":
        if h.endswith(("e", "o", "a")): return cut(1, LONG[h[-1]])
    return h


def nasal(h: str) -> str:
    """a vowel before ns and nf is long"""
    return re.sub(r"([aeiou])(?=n[sf])", lambda m: LONG[m[1]], h)


def by_scanner(h: str, lemma: str, tag: str) -> str:
    """the vowels that the scanner's own grammar rules (weft.latin) hold to be long: signā-vit, terrō-re"""
    w = latin._scan_word(h, None, lemma, tag, None)
    segs, opts = w["segs"], w["opts"]
    text = "".join(x.text for x in segs)
    if "x" in h or text != h.replace("h", "") : return h      # the scanner has rewritten the word (jj, sv, ks): leave it
    pos, marks, at = [i for i, c in enumerate(h) if c != "h"], set(), 0
    for n, x in enumerate(segs):
        o = opts.get(n)
        if x.vowel and len(x.text) == 1 and o and "L" in o and o["L"][0] == 0 and o.get("S", (0,))[0] > 0: marks.update([] if h[pos[at] + 1:pos[at] + 3] in ("nt", "nd") else [pos[at]])
        at += len(x.text)
    return "".join(LONG.get(c, c) if i in marks else c for i, c in enumerate(h))


@functools.lru_cache(None)
def _tables(skip): return latin_tables(skip)


def merge(a: str, b: str) -> str:
    """the longs of both markings of one form"""
    da, db = unicodedata.normalize("NFD", a), unicodedata.normalize("NFD", b)
    def marks(d):
        out, k = {}, -1
        for c in d:
            if unicodedata.combining(c): out[k] = c
            else: k += 1
        return out, k
    (ma, na), (mb, nb) = marks(da), marks(db)
    if na != nb: return a
    base = [c for c in da if not unicodedata.combining(c)]
    return nfc("".join(c + (ma.get(i) or mb.get(i) or "") for i, c in enumerate(base)))


def propose(surface: str, lemma: str, tag: str, enc: str = "", skip=()) -> tuple[str, str]:
    """-> (the form marked, where it comes from: `table`, `table?` when the tables differ, `rule`)"""
    T = _tables(tuple(skip)); s = nfc(surface.lower()); tag = (tag or "").ljust(9, "-"); lemma = re.sub(r"\d+$", "", lemma or "")
    host = s[: -len(enc)] if enc else s
    built = nasal(ending(host, lemma, tag))
    built = merge(built, merge(latin._lexicon_form(host, lemma), by_scanner(host, lemma, tag)))
    if lemma.lower().endswith("ns") or built.count("ns") : built = nasal(built)
    out = lambda h: h + ("+" + enc if enc else "")
    same = lambda v, w: bare(v.replace("+", "").replace("jj", "j")).replace("j", "i").replace("v", "u") == w.replace("v", "u")      # not a print's e for ae
    cand = {v: w for v, w in T.get(s, {}).items() if same(v, s)}
    if lemma[:1].isupper() and re.search(r"eu(?!m$)", host): return out(re.sub(r"e(?=u)", "e\u0361", built)), "rule"
    if enc: cand = {v: w for v, w in cand.items() if "+" in v} or {out(v): w for v, w in T.get(host, {}).items() if "+" not in v and same(v, host)}
    if not cand: return out(built), "rule"
    if len(cand) == 1 and not (tag[0] in "napv" and host[-1:] in "aeiou" and tag[7] in "nab"): return next(iter(cand)), "table"
    # several markings, or one that may be another case: the one whose last vowel the grammar gives
    lastv = lambda x: [unicodedata.combining(c) and 1 or 0 for c in unicodedata.normalize("NFD", x.split("+")[0]) if unicodedata.combining(c) or c in "aeiouy"][-1:]
    fit = [v for v in cand if lastv(v) == lastv(built)]
    if fit: return max(fit, key=lambda v: len(cand[v])), "table" if len(cand) == 1 or len(fit) == 1 else "table?"
    v = max(cand, key=lambda v: len(cand[v])).split("+")[0]
    d = unicodedata.normalize("NFD", v).rstrip("\u0304\u0306")
    return (out(nfc(d + "\u0304")) if lastv(built) == [1] else out(nfc(d))) if v[-1:] and bare(v)[-1] in "aeiou" else out(built), "table?"


if __name__ == "__main__":
    from weft.build import assemble
    work = sys.argv[2]; own = nfc_ = {str(k): nfc(str(v)) for f in [REPO / x for x in manifest(work)["quantities"]] if work in f.name for k, v in load(f).items()}
    n = ok = 0; bad = []
    for l in assemble(wdir(work))["lines"]:
        for t in l["tokens"]:
            s = nfc(t["surface"].lower())
            if s not in own or not t.get("morph"): continue
            e = "que" if "+que" in own[s] else ""
            p, src = propose(t["surface"], t["lemma"], t["morph"], e, (work,))
            n += 1; same = p.replace("j", "i") == own[s].replace("j", "i"); ok += same
            if not same: bad.append((t["surface"], t["lemma"], t["morph"], p, own[s], src))
    print(ok, "of", n)
    for b in bad[:: max(1, len(bad) // 70)]: print(*b)
