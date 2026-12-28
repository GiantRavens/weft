"""meter_sound.py: compare the vowel lengths a page sounds with the meter of its verse. Read only.

  uv run python tools/homer/meter_sound.py WORK [WORK ...] [--books 19,20] [--ends] [--all] [--where N]

Every syllable of a line's sound is laid beside the long or short place it fills in the line's meter (curated/ where it
gives one, else the scanner's). Two lists come out, one row for each lemma and syllable, the most frequent first:

  SHORT, VERSE LONG   an open syllable with a short vowel, inside a word, in a long place
  LONG, VERSE SHORT   a syllable with a long vowel or a diphthong in a short place. A last syllable before a vowel is left
                      out if it is open: it may lose its length there (epic correption)

--ends adds last syllables with a short α, ι or υ in a long place. Most are only lengthened by the poet at a pause of the
line; look for endings that a rule should give (ἐνίκᾱ, νέκῡς).
The numbers count how often the verse shows the syllable long and short. The verse only says where to look: the
lexicon says whether the vowel is long (README.md, step 7). A length goes into
pipeline/weft/data/grc_quantities_lemma.yaml or the work's own table. A syllable that is right as it is goes, with its
reason, into meter_sound_known.yaml beside this script, and is then left out; --all prints those rows too, with `=` and the reason.
A line in which two vowels run together (synizesis) is lined up by the joining that leaves the fewest conflicts, and skipped
where that is not clear."""
import collections, itertools, re, sys, unicodedata
from hlib import REPO, load, bare
V = "aeiouyɛɔɑæøœəɪʊ"
def nf(s): return "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))
def syllables(ipa): return [s for s in re.split(r"[.\s‿]", nf(ipa).replace("ˈ", ".")) if s and any(c in V for c in s)]
def onset(s): return re.match(rf"[^{V}]*", s).group(0).replace("ʰ", "").lstrip("h")     # h does not count as a consonant
def rime(s): return s[len(re.match(rf"[^{V}]*", s).group(0)):]
def coda(s): return re.sub(rf"^[{V}ːj]*", "", rime(s))
def is_long(s): return "ː" in rime(s) or len(re.findall(rf"[{V}j]", rime(s))) > 1
def curated(work):
    out = {}
    for f in sorted((REPO / "texts" / work / "curated").glob("*.yaml")):
        y = load(f)
        for b in y if isinstance(y, list) else [y]:
            for k, v in ((b or {}).get("set") or {}).items():
                if isinstance(v, dict): out.setdefault(k, {}).update(v)
    return out
def words(line, cur):
    """(token id, form, lemma, its syllables, the consonant of an elided word before it) for every sounded word of a line:
    δʼ has no syllable of its own, but closes the one before it"""
    pre = ""
    for t in line["tokens"]:
        c = cur.get(t["id"], {}); so = c.get("sound") or t.get("sound")
        if not so: continue
        ipa = so[next(iter(so))].get("ipa") or ""
        if ss := syllables(ipa):
            yield t["id"], t["surface"].strip(",.·;:"), c.get("lemma") or t.get("lemma") or "", ss, pre
            pre = ""
        else: pre += onset(nf(ipa))
def conflict(sy, i, place):
    """'short', 'long', 'end' or None for syllable i of the line in this place"""
    *_, k, n, s = sy[i]; nxt = sy[i + 1][3] + sy[i + 1][-1] if i + 1 < len(sy) else None
    last = k == n - 1
    if nxt is None: return None                                     # the last syllable of a line may be either
    if place == "—" and not is_long(s):
        closed = len(coda(s)) + len(onset(nxt)) > 1 or coda(s) and not last
        if not closed: return "end" if last else "short"
    if place == "◡" and is_long(s) and not (last and not coda(s) and not onset(nxt)): return "long"
    return None
def align(sy, pos):
    """the line's syllables, one for each place; two that share a place become one"""
    d = len(sy) - len(pos)
    if d == 0: return sy
    if not 0 < d < 3: return None
    at = [i for i in range(len(sy) - 1) if not onset(sy[i + 1][3] + sy[i + 1][-1]) and not coda(sy[i][-1])]
    best = []
    for pick in itertools.combinations(at, d):
        new, i = [], 0
        while i < len(sy):
            if i in pick: new.append(None); i += 2
            else: new.append(sy[i]); i += 1
        if len(new) != len(pos): continue
        bad = 0
        for j, x in enumerate(new):
            if x is None: bad += pos[j] == "◡"
            elif j + 1 < len(new) and new[j + 1] is not None: bad += conflict(new, j, pos[j]) is not None
        best.append((bad, pick, new))
    best.sort(key=lambda b: b[:2])
    return best[0][2] if best and (len(best) == 1 or best[0][0] < best[1][0]) else None
def findings(works, books=None):
    """-> {(direction, lemma, syllable): [ids and forms in conflict]}, the syllables that agree, lines, lines skipped"""
    rows, seen, lines, skip = collections.defaultdict(list), collections.Counter(), 0, 0
    for w in works:
        cur = curated(w)
        for f in sorted((REPO / "texts" / w / "gen").glob("*.yaml")):
            if ".run." in f.name: continue
            d = load(f)
            for l in (d if isinstance(d, list) else (d or {}).get("lines") or []):
                if books and l["id"].split(".")[1] not in books: continue
                pos = [x for x in (cur.get(l["id"], {}).get("metre") or l.get("metre") or "") if x in "—◡×"]
                if not pos or not l.get("tokens"): continue
                lines += 1
                sy = [(i, s, le, "" if k else pre, k, len(ss), x) for i, s, le, ss, pre in words(l, cur) for k, x in enumerate(ss)]
                sy = align(sy, pos)
                if sy is None: skip += 1; continue
                for j, x in enumerate(sy):
                    if x is None or j + 1 >= len(sy) or sy[j + 1] is None: continue
                    kind = conflict(sy, j, pos[j]); key = (x[2], x[-1].replace("ː", ""))
                    if kind: rows[(kind, *key)].append((x[0], x[1]))
                    elif pos[j] != "×": seen[("long" if pos[j] == "—" else "short", *key)] += 1
    return rows, seen, lines, skip
def known():
    p = REPO / "tools/homer/meter_sound_known.yaml"
    return load(p) if p.exists() else {}
def reason(table, kind, lemma, syl, form):
    for r in table.get(lemma, []) + table.get("*", []):
        if r["heard"] == ("long" if kind == "long" else "short") and re.fullmatch(r.get("syllable", ".*"), syl) \
                and re.search(r.get("form", ""), bare(form)): return r["why"]
if __name__ == "__main__":
    a, opt = [], {}
    it = iter(sys.argv[1:])
    for x in it:
        if x in ("--book", "--books", "--where"): opt["--books" if x == "--book" else x] = next(it)
        elif x.startswith("--"): opt[x] = True
        else: a.append(x)
    if not a: sys.exit(__doc__)
    rows, seen, lines, skip = findings(a, opt["--books"].split(",") if "--books" in opt else None)
    print(f"{lines} lines, {skip} skipped (synizesis that could not be placed)")
    table, where = known(), int(opt.get("--where", 5))
    for kind, title in (("short", "SHORT, VERSE LONG"), ("long", "LONG, VERSE SHORT"), ("end", "LAST SYLLABLE SHORT, VERSE LONG")):
        if kind == "end" and "--ends" not in opt: continue
        out, hid = [], 0
        for (k, le, s), hits in rows.items():
            if k != kind or kind == "end" and not re.search(r"[aiy][ns]?$", s): continue
            free = [h for h in hits if not reason(table, k, le, s, h[1])]; hid += len(hits) - len(free)
            for hs, mark in ((free, ""), ([h for h in hits if h not in free] if "--all" in opt else [], "= ")):
                if hs:
                    n = seen[("long" if kind == "long" else "short", le, s)]
                    out.append((-len(hs), f"{mark}{le}\t{s}\tconflict {len(hs)}\tother way {n}\t" + " ".join(f"{i}:{f}" for i, f in hs[:where])
                                + (f"\t{reason(table, k, le, s, hs[0][1])}" if mark else "")))
        print(f"\n{title}: {len(out)} rows, {sum(-n for n, _ in out)} words; {hid} explained in meter_sound_known.yaml")
        for _, t in sorted(out): print(t)
