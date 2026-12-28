"""sensors.py BOOK [--work W]: whole-book sensors over the annotated batches, after review. Read-only.

Each finds a class, not an instance; read every row it prints and fix the spec (then rebuild).
  S1 lemma-split     one surface form with two lemmas inside the book, or a lemma unlike the one the same
                     form has in the books already published
  S2 gloss-vs-tag    a gloss that contradicts the final tag: a genitive without of-/from-/'s, a plural verb glossed
                     he-/she-/it-, a singular glossed they-, a 1st/2nd person verb without I-/we-/you-, a future
                     without will/shall, a name whose gloss has no capital
  S3 particles       the glosses each frequent particle or pronoun took, with counts (for harmonizing)
  S4 note-refs       a note citing a line of this book that does not exist, or attached more than 12 lines from
                     the nearest line of this book that it cites
  S5 corrections     corrections by class
From the audits of earlier books (classes the reviewers had missed):
  S6 name-split      one name (capitalized lemma) with two English forms
  S7 verb-number     a 3rd plural verb glossed with an English singular (`tosses`), or the reverse
  S8 pos-split       one lemma tagged noun in one place and adjective in another, here or in the published books;
                     and every lemma tagged noun, for a read against the dictionary (an epithet is no noun)
  S9 pronoun-gender  ἐγώ, σύ, ἕ, μιν with a gender in the tag: read each against who is meant
  S10 gloss-form     brackets or other marks in a gloss; British spelling (Weft is American)
  S11 form-tag-split one form with two parts of speech, tenses or voices, here or against the published books
  S12 tau-relative   a τ- form (τόν, τῇ, τά, τοί) glossed as a relative: list with its lemma
  S13 repeated-line  a line, or a run of four words, that stands twice (in this book, or here and in a published book) with a
                     different gloss, lemma or tag
  S14 late-finds     a present, imperfect or perfect of middle-passive shape tagged m or p (the published books have e);
                     an interrogative (who, what, why) under the lemma τις; καί tagged adverb and glossed and; a genitive
                     glossed of- beside a preposition that takes it
"""
import re, collections
from hlib import *
from check_spec import parse

work, book, _ = args()
m = manifest(work); pre = m["prefix"]; d = bdir(work, book)
g = {t["id"]: t for ln in gen(work, book) for t in ln["tokens"]}
texts = {ln["id"]: ln for ln in gen(work, book)}
prev = curated(work, skip_book=book)
prev_lem = collections.defaultdict(collections.Counter)
prev_pos, prev_form = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
key = lambda tag: (tag[0], tag[3], tag[5])
form = lambda w: re.sub(r"(?<=.{4}[ιε])ν$", "", bare(w))      # πραπίδεσσιν and πραπίδεσσι are one form (the ν that comes and goes)
for n in published(work, but=book):
    for ln in gen(work, n):
        for t in ln["tokens"]:
            c = prev.get(t["id"], {}); pl, pt = c.get("lemma", t.get("lemma")) or "", c.get("morph", t.get("morph")) or "---------"
            prev_lem[form(t["surface"])][pl] += 1
            prev_pos[pl][pt[0]] += 1; prev_form[(bare(t["surface"]), pl)][key(pt)] += 1
rows, notes = [], []
for b in batches(work, book):
    lines, ns, _ = parse(d / "spec" / f"{b['batch']}.txt")
    notes += ns
    for lid, toks in lines:
        for i, (n, s, gl, lem, tag, why) in enumerate(toks):
            t = g[f"{lid}.{n}"]
            ptag = (toks[i - 1][4] or g[f"{lid}.{n - 1}"].get("morph") or "") if i else ""
            rows.append(dict(id=f"{lid}.{n}", s=s, gl=gl, lem=lem or t.get("lemma") or "", tag=tag or t.get("morph") or "---------", why=why,
                             tb=(t.get("lemma"), t.get("morph")), ptag=ptag, corrected=bool(lem or tag)))
print("## S1 lemma-split")
by = collections.defaultdict(collections.Counter)
for r in rows: by[form(r["s"])][r["lem"]] += 1
for s, c in sorted(by.items()):
    if len(c) > 1: print(f"  {s}: {dict(c)}")
    elif s in prev_lem and next(iter(c)) not in prev_lem[s] and len(s) > 3:
        print(f"  {s}: here {dict(c)}, before {dict(prev_lem[s])}")
print("## S2 gloss-vs-tag")
for r in rows:
    tag, gl, low = r["tag"], r["gl"], r["gl"].lower()
    why = None
    if tag[0] in "na" and tag[7] == "g" and not r["ptag"].startswith("r") and not re.search(r"(^|-)(of|from|than|for|at|by|during)-|'s?$|s'$", low):
        why = "genitive without of-"
    if tag[0] == "v" and tag[4] in "isom":
        if tag[2] == "p" and re.match(r"(he|she|it)-", low): why = "plural verb glossed singular"
        if tag[2] == "s" and tag[1] == "3" and re.match(r"they-", low): why = "singular verb glossed they-"
        if tag[1] == "1" and tag[4] != "m" and not re.search(r"(^|-)(i|we|let-us|let-me|me|us|my|our)(-|$)", low): why = "1st person without I-/we-"
        if tag[1] == "2" and tag[4] in "iso" and not re.search(r"(^|-)(you|thou)(-|$)", low): why = "2nd person without you-"
        if tag[3] == "f" and not re.search(r"will|shall|going-to|would|about-to", low): why = "future without will"
    if r["lem"] and r["lem"][0].isupper() and tag[0] == "n" and gl == low: why = "name without a capital"
    if why: print(f"  {r['id']} {r['s']} | {gl} | {r['lem']} {tag} | {why}")
print("## S3 particles")
PART = "δέ μέν γε ἄρα δή τε ἄν καί ἀλλά γάρ περ τοι ἦ οὐδέ οὔτε μή αὐτάρ ἀτάρ ὡς ἐπεί ὁ ὅς αὐτός νῦν ἔνθα ἔπειτα".split()
pg = collections.defaultdict(collections.Counter)
for r in rows:
    if r["lem"] in PART: pg[r["lem"]][r["gl"]] += 1
for p in PART:
    if pg[p]: print(f"  {p}: " + ", ".join(f"{k}×{v}" for k, v in pg[p].most_common()))
print("## S4 note-refs")
last = max(line_no(l) for l in texts)
for attach, slug, text, leans in notes:
    at = int(attach.split(".")[2])
    refs = [int(x) for x in re.findall(rf"(?<![\d.]){book}\.(\d+)", text)]
    for x in refs:
        if x > last: print(f"  {slug} at {attach}: cites {book}.{x}, past the end of the book")
    if refs and min(abs(x - at) for x in refs) > 12: print(f"  {slug} at {attach}: cites {refs}, none near its line")
print("## S5 corrections by class")
cls = collections.Counter()
for r in rows:
    if not r["corrected"]: continue
    w, (tl, tt) = r["why"].lower(), r["tb"]
    tl, tt = tl or "", tt or "---------"
    if r["lem"] in ("οὐδέ", "οὔτε", "μηδέ", "μήτε") and (tl != r["lem"] or "rejoined" in w): c = "split negative rejoined (οὐδέ, οὔτε, μηδέ, μήτε)"
    elif r["lem"] == "δε" and tl == "δέ": c = "directional -δε read as the particle"
    elif not tl or tt == "---------": c = "empty lemma or tag"
    elif tl != r["lem"] and bare(re.sub(r"[^\u0370-\u03ff\u1f00-\u1fff]", "", tl)) == bare(r["lem"]) and tt == r["tag"]: c = "lemma spelling (stray breathing sign, capital, accent)"
    elif tl != r["lem"] and tt == r["tag"]: c = "wrong lemma"
    elif tt[0] != r["tag"][0]: c = "part of speech" + (" (and lemma)" if tl != r["lem"] else "")
    else:
        diff = [i for i in range(9) if tt[i] != r["tag"][i]]
        names = {1: "person", 2: "number", 3: "tense", 4: "mood", 5: "voice", 6: "gender", 7: "case", 8: "degree"}
        filled = all(tt[i] == "-" for i in diff)
        c = ("slot left empty: " if filled else "wrong ") + "/".join(names[i] for i in diff) + (" (and lemma)" if tl != r["lem"] else "")
    cls[c] += 1
for k, v in cls.most_common(): print(f"  {v:>3}  {k}")
print(f"  {sum(cls.values()):>3}  total, of {len(rows)} words")

print("## S6 name-split")
nm = collections.defaultdict(lambda: collections.defaultdict(list))
for r in rows:
    if r["lem"][:1].isupper():
        nm[r["lem"]][re.sub(r"^(O|of|to|for|from|over|in|at|by|with|on|against|among|than)-(?=[A-Z])", "", r["gl"])].append(r["id"])
for l, c in sorted(nm.items()):
    if len(c) > 1: print(f"  {l}: " + "; ".join(f"{k} {len(v)} ({', '.join(v[:3])})" for k, v in c.items()))
print("## S7 verb-number")
for r in rows:
    if r["tag"][0] == "v" and r["tag"][4] in "iso" and r["tag"][1] == "3":
        w = r["gl"].split("-")[1 if r["gl"].split("-")[0].lower() in ("he", "she", "it", "they") and "-" in r["gl"] else 0]
        sing = bool(re.search(r"[^su]s$", w)) or w in ("was", "is", "has")
        if (r["tag"][2] in "pd" and sing) or (r["tag"][2] == "s" and w in ("are", "were", "have")): print(f"  {r['id']} {r['s']} | {r['gl']} | {r['tag']}")
print("## S8 pos-split")
pp, ex = collections.defaultdict(collections.Counter), collections.defaultdict(list)
for r in rows: pp[r["lem"]][r["tag"][0]] += 1; ex[(r["lem"], r["tag"][0])].append(r["id"][3:])
for l, c in sorted(pp.items()):
    both = c + prev_pos[l]
    if both["n"] and both["a"]: print(f"  {l}: here " + ", ".join(f"{k}{v} {ex[(l, k)][:9]}" for k, v in c.items()) + f"; before {dict(prev_pos[l])}")
print("  all tagged noun: " + " ".join(sorted(l for l, c in pp.items() if c["n"])))
print("## S9 pronoun-gender")
for r in rows:
    if r["lem"] in ("ἐγώ", "σύ", "ἕ", "μιν") and r["tag"][6] != "-": print(f"  {r['id']} {r['s']} | {r['gl']} | {r['tag'][6]}")
print("## S10 gloss-form")
for r in rows:
    if re.search(r"[^A-Za-z'’-]", r["gl"]) or re.search(r"(?i)(armour|valour|honour|favour|labour|neighbour|splendour|colour|counsellor|traveller|jewell|grey|plough|theatre|centre|sombre|sceptre|tumour|rumour|clamour|vapour|parlour|harbour|savour|behaviour|worshipp|[^aeiou]ise(d|s)?$)", r["gl"]):
        print(f"  {r['id']} {r['s']} | {r['gl']}")
print("## S11 form-tag-split")
ff, fx = collections.defaultdict(collections.Counter), collections.defaultdict(list)
for r in rows:
    k = (bare(r["s"]), r["lem"]); ff[k][key(r["tag"])] += 1; fx[(k, key(r["tag"]))].append(r["id"][3:])
for k, c in sorted(ff.items()):
    if len(c + prev_form[k]) > 1: print(f"  {k[0]} ({k[1]}): here " + ", ".join(f"{''.join(a)}×{n} {fx[(k, a)][:6]}" for a, n in c.items()) + "; before " + ", ".join(f"{''.join(a)}×{n}" for a, n in prev_form[k].items()))
print("## S12 tau-relative")
for r in rows:
    if bare(r["s"]).startswith("τ") and r["lem"] in ("ὁ", "ὅς") and re.search(r"who|which", r["gl"]): print(f"  {r['id']} {r['s']} | {r['gl']} | {r['lem']} {r['tag']} | {texts[r['id'].rsplit('.', 1)[0]]['text']}")
print("## S13 repeated-line")
pr = []
for n in published(work, but=book):
    for ln in gen(work, n):
        pr.append([dict(id=t["id"], s=t["surface"], gl=prev.get(t["id"], {}).get("gloss") or "", lem=prev.get(t["id"], {}).get("lemma", t.get("lemma")), tag=prev.get(t["id"], {}).get("morph", t.get("morph"))) for t in ln["tokens"]])
here = collections.OrderedDict()
for r in rows: here.setdefault(r["id"].rsplit(".", 1)[0], []).append(r)
grams = collections.defaultdict(list)
for src in (pr, list(here.values())):
    for ln in src:
        for i in range(len(ln) - 3): grams[tuple(bare(x["s"]) for x in ln[i:i + 4])].append(ln[i:i + 4])
out = collections.OrderedDict()
for g4 in grams.values():
    if len(g4) < 2 or not any(x[0]["id"].startswith(f"{pre}.{book}.") for x in g4): continue
    for k in range(4):
        v = collections.defaultdict(list)
        for x in g4: v[(x[k]["gl"], x[k]["lem"], x[k]["tag"])].append(x[k]["id"])
        if len(v) > 1:
            ids = tuple(sorted(i for l in v.values() for i in l)); out[ids] = (g4[0][k]["s"], v)
for s, v in out.values(): print(f"  {s}: " + " / ".join(f"{a[0]} [{a[1]} {a[2]}] {', '.join(ids)}" for a, ids in v.items()))
print("## S14 late-finds")
flat = list(here.values())
for ln in flat:
    for i, r in enumerate(ln):
        why = ""
        if r["tag"][0] == "v" and r["tag"][3] in "pirl" and r["tag"][5] in "mp": why = "middle-passive form tagged " + r["tag"][5]
        if r["lem"] == "τις" and re.fullmatch(r"who|whom|whose|what|why", r["gl"]): why = "interrogative under τις"
        if r["lem"] == "καί" and r["tag"][0] == "d" and r["gl"] == "and": why = "καί adverb glossed and"
        if r["tag"][0] in "na" and r["tag"][7:8] == "g" and r["gl"].startswith("of-") and i and ln[i - 1]["tag"][0] == "r": why = f"of- after the preposition {ln[i - 1]['s']}"
        if why: print(f"  {r['id']} {r['s']} | {r['gl']} | {r['lem']} {r['tag']} | {why}")
