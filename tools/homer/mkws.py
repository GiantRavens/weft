"""mkws.py BOOK [NBATCH] [--work W]: worksheets and annotation skeletons for one drafted book.

newbook.py runs it after the draft. Writes, in the book's folder:
  batches.json      the line ranges (about 53 lines each, cut after a line that ends a sentence)
  ws/bNN.txt        worksheet: every line with its tokens, the treebank lemma and tag (decoded), sensor flags,
                    and the gloss the same form took in the books already done
  spec/bNN.txt      the file the annotator fills (never overwritten once it exists)
Sensors (each a known class of treebank trouble):
  NEG     οὐδέ, οὔτε, μηδέ, μήτε split by the treebank: prefilled as the whole word, tag d--------
  EMPTY   no lemma or an empty tag          PARTIAL  a declinable word missing number, gender or case
  DE?     δέ after an accusative noun inside a clause: perhaps the directional -δε
  LEM?    a lemma with stray characters, or whose capital differs from the word's
  SEEN    a form the published books corrected from this very lemma and tag: prefilled the same way, unless the
          books also left it alone somewhere, or it is a pronoun or article (whose tag hangs on the line)
  POS?    an adjective tagged noun, or the reverse, by a lemma whose part of speech the published books settle:
          prefilled (the treebank wavers over epithets: πότνια, αἶθοψ, ἐυμμελίης)
  RULED   a class settled for every book by the rulings (φάτο is imperfect, Ἴλιος a feminine noun): prefilled
  BORROW  a line the draft rebalanced against its neighbour (tb-line-borrow): check every token of both lines
"""
import json, re, collections
from hlib import *

work, book, rest = args()
nb = int(rest[0]) if rest else None
m = manifest(work); pre = m["prefix"]
lines = gen(work, book)
d = bdir(work, book)
run = load(wdir(work) / "gen" / f"book{book:02d}.run.yaml")

# reuse map from the books already annotated: surface -> glosses, (lemma, tag) -> glosses
done = curated(work, skip_book=book)
by_surface, by_lt = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
seen, kept, where, lemma_pos = collections.defaultdict(collections.Counter), set(), {}, collections.defaultdict(set)
for n in published(work, but=book):
    for ln in gen(work, n):
        for t in ln["tokens"]:
            c = done.get(t["id"], {})
            tb = (bare(t["surface"]), t.get("lemma"), t.get("morph")); fin = (c.get("lemma", t.get("lemma")), c.get("morph", t.get("morph")))
            if fin != tb[1:]: seen[tb][fin] += 1; where[tb] = t["id"]
            else: kept.add(tb)
            if (fin[1] or "-")[0] in "na": lemma_pos[fin[0]].add(fin[1][0])
            if c.get("gloss"):
                by_surface[bare(t["surface"])][c["gloss"]] += 1
                by_lt[(c.get("lemma", t.get("lemma")), c.get("morph", t.get("morph")))][c["gloss"]] += 1

NEG = {"ουδε": "οὐδέ", "ουδʼ": "οὐδέ", "ουτε": "οὔτε", "ουτʼ": "οὔτε", "μηδε": "μηδέ", "μηδʼ": "μηδέ", "μητε": "μήτε", "μητʼ": "μήτε"}
def RULED(b, lem, tag):
    """classes settled for every book (README.md, Rulings): φάτο and its kin are imperfect; Ἴλιος is a feminine noun"""
    if b in ("φατο", "φατʼ", "φαθʼ", "εφατο", "εφατʼ", "εφαθʼ"): return "φημί", "v3siie---"
    if b in ("φαντο", "εφαντο", "εφανθʼ"): return "φημί", "v3piie---"
    m = re.fullmatch(r"ιλι(οσ|ον|ου|οιο|ω|οθεν|οθι)", b)
    if m and tag[:1] in ("a", "n"): return "Ἴλιος", tag[:1].replace("a", "n") + tag[1:6] + "f" + tag[7:8] + "-"

borrow = set()
for s in (run.get("samples") or {}).get("tb-line-borrow", []):
    n = int(s.split()[0].split(".")[1]); borrow |= {n, n + 1}
if run["failures"].get("tb-line-borrow", 0) > 5:
    print("warning: more tb-line-borrow lines than the report samples; read gen/*.run.yaml and the draft's failures")

def flags(line, i, t, puncts):
    out, pref = [], None
    lem, tag, b = t.get("lemma") or "", t.get("morph") or "", bare(t["surface"])
    if b in NEG and (lem != NEG[b] or tag != "d--------"):
        out.append("NEG"); pref = (NEG[b], "d--------", f"rejoined; the whole word {NEG[b]}; was {lem or '(none)'} {tag}")
    if not lem or tag in ("", "---------"):
        out.append("EMPTY")
    elif tag_ok(tag) and not (tag[0] == "p"):
        out.append("PARTIAL")
    if b in ("δε", "δʼ") and i >= 1:
        p = line["tokens"][i - 1]
        ptag = p.get("morph") or "---------"
        inner = i >= 2 and not puncts[i - 2]
        if ptag[0] == "n" and ptag[7] == "a" and inner:
            out.append("DE?")
    if lem and (re.search(r"[^\u0370-\u03ff\u1f00-\u1fff]", lem) or (lem[0].isupper() != t["surface"][0].isupper())):
        out.append("LEM?")
        # two mechanical classes are prefilled: a stray breathing sign before the lemma, and a name's lemma in lower case
        clean = re.sub(r"[^\u0370-\u03ff\u1f00-\u1fff]", "", lem)
        clean = re.sub(r"^[\u1fbd\u1fbf\u1ffe\u1fcd-\u1fcf\u1fdd-\u1fdf\u02bd]+", "", clean)
        if t["surface"][0].isupper() and clean and not (clean[0].isupper() or clean[0].istitle()):
            clean = clean[0].title() + clean[1:]        # title(): upper() would make two letters of ᾅ
        if clean in ("ᾍδης", "ᾅδης"): clean = "Ἀΐδης"       # one headword for Hades, as in the published books
        if clean != lem and not pref and tag not in ("", "---------"):
            pref = (clean, "", f"lemma tidied (stray breathing sign or lower-case name); was {lem}")
    want = RULED(b, lem, tag)
    if not pref and want and want != (lem, tag):
        out.append("RULED"); return out, (want[0] if want[0] != lem else "", want[1] if want[1] != tag else "", f"by the ruling in tools/homer/README.md; was {lem or '(none)'} {tag or '(none)'}")
    if not pref and tag[:1] not in ("p", "l"):
        tb = (b, t.get("lemma"), t.get("morph")); pos = lemma_pos.get(lem, set())
        if len(seen[tb]) == 1 and tb not in kept:
            fl, ft = next(iter(seen[tb]))
            out.append("SEEN")
            if fl == lem and tag[:7] + tag[8:] == ft[:7] + ft[8:]: return out, None      # only the case differed: the line decides
            pref = (fl if fl != lem else "", ft if ft != tag else "", f"as corrected at {where[tb]}; was {lem or '(none)'} {tag or '(none)'}")
        elif tag[:1] in ("n", "a") and len(pos) == 1 and tag[0] not in pos and not tag_ok(tag):
            new = next(iter(pos))
            out.append("POS?"); pref = ("", new + tag[1:], f"{'an adjective' if new == 'a' else 'a noun'}, as in the published books; treebank had {POS[tag[0]]}")
    if line_no(line["id"]) in borrow:
        out.append("BORROW")
    return out, pref

# batches: about 53 lines, cut after a line whose text ends a sentence
last = len(lines)
nb = nb or max(1, round(last / 53))
size = last / nb
cuts, at = [], 0
for k in range(1, nb):
    want = round(k * size)
    best = min((j for j in range(max(at + 20, want - 8), min(last - 10, want + 8)) if lines[j - 1]["text"].rstrip()[-1:] in ".;"),
               key=lambda j: abs(j - want), default=want)
    cuts.append(best); at = best
bounds = [0] + cuts + [last]
bl = [{"batch": f"b{k + 1:02d}", "first": line_no(lines[bounds[k]]["id"]), "last": line_no(lines[bounds[k + 1] - 1]["id"])} for k in range(nb)]
(d / "batches.json").write_text(json.dumps(bl, indent=1))

counts = collections.Counter()
for k, b in enumerate(bl):
    ws, spec, ntok = [], [], 0
    for ln in lines[bounds[k]:bounds[k + 1]]:
        puncts = punct_after(ln)
        ws.append(f"## {ln['id']}  {ln['text']}")
        spec.append(f"## {ln['id']}  {ln['text']}")
        for i, t in enumerate(ln["tokens"]):
            fl, pref = flags(ln, i, t, puncts)
            for f in fl: counts[f] += 1
            hint = by_surface.get(bare(t["surface"])) or by_lt.get((t.get("lemma"), t.get("morph")))
            h = ", ".join(f"{g}×{c}" for g, c in hint.most_common(3)) if hint else ""
            n = t["id"].split(".")[-1]
            ws.append(f"  {n:>2} {t['surface']:<16} {t.get('lemma') or '(none)':<14} {t.get('morph') or '(none)':<10} {decode(t.get('morph') or ''):<34}"
                      + (f" !{' !'.join(fl)}" if fl else "") + (f"   [before: {h}]" if h else ""))
            spec.append(f"{n} {t['surface']} | " + (f" | {pref[0]} | {pref[1]} | {pref[2]}" if pref else ""))
            ntok += 1
        ws.append(""); spec.append("")
    (d / "ws" / f"{b['batch']}.txt").write_text("\n".join(ws))
    sp = d / "spec" / f"{b['batch']}.txt"
    if sp.exists():
        print(f"{sp.name}: exists, left alone")
    else:
        sp.write_text("\n".join(spec))
    b["tokens"] = ntok
(d / "batches.json").write_text(json.dumps(bl, indent=1))
for b in bl: print(b)
print("sensor flags:", dict(counts))
