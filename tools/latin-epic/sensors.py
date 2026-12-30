"""sensors.py BOOK [--work W]: whole-book sensors over the annotated batches, after the review. Read-only. Each finds a class of
error, not one error: read every row it prints and settle it."""
from llib import *
from check_spec import parse
from weft import lexica
from weft.build import assemble
LS = next(lexica.CACHE.glob("lat.ls.perseus-eng2.xml")).read_text(errors="ignore"); key = lambda x: x.lower().replace("v", "u").replace("j", "i"); AT = collections.defaultdict(list)
for m in re.finditer(r'<(entryFree|div2)\b[^>]*?\bkey="([^"]*?)\d*"', LS): AT[key(m[2])].append(m)
entries = lambda lem: [" ".join(re.sub(r"<[^>]+>", "", LS[m.start():LS.find(f"</{m[1]}>", m.start())]).split()) for m in AT.get(key(lem), [])]
work, book, _ = args(); d = bdir(work, book); rows, lines = [], []
for b in batches(work, book):
    for lid, text, toks in parse(d / "spec" / f"{b['batch']}.txt")[0]:
        ln = [dict(id=f"{lid.split('.', 1)[1]}.{n}", s=s, q=q, gl=gl, lem=lem, tag=tag, why=why, text=text) for n, s, q, gl, lem, tag, why in toks]; lines.append(ln); rows += ln
def head(k, t): print(f"## {k}: {t}")
def show(r, x=""): print(f"  {r['id']} {r['s']} | {r['q']} | {r['gl']} | {r['lem']} {r['tag']} | {x}")
def split(key, val, keep=lambda k, c: len(c) > 1):
    g = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        if (k := key(r)) is not None: g[k][val(r)].append(r["id"])
    for k, c in sorted(g.items(), key=lambda x: str(x[0])):
        if keep(k, c): print(f"  {k}: " + "; ".join(f"{v} ×{len(i)} {','.join(i[:5])}" for v, i in c.items()))
head("S1", "one form, two lemmas"); split(lambda r: bare(r["s"]), lambda r: r["lem"])
head("S2", "one lemma, two parts of speech"); split(lambda r: r["lem"], lambda r: r["tag"][0])
head("S3", "one noun, two genders"); split(lambda r: r["lem"] if r["tag"][0] == "n" else None, lambda r: r["tag"][6])
head("S4", "one form, lemma and tag, two sets of lengths"); split(lambda r: (bare(r["s"]), r["lem"], r["tag"]), lambda r: r["q"])
head("S5", "one name, two English forms"); split(lambda r: r["lem"] if r["lem"][:1].isupper() else None, lambda r: re.sub(r"^(and-|O-|of-|to-|for-|from-|in-|at-|by-|with-|than-)+(?=[A-Z])", "", r["gl"]))
head("S6", "one form and tag, several glosses (forms that come three times or more)"); split(lambda r: (bare(r["s"]), r["tag"]), lambda r: r["gl"], lambda k, c: len(c) > 1 and sum(map(len, c.values())) > 2)
head("S7", "the gloss does not show the tag")
for ln in lines:
    for i, r in enumerate(ln):
        t, g, p = r["tag"], re.sub(r"^(and|or|nor|not|both)-", "", r["gl"].lower()), ln[i - 1]["tag"][0] if i else ""; w = ""
        if t[0] in "na" and t[7] == "g" and p not in "ra" and not re.search(r"^(of|from|than|for)-|'s?$", g): w = "genitive without of-"
        if t[0] == "n" and t[7] in "bd" and p not in "ra" and not re.match(r"(with|by|from|in|on|at|to|for|than|over|through|of|under|out|into|upon|against)(-|$)", g): w = "dative or ablative without its word"
        if t[7] in "na" and re.match(r"(of|with|by|from)-", g) and t[0] in "na": w = "nominative or accusative with a case word"
        if t[0] == "v" and t[4] in "is":
            sj = re.match(r"(i|we|you|he|she|it|they)-", g)
            if sj and sj[1] not in {"1s": ("i", "we"), "1p": ("we", "i"), "2s": ("you",), "2p": ("you",), "3s": ("he", "she", "it"), "3p": ("they",)}[t[1:2] + t[2]]: w = "pronoun against the person"
            if t[1] in "12" and not re.search(r"(^|-)(i|we|you|me|us|let)(-|$)", g): w = "first or second person without its pronoun"
            if t[3] == "f" and not re.search(r"will|shall", g): w = "future without will"
            v = g.split("-")[1 if sj and "-" in g else 0]
            if t[1:3] == "3p" and (re.search(r"[^su]s$", v) or v in ("was", "is", "has")): w = "plural verb, singular English"
            if t[1:3] == "3s" and v in ("are", "were", "have"): w = "singular verb, plural English"
        if t[0] == "v" and t[4] == "n" and not g.startswith("to-"): w = "infinitive without to-"
        if t[0] == "v" and t[4] == "m" and re.match(r"(he|she|they|i)-", g): w = "imperative with a pronoun"
        if enclitic_of(r["q"]) and enclitic_of(r["q"])["lemma"] == "que" and not r["gl"].startswith(("and-", "both-")): w = "-que without and-"
        if t[0] == "n" and r["lem"][:1].isupper() and r["gl"] == r["gl"].lower(): w = "a name with no capital"
        if w: show(r, w)
head("S8", "lengths against the ending")
LONG = [(r"^n-s...b-", r"(?<![āēīōū]|a͡|ū|\w[e]|[ie]r)[aou]$"), (r"^.-p...[a]-", r"[ao]s$"), (r"^.-p...[bd]-", r"is$"), (r"^n-p...g", r"[ao]rum$"), (r"^d", r"[^aeiou]e$"), (r"^v2s", r"[ae]s$"), (r"^v1p", r"[aei]mus$")]
for r in rows:
    q = r["q"].split("+")[0]
    for a, b in LONG:
        if re.match(a, r["tag"]) and re.search(b, q): show(r, "short ending"); break
    if r["tag"][0] in "na" and r["tag"][7] in "nav" and r["tag"][2] == "s" and q.endswith("ā"): show(r, "long -a, not ablative")
    if re.search(r"[aeiou]n[sf]", q): show(r, "short vowel before ns or nf")
    if re.search(r"[āēīōū](nt|nd)", q): show(r, "long vowel before nt or nd")
head("S9", "British spelling, or a gloss of more than three words")
for r in rows:
    if re.search(r"(?i)(armour|valour|honour|favour|labour|neighbour|splendour|colour|grey|plough|theatre|sceptre|harbour|rumour|clamour|[^aeiou]ise(d|s)?$)", r["gl"]) or r["gl"].count("-") > 3: show(r)
head("S10", "a participle, or an adjective used as a noun, whose own paragraph in Lewis and Short quotes this very line")
for r in rows:
    t = r["tag"]; part = t[0] == "v" and t[4] == "p"
    if not (part or t[0] == "a"): continue
    for e in entries(r["lem"]):
        k = min([x for x in (map(e.find, ["P. a."] if part else ["Subst.", "subst."])) if x > 0], default=0)
        c = k and re.search(rf"A\. {book}, {r['id'].split('.')[1]}\b", e[k:])
        if c: show(r, "…" + e[max(k, k + c.start() - 90):k + c.end()])
head("S11", "a prefix with a long vowel, written short before two consonants")
for r in rows:
    if re.match(r"(e|pro|intro)(gr|sp|st|sc)", r["q"]) and r["lem"] not in ("sum",): show(r)
head("S12", "reasons, by class"); cls = collections.Counter(re.sub(r"\W+", " ", r["why"].lower()).strip()[:28] for r in rows if r["why"])
print(f"  {sum(cls.values())} changes with a reason, of {len(rows)} words: " + "; ".join(f"{k} {v}" for k, v in cls.most_common(25)))
head("S13", "read otherwise in another book of this work: the same form with a new headword, lengths or gloss, a headword with a new part of speech or gender")
SEEN = collections.defaultdict(lambda: collections.defaultdict(list)); table = {}
for f in sorted((REPO / "pipeline/weft/data").glob(table_path(work, 0).name.replace("-0.", "-*."))):
    if int(f.stem.rsplit("-", 1)[1]) != book: table.update(load(f))
for l in assemble(wdir(work))["lines"]:
    if int(l["id"].split(".")[1]) == book: continue
    for t in l["tokens"]:
        s, lem, tag, at = nfc(t["surface"].lower()), t.get("lemma") or "", t.get("morph") or "-" * 9, t["id"].split(".", 1)[1]
        for k, v in ((("lemma", bare(s)), lem), (("lengths", s, lem, tag), table.get(t["id"], table.get(s))), (("gloss", s, lem, tag), t.get("gloss")), (("part of speech", lem), tag[0]), (("gender", lem) if tag[0] == "n" else None, tag[6])):
            if k: SEEN[k][v].append(at)
for name, key_of, val in (("lemma", lambda r: ("lemma", bare(r["s"])), lambda r: r["lem"]), ("lengths", lambda r: ("lengths", nfc(r["s"].lower()), r["lem"], r["tag"]), lambda r: r["q"]),
                          ("part of speech", lambda r: ("part of speech", r["lem"]), lambda r: r["tag"][0]), ("gender", lambda r: ("gender", r["lem"]) if r["tag"][0] == "n" else None, lambda r: r["tag"][6]),
                          ("gloss", lambda r: ("gloss", nfc(r["s"].lower()), r["lem"], r["tag"]), lambda r: r["gl"])):
    print(f"  -- {name}"); g = collections.defaultdict(list)
    for r in rows:
        old = SEEN.get(key_of(r))
        if old and val(r) not in old: g[(r["s"].lower(), r["lem"], r["tag"], val(r), "; ".join(f"{v} ({', '.join(i[:3])})" for v, i in old.items()))].append(r["id"])
    for (s, lem, tag, v, old), ids in sorted(g.items()): print(f"  {s} [{lem} {tag}]: {v} {', '.join(ids[:6])} | earlier: {old}")
head("S14", "mihi, tibi, sibi, ubi, ibi: the scanner takes either length of the last i without a word, but this verse allows only the other one")
from check_spec import unquiet
from weft import latin
latin._AMBI_I = set(); man = manifest(work)
def clean(ln, i, v):
    q = ln[i]["q"]; b = [(r["s"], q[:-1] + v if k == i else r["q"], r["lem"], r["tag"]) for k, r in enumerate(ln)]
    m, f = scan(ln[0]["text"], b, lid=ln[0]["id"].rsplit(".", 1)[0], man=man); return m is not None and not unquiet(f)
for ln in lines:
    for i, r in enumerate(ln):
        if bare(r["s"]) in ("mihi", "tibi", "sibi", "ubi", "ibi") and not clean(ln, i, r["q"][-1]) and clean(ln, i, "ī" if r["q"][-1] == "i" else "i"): show(r, "the other length")
head("S15", "Lewis and Short quotes this very line under another headword than the word's own (entry | the words quoted)")
sp = lambda s: bare(s).replace("v", "u").replace("j", "i"); urn = man["urn"].split(":")[-1]
by = {int(l[0]["id"].split(".")[1]): l for l in lines}
for m in re.finditer(r'<(entryFree|div2)\b[^>]*?\bkey="([^"]+?)\d*"', LS):
    e = LS[m.end():LS.find(f"</{m[1]}>", m.end())]; k = sp(m[2].replace("^", "").replace("_", "").replace("-", ""))
    for c in re.finditer(rf'<bibl n="[^"]*{urn}[^"]*:{book}:(\d+)', e):
        ln = by.get(int(c[1])); q = re.sub(r"<[^>]+>", "", e[max(0, e.rfind("</bibl>", 0, c.start())):c.start()])[-320:]
        if not ln or any(sp(r["lem"]) == k for r in ln): continue
        hit = [r for r in ln if sp(r["s"])[:3] == k[:3] and sp(r["s"]) in [sp(w) for w in re.findall(r"\w+", q)]]
        if hit: show(hit[0], f"entry {m[2]} | {' '.join(q.split())[-90:]}")
head("S16", "a spondee in the fifth foot is rare: is the last word measured right? (Iarbas has three syllables)")
for ln in lines:
    m, f = scan(ln[0]["text"], [(r["s"], r["q"], r["lem"], r["tag"]) for r in ln], lid=ln[0]["id"].rsplit(".", 1)[0], man=man)
    if any("spondaic-fifth" in x[0] for x in f): print(f"  {ln[0]['id'].rsplit('.', 1)[0]} {ln[0]['text']} | {m}")
