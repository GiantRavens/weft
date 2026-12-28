"""mkws.py BOOK [NBATCH] [--work W]: worksheets, one file to annotate for each batch of about 54 lines.

Run after `weft draft`. Writes batches.json, and spec/bNN.txt: every line of the text, then one row for each word,
    N word | lengths | gloss | lemma | tag | reason
with the lengths, lemma and tag filled in as a proposal and the gloss empty. ws/bNN.txt says beside each word what the tag
spells out, where the lengths come from, and how the library's other Latin works gloss the same form. A spec that exists is
never overwritten. What the script settles before a person or a model reads a word:
  lemma      homograph numbers off, j written i, nec and its kin under their own headword, a name given its capital
  tag        an empty place written `_` read as `-`; tot, fas, septem and the like given their part of speech
  guesses    a line that no treebank covers takes the lemma and tag that the same form has most often in this poem, or else in
             Ovid, Catullus and Sulpicia. The worksheet marks each one GUESS, with the number of readings the form has there
  lengths    lengths.py proposes; then the line is scanned, and a vowel the verse needs long (or short) is changed when
             one change in one word makes the line scan with no licence. Such a word is marked `verse` in the worksheet."""
import itertools
from llib import *
from lengths import propose, LONG
from weft.build import assemble

FIX = {"nec": ("nec", "c--------"), "neque": ("neque", "c--------"), "namque": ("namque", "c--------"), "necdum": ("necdum", "c--------"),
       "tot": ("tot", "a"), "fas": ("fas", "n-s---nn-"), "o": ("o", "e--------")}
WHOLE = {"atque", "neque", "namque", "quoque", "itaque", "denique", "usque", "undique", "utrumque", "quisque", "quaeque", "quodque", "quemque", "utroque",
         "absque", "ubique", "utcumque", "quicumque", "quaecumque", "quodcumque", "quocumque", "cumque", "plerumque", "sine", "bene", "mane", "omne", "paene", "nomine"}


def tidy(t):
    """the treebank's lemma and tag in this library's spelling"""
    s, lem, tag = nfc(t["surface"].lower()), t.get("lemma") or "", (t.get("morph") or "---------").replace("_", "-")
    lem = re.sub(r"\d+$", "", lem).replace("j", "i").replace("J", "I")
    if s in FIX:
        lem, want = FIX[s]; tag = want if len(want) == 9 else tag
    if t["surface"][0].isupper() and lem and not lem[0].isupper() and not t["id"].endswith(".1") and tag[:1] in "na": lem = lem.capitalize()      # a name
    return lem, tag


def enc_of(t):
    s = nfc(t["surface"].lower())
    if s in WHOLE: return ""
    f = (t.get("enclitic") or {}).get("form", "").strip("-")
    if f in ("que", "ne", "ve", "cum") and s.endswith(f): return f
    return "que" if s.endswith("que") and len(s) > 4 and not re.search(r"(cum|quis|quae|quod|quem|quo|und|utr\w+)que$", s) else ""


SOUND = {"urguet": "urgvet", "aureis": "aure\u0361is", "oilei": "oīle\u0361ī", "cui": "cuj", "huic": "hujc", "cuius": "cujjus", "eius": "ejjus", "huius": "hujjus", "troiae": "trojjae",
         "maior": "majjor", "deinde": "dejnde"}      # what the spelling hides, as in the Catullus table


def variants(q):
    """the form with one vowel's mark changed"""
    d = unicodedata.normalize("NFD", q); i = 0
    vs = [k for k, c in enumerate(d) if c in "aeiouy"]
    for k in vs:
        has = d[k + 1:k + 2] == "\u0304"
        yield nfc(d[:k + 1] + d[k + 2:]) if has else nfc(d[:k + 1] + "\u0304" + d[k + 1:])


QUIET = {"metre-spondaic-fifth"}
def bad(flags): return [f for f in flags if f[0] not in QUIET]


def settle(ln, rows, m, work, book):
    """change one vowel, or two, when that alone makes the line scan with no licence"""
    lid = ln["id"].split(".", 1)[1]; src = {}
    _, fl = scan(ln["text"], rows, lid=lid, man=m)
    for _ in range(4):
        if not bad(fl): break
        best = None
        for i, (s, q, lem, tag) in enumerate(rows):
            if not any(s.lower() in str(x[1]).lower() for x in bad(fl)) and "no-fit" not in str(fl): continue
            for v in variants(q):
                r2 = rows[:i] + [(s, v, lem, tag)] + rows[i + 1:]
                mt, f2 = scan(ln["text"], r2, lid=lid, man=m)
                if mt and len(bad(f2)) < len(bad(fl)) and (best is None or len(bad(f2)) < best[0]): best = (len(bad(f2)), i, r2, f2)
        if not best: break
        _, i, rows, fl = best; src[i] = "verse"
    return rows, bad(fl), src


if __name__ == "__main__":
    work, book, rest = args(0, "[NBATCH]")
    m = manifest(work); lines = gen(work, book); d = bdir(work, book)
    hints, parse = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    for w in sorted((REPO / "texts").glob("*/manifest.yaml")):
        n = w.parent.name
        if n not in ("ovid-metamorphoses", "catullus-poems", "sulpicia-elegies") and n != work: continue
        for l in assemble(w.parent)["lines"]:
            if n == work and l["id"].split(".")[1] == str(book): continue
            for t in l["tokens"]:
                if t.get("gloss"): hints[nfc(t["surface"].lower())][f"{t['gloss']} [{t['lemma']}]"] += 1
                if t.get("lemma") and tag_ok(t.get("morph")) is None: parse[nfc(t["surface"].lower())][(t["lemma"], t["morph"])] += 100 if n == work else 1    # this poem's reading first
    last = len(lines); nb = int(rest[0]) if rest else max(1, round(last / 54)); cuts, at = [], 0
    for k in range(1, nb):
        want = round(k * last / nb)
        at = min((j for j in range(max(at + 20, want - 9), min(last - 10, want + 9)) if re.search(r"[.?!][”’]?$", lines[j - 1]["text"])), key=lambda j: abs(j - want), default=want)
        cuts.append(at)
    b = [0, *cuts, last]; bl = []; left = 0
    for k in range(nb):
        ws, spec, ntok = [], [], 0
        for ln in lines[b[k]:b[k + 1]]:
            rows, srcs, guesses = [], [], []
            for t in ln["tokens"]:
                lem, tag = tidy(t); guess = ""
                if not lem and tag_ok(tag):           # no treebank here: the same form elsewhere in the library is a first guess
                    if (c := parse[nfc(t["surface"].lower())]): (lem, tag), guess = c.most_common(1)[0][0], "GUESS" + (" of " + str(len(c)) if len(c) > 1 else "")
                guesses.append(guess); q, src = propose(t["surface"], lem.rstrip("?"), tag, enc_of(t))
                if nfc(t["surface"].lower()) in SOUND: q, src = SOUND[nfc(t["surface"].lower())], "sound"
                rows.append((t["surface"], q, lem, tag)); srcs.append(src)
            rows, fl, ch = settle(ln, rows, m, work, book)
            for i, x in ch.items(): srcs[i] = x
            for f in (ws, spec): f.append(f"## {ln['id']}  {ln['text']}")
            if fl: left += 1; ws.append("   !! the line does not scan cleanly with these lengths: " + "; ".join(f"{a} {c}" for a, c in fl))
            for i, (t, (s, q, lem, tag), src) in enumerate(zip(ln["tokens"], rows, srcs), start=1):
                h = ", ".join(f"{g} x{c}" for g, c in hints[nfc(s.lower())].most_common(4))
                flag = " ".join(x for x in (guesses[i - 1], "!TAG" if tag_ok(tag) else "", "!LEMMA" if not lem or "?" in lem else "") if x)
                ws.append(f"  {i:>2} {s:<15} {q:<17} {src:<7} {lem:<13} {tag:<10} {decode(tag)} {flag}" + (f"   [elsewhere: {h}]" if h else ""))
                spec.append(f"{i} {s} | {q} |  | {lem} | {tag} |"); ntok += 1
            ws.append(""); spec.append("")
        name = f"b{k + 1:02d}"
        bl.append({"batch": name, "first": line_no(lines[b[k]]["id"]), "last": line_no(lines[b[k + 1] - 1]["id"]), "tokens": ntok})
        (d / "ws" / f"{name}.txt").write_text("\n".join(ws))
        p = d / "spec" / f"{name}.txt"
        print(bl[-1], "" if not p.exists() else "spec exists, left alone")
        if not p.exists(): p.write_text("\n".join(spec))
    (d / "batches.json").write_text(json.dumps(bl, indent=1))
    print(left, "lines still need a length settled")
