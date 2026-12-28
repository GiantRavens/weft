"""AGDT treebank access and edition-to-treebank token reconciliation."""
from __future__ import annotations

import re

import unicodedata as ud
import xml.etree.ElementTree as ET
from pathlib import Path

from .greek import PUNCT, normalize_elision

POS = {"n": "noun", "v": "verb", "t": "participle", "a": "adjective", "d": "adverb",
       "l": "article", "g": "particle", "c": "conjunction", "r": "preposition",
       "p": "pronoun", "m": "numeral", "i": "interjection", "e": "exclamation", "x": "irregular",
       "b": "coordinating conjunction", "z": "unclassified"}   # b, z: GLAUx (Pedalion) tags
FIELDS = [
    None,
    {"1": "1st person", "2": "2nd person", "3": "3rd person"},
    {"s": "singular", "p": "plural", "d": "dual"},
    {"p": "present", "i": "imperfect", "r": "perfect", "l": "pluperfect",
     "t": "future perfect", "f": "future", "a": "aorist"},
    {"i": "indicative", "s": "subjunctive", "o": "optative", "n": "infinitive",
     "m": "imperative", "p": "participle"},
    {"a": "active", "p": "passive", "m": "middle", "e": "middle-passive"},
    {"m": "masculine", "f": "feminine", "n": "neuter"},
    {"n": "nominative", "g": "genitive", "d": "dative", "a": "accusative",
     "v": "vocative", "l": "locative"},
    {"c": "comparative", "s": "superlative"},
]


UD_POS = {"NOUN": "noun", "PROPN": "proper noun", "VERB": "verb", "AUX": "auxiliary verb",
          "ADJ": "adjective", "ADV": "adverb", "ADP": "preposition", "PRON": "pronoun", "DET": "article",
          "NUM": "numeral", "CCONJ": "conjunction", "SCONJ": "subordinating conjunction",
          "PART": "particle", "INTJ": "interjection"}
UD_ORDER = ["Stem", "Conj", "Person", "Number", "Tense", "Aspect", "Mood", "VerbForm", "Voice", "Gender", "NounClass", "Case",
            "State", "Degree", "Reflex", "PronType", "PartType", "Polarity", "Compound", "Honors"]
UD_VAL = {"Sing": "singular", "Plur": "plural", "Dual": "dual", "Pres": "present", "Past": "past",
          "Pret": "past", "Ind": "indicative", "Sub": "subjunctive", "Imp": "imperative",
          "Inf": "infinitive", "Part": "participle", "Mid": "middle", "Pass": "passive", "Act": "active",
          "Masc": "masculine", "Fem": "feminine", "Neut": "neuter", "Nom": "nominative", "Acc": "accusative",
          "Gen": "genitive", "Dat": "dative", "Voc": "vocative", "Cmp": "comparative", "Sup": "superlative",
          "Neg": "negative", "Rel": "relative", "Dem": "demonstrative", "Prs": "personal", "Int": "interrogative",
          "Aor": "aorist", "Imperf": "imperfect", "Perf": "perfect", "Pqp": "pluperfect", "Fut": "future",
          "Opt": "optative", "Abl": "ablative", "Ger": "gerund",
          # Vedic Sanskrit
          "Ins": "instrumental", "Loc": "locative", "Gdv": "gerundive",
          # Akkadian verb stems and the stative
          "G": "G-stem (basic)", "D": "D-stem (doubled)", "Š": "Š-stem (causative)", "N": "N-stem (passive)",
          "Gtn": "Gtn-stem (repeated)", "Dt": "Dt-stem (passive of the D-stem)", "Precative": "precative (a wish)",
          "Stative": "stative", "Cnd": "conditional",
          # Biblical Hebrew (OSHB)
          "Qal": "qal stem", "Niphal": "niphal stem", "Piel": "piel stem", "Pual": "pual stem",
          "Hiphil": "hiphil stem", "Hophal": "hophal stem", "Hithpael": "hithpael stem",
          "Qatal": "perfect (qatal)", "Weqatal": "sequential perfect (weqatal)", "Yiqtol": "imperfect (yiqtol)",
          "Wayyiqtol": "narrative past (wayyiqtol)", "Cohortative": "cohortative", "Jussive": "jussive",
          "PartAct": "active participle", "PartPass": "passive participle", "InfAbs": "infinitive absolute",
          "InfCons": "infinitive construct", "Abs": "absolute state", "Cons": "construct state",
          "Det": "determined", "Both": "masculine or feminine", "Com": "common gender",
          "Obj": "direct-object marker", "Art": "definite article", "Aff": "affirmation", "Exh": "exhortation",
          "Suffix": "suffixed pronoun"}


# Case values decoded on their own: Com is "common gender" elsewhere (Hebrew) but "comitative" as a case
CASE_VAL = {"Poss": "possessive-adjectival", "Com": "comitative", "Erg": "ergative", "Equ": "equative", "Ter": "terminative",
            "Abs": "absolutive", "All": "allative", "Abl": "ablative", "Loc": "locative", "Dir": "directive"}


ASPECT_VAL = {"Perf": "perfect", "Imp": "imperfective", "Prog": "progressive", "Hab": "habitual",
              "Prosp": "prospective", "Iter": "iterative"}


def _decode_ud(tag: str) -> str:
    """'VERB|Mood=Ind|Number=Sing|Person=3|Tense=Pres' -> 'verb, 3rd person, singular, present, indicative'."""
    pos, *feats = tag.split("|")
    fd = dict(f.split("=", 1) for f in feats if "=" in f)
    parts = [UD_POS.get(pos, pos.lower())]
    for k in UD_ORDER:
        v = fd.get(k)
        if not v or v == "Fin":
            continue
        if k == "Case" and v in CASE_VAL:      # case names that clash with other features' values
            parts.append(CASE_VAL[v])
        elif k == "Aspect":                    # Imp is imperfective here, not imperative
            parts.append(ASPECT_VAL.get(v, v.lower() + " aspect"))
        elif k == "NounClass":                 # Bantu noun classes, Bleek-Meinhof numbering
            parts.append("class " + v[5:] if v.startswith("Bantu") else v)
        elif k == "Mutation":                  # Celtic-style initial mutation (Sindarin aear from gaear)
            parts.append(v.lower() + " mutation")
        elif k == "Possessive":                # a possessive suffix carried on the noun (Quenya máryat)
            parts.append("with possessive suffix '" + v.lower() + "'")
        elif k == "Person":
            parts.append({"1": "1st person", "2": "2nd person", "3": "3rd person"}.get(v, v))
        elif k == "Honors":                    # Japanese honorifics: whom the word honors, with Polite
            who = v.replace("_", " ")
            parts.append({"Humb": "humble, honors ", "Form": "polite to "}.get(fd.get("Polite"), "honors ") + who)
        elif k == "Compound" and v == "Yes":
            parts.append("first member of a compound")
        elif k == "Reflex" and v == "Yes":
            parts.append("reflexive")
        else:
            parts.append(UD_VAL.get(v, v.lower()))
    return ", ".join(parts)


def decode_morph(tag: str) -> str:
    """AGDT 9-position postag, or a UD 'UPOS|Feat=Val' string -> readable English."""
    if tag and " + " in tag:          # one printed word carrying two treebank words
        return " + ".join(decode_morph(t) for t in tag.split(" + "))
    if tag and ("|" in tag or tag.isupper()):
        return _decode_ud(tag)
    if not tag or len(tag) < 9:
        return ""
    parts = [POS.get(tag[0], tag[0])]
    for i, table in enumerate(FIELDS[1:], start=1):
        v = tag[i]
        if v != "-" and v in table:
            parts.append(table[v])
    # reorder for readability: pos, person, number, tense, mood, voice, gender, case, degree
    return ", ".join(parts)


def load_lines(tb_path: Path, book: int, first: int, last: int) -> dict[str, list[dict]]:
    """Return {'1.1': [word, ...]} for the requested lines, punctuation dropped."""
    want = {f"{book}.{n}" for n in range(first, last + 1)}
    out: dict[str, list[dict]] = {k: [] for k in sorted(want, key=lambda s: int(s.split('.')[1]))}
    started = False
    for _, el in ET.iterparse(tb_path):
        if el.tag != "sentence":
            continue
        hit = False
        cites = set()
        for w in el.findall("word"):
            cite = (w.get("cite") or "").rsplit(":", 1)[-1]
            cites.add(cite)
            if cite in want and not (w.get("postag") or "").startswith("u"):
                out[cite].append({
                    "sentence": el.get("id"), "word": w.get("id"), "form": w.get("form"),
                    "lemma": w.get("lemma"), "postag": w.get("postag"),
                    "relation": w.get("relation"), "head": w.get("head"),
                })
                hit = True
        if hit:
            started = True
        elif started and (cites - {""}) and not cites & want:
            break           # past the lines asked for; a sentence of stray punctuation (Odyssey 9.408) or one
                            # whose words carry no citation (Odyssey 9.521-535) stands inside them and is passed over
        el.clear()
    return out


def comparable(form: str) -> str:
    s = normalize_elision(form)
    for p in PUNCT:
        s = s.replace(p, "")
    return ud.normalize("NFC", s).lower()


def reconcile(edition_tokens: list[str], tb_words: list[dict]) -> tuple[list[dict | None], list[str]]:
    """Pair edition tokens with treebank words in order. Returns pairs and failure classes."""
    failures: list[str] = []
    if len(edition_tokens) != len(tb_words):
        # the treebank splits some words the edition prints as one (οὐδʼ = οὐ + δ̓, μηδʼ = μη + δ̓):
        # rejoin a pair whose forms make up the edition word, and fail only if the counts still differ
        merged, j = [], 0
        for t in edition_tokens:
            if j + 1 < len(tb_words) and comparable(t) != comparable(tb_words[j]["form"]) \
                    and comparable(t) == comparable(tb_words[j]["form"]) + comparable(tb_words[j + 1]["form"]):
                a, b = tb_words[j], tb_words[j + 1]
                merged.append(dict(a, form=a["form"] + b["form"], word=f"{a['word']}+{b['word']}",
                                   enclitic={"form": "-" + b["form"], "lemma": b["lemma"], "morph": b["postag"]}))
                j += 2
            elif j < len(tb_words):
                merged.append(tb_words[j]); j += 1
        if len(merged) == len(edition_tokens) and j == len(tb_words):
            tb_words = merged
        else:
            failures.append(f"count-mismatch:{len(edition_tokens)}vs{len(tb_words)}")
            return [None] * len(edition_tokens), failures
    pairs: list[dict | None] = []
    for t, w in zip(edition_tokens, tb_words):
        if comparable(t) != comparable(w["form"]):
            failures.append(f"form-mismatch:{t}|{w['form']}")
        pairs.append(w)
    return pairs, failures


# ---------------------------------------------------------------- stream treebanks (LDT)
# The Latin Dependency Treebank carries no per-word citation, only a sentence-level
# `subdoc` range like "1.2-1.4". We read the sentences that overlap the passage as one word
# stream and walk it against the edition, handling enclitics the treebank splits off.
ENCLITIC_LEMMAS = {"que", "ve", "-que", "-ve"}


def _range(subdoc: str) -> tuple[tuple[int, int], tuple[int, int]] | None:
    try:
        a, b = subdoc.split("-") if "-" in subdoc else (subdoc, subdoc)
        (ab, al), (bb, bl) = (tuple(int(x) for x in a.split(".")), tuple(int(x) for x in b.split(".")))
        return (ab, al), (bb, bl)
    except ValueError:
        return None


def load_stream(tb_path: Path, book: int, first: int, last: int) -> list[dict]:
    words: list[dict] = []
    started = False
    for _, el in ET.iterparse(tb_path):
        if el.tag != "sentence":
            continue
        r = _range(el.get("subdoc") or "")
        hit = r is not None and r[0] <= (book, last) and r[1] >= (book, first)
        if hit:
            started = True
            for w in el.findall("word"):
                if (w.get("postag") or "").startswith("u"):
                    continue
                words.append({"sentence": el.get("id"), "word": w.get("id"), "form": w.get("form"),
                              "lemma": w.get("lemma"), "postag": w.get("postag"),
                              "relation": w.get("relation"), "head": w.get("head"), "span": r})
        elif started:
            break
        el.clear()
    return words


def load_parts(work_dir: Path, parts: list[dict], book: int, first: int, last: int) -> list[dict]:
    """The word stream of a book whose treebank comes in several files (`treebank.parts`: {id, file, book,
    first, last}, in the order of the lines). The manifest says which lines a file holds, so every sentence of it
    is read and its own citation is not used (Harrington's trees cite "1.1-7" and "1.1-1.7" alike). Left out:
    punctuation, words the annotators supply (an insertion_id, or a form in brackets) and quotation marks set
    apart with no parse. A tag may write an empty place as `_`; it is read as `-`."""
    words: list[dict] = []
    for part in parts:
        if part["book"] != book or part["last"] < first or part["first"] > last:
            continue
        for el in ET.parse(work_dir / part["file"]).getroot().iter("sentence"):
            for w in el.findall("word"):
                form, tag = w.get("form") or "", (w.get("postag") or "").replace("_", "-")
                if tag.startswith("u") or w.get("insertion_id") or not re.search(r"[^\W\d_]", form) or form[0] in "[(":
                    continue
                words.append({"sentence": f"{part['id']}:{el.get('id')}", "word": w.get("id"), "form": form.strip("“”‘’\""),
                              "lemma": w.get("lemma") or "", "postag": tag or "---------",
                              "relation": w.get("relation"), "head": w.get("head"),
                              "span": ((book, part["first"]), (book, part["last"]))})
    return words


def load_agdt_stream(tb_path: Path) -> list[dict]:
    """Every word of an AGDT file in order, punctuation dropped, for a work matched as one run of words
    (`treebank.format: agdt-stream`). The form is made comparable with a printed edition's (the elision
    mark normalized), so the stream reconciler can pair them; the citation the treebank gives the word
    is kept as `cite`."""
    words: list[dict] = []
    for _, el in ET.iterparse(tb_path):
        if el.tag != "sentence":
            continue
        for w in el.findall("word"):
            # punctuation, and the nodes the annotators insert for a word left unsaid ("[0]", insertion_id)
            if (w.get("postag") or "").startswith("u") or not w.get("form") or w.get("insertion_id") \
                    or re.fullmatch(r"\[\d+\]", w.get("form")):
                continue
            # a mark cut off its word (the apostrophe of 'δόκουν) and left without a parse
            if not re.search(r"[^\W\d_]", w.get("form")) and not (w.get("postag") or "").strip("-"):
                continue
            words.append({"sentence": el.get("id"), "word": w.get("id"), "form": comparable(w.get("form")),
                          "printed": w.get("form"), "lemma": w.get("lemma"), "postag": w.get("postag"),
                          "relation": w.get("relation"), "head": w.get("head"),
                          "cite": (w.get("cite") or "").rsplit(":", 1)[-1]})
        el.clear()
    return words


def stream_covers(stream: list[dict], book: int, line: int) -> bool:
    """Whether any treebank sentence in the stream cites this line. The LDT annotates selections
    (Metamorphoses 1.1-9, then 1.163-287 and 1.291-778), so a line in a gap must take no words, or the
    next selection's words are paired with the lines before it."""
    return any(w["span"][0] <= (book, line) <= w["span"][1] for w in stream if w.get("span"))


def resync_line(tokens: list[str], stream: list[dict], cursor: int, window: int = 60) -> tuple[int, str | None]:
    """Re-anchor the stream at the start of a line. Where the two texts differ by more than the few words
    reconcile_stream skips (Perseus lat2 prints a doublet line at Met. 1.546 that the LDT's text lacks), the
    cursor is left in the wrong place for every line after. If the line's first two words do not stand at
    the cursor, look for them as consecutive treebank words within `window` words ahead, then behind, and
    move there. Returns the cursor and a failure note, or None when nothing moved."""
    words = [_norm(comparable(t)).strip(_EDGE) for t in tokens if _letters(t)]
    if len(words) < 2 or cursor >= len(stream):
        return cursor, None
    at = lambda c: 0 <= c and c + 1 < len(stream) and _norm(stream[c]["form"]) == words[0] \
        and _norm(stream[c + 1]["form"]) == words[1]
    if at(cursor) or _norm(stream[cursor]["form"]) == words[0]:
        return cursor, None
    for d in list(range(1, window + 1)) + [-d for d in range(1, window + 1)]:
        if at(cursor + d):
            return cursor + d, f"stream-resync:{d:+d} words at {words[0]} {words[1]}"
    return cursor, None


def _bare(lemma: str) -> str:
    import re
    return re.sub(r"\d+$", "", lemma or "")


def _norm(form: str) -> str:
    return ud.normalize("NFC", (form or "").lower().strip("-"))   # GLAUx splits crasis as τ- + αὐτὸν


def _letters(s: str) -> str:
    return "".join(c for c in ud.normalize("NFD", (s or "").lower()) if c.isalpha() and not ud.combining(c))


def _crasis(tok: str, first: str, second: str) -> bool:
    """A printed crasis (κἀκεῖνα) against GLAUx's split (κ- + ἐκεῖνα): the first part's consonants begin
    the word, and the second part's letters after its first vowel end it; where that vowel opens a diphthong the
    whole diphthong merges (ἐγᾦμαι = ἐγώ- + οἶμαι)."""
    t, a, b = _letters(tok), _letters(first), _letters(second)
    # before a rough breathing the consonant is the aspirate, and the second word may be as short as the
    # article (χὠ = κ- + ὁ, χαἰ = κ- + αἱ, κἀκ = κ- + ἐκ)
    rough = {"κ": "χ", "τ": "θ"}.get(a)
    if rough and t.startswith(rough):
        a = rough
    if len(a) == 1 and 1 <= len(b) <= 2:
        return t.startswith(a) and t.endswith(b[1:]) and len(a) < len(t) <= len(a) + len(b) + 1
    tail = t.endswith(b[1:]) or (len(b) > 3 and b[1] in "ιυ" and t.endswith(b[2:]))
    return bool(a) and t.startswith(a) and len(b) > 2 and tail and len(t) <= len(a) + len(b) + 1   # τοὐναντίον = τ- + ἐναντίον


_EDGE = "ʽʼ·’‘“”᾿῾\u00a0 ;,.:!?—"


def reconcile_stream(tokens: list[str], stream: list[dict], cursor: int) -> tuple[list[dict | None], list[str], int]:
    """Match edition tokens against the treebank stream from `cursor`. Returns pairs, failures, new cursor.

    Handles: exact match; a host plus an enclitic the treebank split off, in either order
    (primaque = que + prima; nec = c + ne). The host keeps lemma and morph; the enclitic is
    recorded beside it."""
    pairs: list[dict | None] = []
    fails: list[str] = []
    for i, tok in enumerate(tokens):
        t = _norm(comparable(tok))
        w0 = stream[cursor] if cursor < len(stream) else None
        w1 = stream[cursor + 1] if cursor + 1 < len(stream) else None
        if w0 and _norm(w0["form"]) != t and _norm(w0["form"]) == t.strip(_EDGE):
            t = t.strip(_EDGE)        # quotation marks, or a stop, printed against the word: the word is the treebank's
        if not _letters(tok) and not (w0 and _norm(w0["form"]) == t):
            # an editorial sign printed as a word (the obelus †): the treebank has no word for it, and it
            # must not take one, or every word after it is paired one place off
            fails.append(f"form-mismatch:{tok}|(sign)")
            pairs.append(None)
            continue
        if w0 and _norm(w0["form"]) != t:
            # resynchronise after a difference between the two texts: the treebank has up to three words the
            # edition lacks (skip them), or the edition has a word the treebank lacks (take none)
            k = next((k for k in (1, 2, 3) if cursor + k < len(stream) and _norm(stream[cursor + k]["form"]) == t), 0)
            nxt = _norm(comparable(tokens[i + 1])) if i + 1 < len(tokens) else None
            joined = w1 and (_norm(w0["form"]) + _norm(w1["form"]) == t or _norm(w1["form"]) + _norm(w0["form"]) == t
                             or ((w0["form"] or "").endswith("-") and _crasis(t, w0["form"], w1["form"])))
            if not joined and k and nxt != _norm(w0["form"]):
                fails.append(f"treebank-extra:{' '.join(stream[cursor + j]['form'] for j in range(k))}")
                cursor += k
                w0 = stream[cursor]
                w1 = stream[cursor + 1] if cursor + 1 < len(stream) else None
            elif not joined and not k and nxt is not None and nxt == _norm(w0["form"]):
                fails.append(f"form-mismatch:{tok}|(none)")
                pairs.append(None)
                continue
        if w0 and _norm(w0["form"]) == t:
            pairs.append(dict(w0, lemma=_bare(w0["lemma"]), ref=f"{w0['sentence']}/{w0['word']}"))
            cursor += 1
            continue
        if w0 and w1 and (w0["form"] or "").endswith("-") and _crasis(t, w0["form"], w1["form"]):
            # GLAUx splits crasis as κ- + ἐκεῖνα; the vowels merge (κἀκεῖνα, τἆλλα), so the parts do not
            # concatenate to the printed word. Recorded as the joined pair is (the first part is the host).
            pairs.append(dict(w0, lemma=_bare(w0["lemma"]), ref=f"{w0['sentence']}/{w0['word']}+{w1['word']}",
                              enclitic={"form": "-" + _norm(w1["form"]), "lemma": _bare(w1["lemma"]), "morph": w1["postag"]}))
            cursor += 2
            continue
        if w0 and w1:
            a, b = _norm(w0["form"]), _norm(w1["form"])
            blank = [not (x["postag"] or "").strip("-") and not (x["lemma"] or "").strip() for x in (w0, w1)]
            if a + b == t and blank[0] != blank[1]:
                # one word its edition divides at the end of a line (ἀν- / τίπορον): the treebank parses one
                # part and leaves the other blank, so the parse is the whole word's and nothing is an enclitic
                host = w1 if blank[0] else w0
                pairs.append(dict(host, lemma=_bare(host["lemma"]), ref=f"{w0['sentence']}/{w0['word']}+{w1['word']}"))
                cursor += 2
                continue
            for x, y in ((w0, w1), (w1, w0)):
                if _norm(x["form"]) + _norm(y["form"]) == t:
                    # host = the part that is not a -que/-ve enclitic; `nec` (c + ne) keeps ne
                    enc, host = (x, y) if _bare(x["lemma"]) in ENCLITIC_LEMMAS else (y, x)
                    if _bare(host["lemma"]) in ENCLITIC_LEMMAS:
                        host, enc = x, y
                    pairs.append(dict(host, lemma=_bare(host["lemma"]),
                                      ref=f"{x['sentence']}/" + "+".join(sorted((x["word"], y["word"]), key=int)),
                                      enclitic={"form": "-" + _norm(enc["form"]) if _norm(enc["form"]) != "c" else "-c(e)",
                                                "lemma": _bare(enc["lemma"]), "morph": enc["postag"]}))
                    cursor += 2
                    break
            else:
                fails.append(f"form-mismatch:{tok}|{w0['form']}")
                pairs.append(None)
                cursor += 1
            continue
        fails.append(f"stream-exhausted:{tok}")
        pairs.append(None)
    return pairs, fails, cursor


# ---------------------------------------------------------------- CoNLL-U (UD) treebanks
def load_conllu_text(path: Path, text_id: str, first: int, last: int) -> dict[int, dict]:
    """Sentences of one text in a UD file whose sent_id looks like '<text_id>,<n>.<global>'.
    Returns {n: {"sent_id", "text", "rows": [ {id, form, lemma, upos, feats} ]}} for first..last."""
    import re
    out: dict[int, dict] = {}
    cur: dict | None = None
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if line.startswith("# sent_id = "):
                sid = line[len("# sent_id = "):].strip()
                m = re.match(re.escape(text_id) + r",(\d+)\.", sid)
                cur = None
                if m and first <= int(m.group(1)) <= last:
                    cur = {"sent_id": sid, "text": "", "rows": []}
                    out[int(m.group(1))] = cur
            elif cur is not None and line.startswith("# text = "):
                cur["text"] = line[len("# text = "):]
            elif cur is not None and line and not line.startswith("#"):
                c = line.split("\t")
                if "-" in c[0] or "." in c[0]:
                    continue                       # multiword ranges and empty nodes
                cur["rows"].append({"id": c[0], "form": c[1], "lemma": c[2], "upos": c[3], "feats": c[5],
                                    "misc": c[9] if len(c) > 9 else "_"})
    return out


def conllu_tokens(rows: list[dict], sent_id: str) -> tuple[list[str], list[str | None], list[dict], list[str | None]]:
    """Surfaces, trailing punctuation, treebank pairs and leading punctuation for one sentence.
    Punctuation rows attach to the word before them; punctuation before the first word (an opening
    quotation mark) attaches to the word after it, so it never becomes a token of its own."""
    surfaces: list[str] = []
    puncts: list[str | None] = []
    leads: list[str | None] = []
    pairs: list[dict] = []
    pending = ""
    for r in rows:
        if r["upos"] == "PUNCT":
            if surfaces:
                puncts[-1] = (puncts[-1] or "") + r["form"]
            else:
                pending += r["form"]
            continue
        feats = "" if r["feats"] in ("_", "") else "|" + r["feats"]
        surfaces.append(r["form"])
        puncts.append(None)
        leads.append(pending or None)
        pending = ""
        pair = {"lemma": r["lemma"], "postag": r["upos"] + feats, "ref": f"{sent_id}/{r['id']}"}
        # some treebanks (Kyoto Classical Chinese) carry an English gloss in MISC
        for kv in (r.get("misc") or "_").split("|"):
            if kv.startswith("Gloss="):
                pair["tbgloss"] = "-".join(kv[len("Gloss="):].split())
        pairs.append(pair)
    return surfaces, puncts, pairs, leads


# ---------------------------------------------------------------- MorphGNT (Greek New Testament)
MG_POS = {"N-": "NOUN", "V-": "VERB", "RA": "DET", "C-": "CCONJ", "P-": "ADP", "D-": "ADV",
          "A-": "ADJ", "RP": "PRON", "RR": "PRON", "RD": "PRON", "RI": "PRON", "X-": "PART", "I-": "INTJ"}
MG_PRONTYPE = {"RP": "Prs", "RR": "Rel", "RD": "Dem", "RI": "Int"}
MG_TENSE = {"P": "Pres", "I": "Imperf", "F": "Fut", "A": "Aor", "X": "Perf", "Y": "Pqp"}
MG_VOICE = {"A": "Act", "M": "Mid", "P": "Pass"}
MG_MOOD = {"I": ("Mood", "Ind"), "D": ("Mood", "Imp"), "S": ("Mood", "Sub"), "O": ("Mood", "Opt"),
           "N": ("VerbForm", "Inf"), "P": ("VerbForm", "Part")}
MG_CASE = {"N": "Nom", "G": "Gen", "D": "Dat", "A": "Acc", "V": "Voc"}
MG_NUM = {"S": "Sing", "P": "Plur"}
MG_GEN = {"M": "Masc", "F": "Fem", "N": "Neut"}
MG_DEG = {"C": "Cmp", "S": "Sup"}


def morphgnt_to_ud(pos: str, parse: str) -> str:
    """MorphGNT 'V- 3IAI-S--' -> 'VERB|Mood=Ind|Number=Sing|Person=3|Tense=Imperf|Voice=Act'."""
    feats: dict[str, str] = {}
    p = parse.ljust(8, "-")
    if p[0] in "123":
        feats["Person"] = p[0]
    if p[1] in MG_TENSE:
        feats["Tense"] = MG_TENSE[p[1]]
    if p[2] in MG_VOICE:
        feats["Voice"] = MG_VOICE[p[2]]
    if p[3] in MG_MOOD:
        k, v = MG_MOOD[p[3]]
        feats[k] = v
    if p[4] in MG_CASE:
        feats["Case"] = MG_CASE[p[4]]
    if p[5] in MG_NUM:
        feats["Number"] = MG_NUM[p[5]]
    if p[6] in MG_GEN:
        feats["Gender"] = MG_GEN[p[6]]
    if p[7] in MG_DEG:
        feats["Degree"] = MG_DEG[p[7]]
    if pos in MG_PRONTYPE:
        feats["PronType"] = MG_PRONTYPE[pos]
    upos = MG_POS.get(pos, "X")
    return upos + "".join(f"|{k}={v}" for k, v in sorted(feats.items()))


def load_morphgnt(path: Path, chapter: int, first: int, last: int) -> dict[int, list[dict]]:
    """{verse: [ {text, word, lemma, postag, ref} ]} for one chapter's verses first..last."""
    out: dict[int, list[dict]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        c = line.split(" ")
        if len(c) < 7:
            continue
        bcv = c[0]
        ch, vs = int(bcv[2:4]), int(bcv[4:6])
        if ch != chapter or not first <= vs <= last:
            continue
        rows = out.setdefault(vs, [])
        # SBLGNT marks variant readings with ⸀⸁⸂⸃⸄⸅; they are apparatus signs, not text
        rows.append({"text": re.sub("[\u2e00-\u2e05]", "", c[3]), "word": re.sub("[\u2e00-\u2e05]", "", c[4]), "lemma": c[6], "postag": morphgnt_to_ud(c[1], c[2]),
                     "ref": f"{bcv}/{len(rows) + 1}"})
    return out


# ---------------------------------------------------------------- OSHB (Open Scriptures Hebrew Bible)
OSHB_PREFIX = {"b": ("בְּ", "in"), "c": ("וְ", "and"), "d": ("הַ", "the"), "k": ("כְּ", "like"),
               "l": ("לְ", "to"), "m": ("מִ", "from"), "s": ("שֶׁ", "which"), "i": ("הֲ", "is it?")}
OSHB_STEM = {"q": "Qal", "N": "Niphal", "p": "Piel", "P": "Pual", "h": "Hiphil", "H": "Hophal",
             "t": "Hithpael", "o": "Polel", "O": "Polal", "r": "Hithpolel", "m": "Poel", "M": "Poal",
             "Q": "QalPassive", "l": "Pilpel"}
# the same letters mean other stems when the parsing string is prefixed A (Aramaic): OSHM code table
OSHB_STEM_A = {"q": "Peal", "Q": "Peil", "u": "Hithpeel", "p": "Pael", "P": "Ithpaal", "M": "Hithpaal", "a": "Aphel",
               "h": "Haphel", "s": "Saphel", "e": "Shaphel", "H": "Hophal", "i": "Ithpeel", "t": "Hishtaphel",
               "v": "Ishtaphel", "w": "Hithaphel", "o": "Polel", "z": "Ithpoel", "r": "Hithpolel", "f": "Hithpalpel",
               "b": "Hephal", "c": "Tiphel", "m": "Poel", "l": "Palpel", "L": "Ithpalpel", "O": "Ithpolel", "G": "Ittaphal"}
OSHB_CONJ = {"p": "Qatal", "q": "Weqatal", "i": "Yiqtol", "w": "Wayyiqtol", "h": "Cohortative",
             "j": "Jussive", "v": "Imperative", "r": "PartAct", "s": "PartPass", "a": "InfAbs", "c": "InfCons"}
OSHB_GEN = {"m": "Masc", "f": "Fem", "b": "Both", "c": "Com"}
OSHB_NUM = {"s": "Sing", "p": "Plur", "d": "Dual"}
OSHB_STATE = {"a": "Abs", "c": "Cons", "d": "Det"}
OSHB_PART = {"o": ("PART", "Obj"), "d": ("DET", "Art"), "n": ("PART", "Neg"), "i": ("PART", "Int"),
             "r": ("PRON", "Rel"), "m": ("PRON", "Dem"), "a": ("PART", "Aff"), "e": ("PART", "Exh"),
             "j": ("INTJ", None)}


def oshb_to_ud(seg: str, lang: str = "H") -> str:
    """One OSHB morph segment ('Vqw3ms', 'Ncfsa', 'To', 'R') -> a UD-style string. `lang` is the
    parsing string's language prefix, H (Hebrew) or A (Aramaic): the verb-stem letters differ.
    Membership tests use tuples, not strings: "" in "123" is True, and a short segment (a pronoun
    with no person, Dan. 8) then indexed past its end (pin 167)."""
    pos, rest = seg[:1], seg[1:]
    f: dict[str, str] = {}
    if pos == "V":
        f["Stem"] = (OSHB_STEM_A if lang == "A" else OSHB_STEM).get(rest[:1], rest[:1])
        conj = rest[1:2]
        f["Conj"] = OSHB_CONJ.get(conj, conj)
        tail = rest[2:]
        if conj in ("r", "s"):                      # participle: gender, number, state
            g, n, st = (tail + "---")[:3]
        elif conj in ("a", "c"):                    # infinitive
            g = n = st = "-"
        else:                                 # finite: person, gender, number
            if tail[:1] in ("1", "2", "3"):
                f["Person"] = tail[0]
            g, n, st = (tail[1:] + "---")[0], (tail[1:] + "---")[1], "-"
        if g in OSHB_GEN: f["Gender"] = OSHB_GEN[g]
        if n in OSHB_NUM: f["Number"] = OSHB_NUM[n]
        if st in OSHB_STATE: f["State"] = OSHB_STATE[st]
        upos = "VERB"
    elif pos in ("N", "A"):
        kind = rest[:1]
        upos = "PROPN" if (pos == "N" and kind == "p") else ("NUM" if pos == "A" and kind in ("c", "o") else
                                                            "NOUN" if pos == "N" else "ADJ")
        g, n, st = (rest[1:] + "---")[:3]
        if g in OSHB_GEN: f["Gender"] = OSHB_GEN[g]
        if n in OSHB_NUM: f["Number"] = OSHB_NUM[n]
        if st in OSHB_STATE: f["State"] = OSHB_STATE[st]
    elif pos == "P":
        upos = "PRON"
        f["PronType"] = {"d": "Dem", "f": "Ind", "i": "Int", "p": "Prs", "r": "Rel"}.get(rest[:1], rest[:1])
        tail = rest[1:]
        if tail[:1] in ("1", "2", "3"):
            f["Person"] = tail[0]; tail = tail[1:]
        if tail[:1] in OSHB_GEN: f["Gender"] = OSHB_GEN[tail[0]]
        if tail[1:2] in OSHB_NUM: f["Number"] = OSHB_NUM[tail[1]]
    elif pos == "T":
        upos, pt = OSHB_PART.get(rest[:1], ("PART", None))
        if pt: f["PartType"] = pt
    elif pos == "S":
        upos = "PRON"
        f["PronType"] = "Suffix"
        tail = rest[1:]
        if tail[:1] in ("1", "2", "3"): f["Person"] = tail[0]; tail = tail[1:]
        if tail[:1] in OSHB_GEN: f["Gender"] = OSHB_GEN[tail[0]]
        if tail[1:2] in OSHB_NUM: f["Number"] = OSHB_NUM[tail[1]]
    else:
        upos = {"C": "CCONJ", "D": "ADV", "R": "ADP"}.get(pos, "X")
    return upos + "".join(f"|{k}={v}" for k, v in sorted(f.items()) if v)


def load_strong_lexicon(path: Path) -> dict[str, dict]:
    """{ 'H7225': {'lemma': 'רֵאשִׁית', 'xlit': 'rêʼshîyth', 'def': 'first'} }"""
    ns = "{http://openscriptures.github.com/morphhb/namespace}"
    out: dict[str, dict] = {}
    for _, el in ET.iterparse(path):
        if el.tag != ns + "entry":
            continue
        w = el.find(ns + "w")
        d = el.find(f"{ns}meaning/{ns}def")
        out[el.get("id")] = {"lemma": (w.text or "") if w is not None else "",
                             "xlit": w.get("xlit") if w is not None else "",
                             "def": (d.text or "").strip() if d is not None else ""}
        el.clear()
    return out


# Strong's number -> the word read aloud for the divine name (the Masoretes' qere perpetuum):
# יְהוָה is pointed with the vowels of אֲדֹנָי, יֱהֹוִה with those of אֱלֹהִים. Each reading is split at its
# stressed syllable, where the written word's cantillation accent is placed so the stress carries over.
QERE_PERPETUUM = {"3068": ("אֲדֹנָ", "י"), "3069": ("אֱלֹהִ", "ים")}


def load_oshb(path: Path, book: str, chapter: int, first: int, last: int, lexicon: dict) -> dict[int, list[dict]]:
    """{verse: [ {word, punct, lemma, lexgloss, postag, prefixes, ref, silluq} ]} from OSHB OSIS XML."""
    import re
    ns = "{http://www.bibletechnologies.net/2003/OSIS/namespace}"
    root = ET.parse(path).getroot()
    out: dict[int, list[dict]] = {}
    for verse in root.iter(ns + "verse"):
        _, ch, vs = verse.get("osisID").split(".")
        if int(ch) != chapter or not first <= int(vs) <= last:
            continue
        rows: list[dict] = []
        for el in verse:
            tag = el.tag.replace(ns, "")
            if tag == "seg" and rows:
                rows[-1]["punct"] = (rows[-1].get("punct") or "") + (el.text or "")
                if el.get("type") == "x-sof-pasuq":
                    rows[-1]["silluq"] = True
                continue
            if tag == "note" and el.get("type") == "variant" and rows and rows[-1].get("ketiv"):
                # Ketiv and Qere: the text carries the consonants as written (type x-ketiv, unpointed);
                # the margin reading, pointed, follows in a variant note. The reading is what is sounded.
                q = el.find(f"{ns}rdg/{ns}w")
                if q is not None and q.text:
                    rows[-1]["qere"] = q.text.replace("/", "")
                continue
            if tag != "w":
                continue
            ketiv = el.get("type") == "x-ketiv"
            # the word's whole text: a scribal mark inside it (<seg type="x-large"> for the enlarged
            # ayin and dalet of the Shema) holds letters that el.text alone would drop
            wtext = "".join(el.itertext())
            lem_parts = el.get("lemma", "").split("/")
            morph = el.get("morph", "")
            mlang = morph[:1] if morph[:1] in "HA" else "H"
            morph_parts = morph[1:].split("/") if morph[:1] in "HA" else morph.split("/")
            text_parts = wtext.split("/")
            prefixes, main_i = [], None
            for k, lp in enumerate(lem_parts):
                if re.match(r"^\d", lp.strip()):
                    main_i = k
                    break
                pf = OSHB_PREFIX.get(lp.strip(), (lp, lp))
                prefixes.append({"form": text_parts[k] if k < len(text_parts) else pf[0],
                                 "gloss": pf[1], "morph": oshb_to_ud(morph_parts[k], mlang) if k < len(morph_parts) else ""})
            if main_i is None and prefixes:
                # a preposition carrying a pronoun suffix (בּוֹ 'in it', לָהֶם 'to them'): OSHB gives
                # only the prefix lemma (b, l), so the preposition itself is the word
                pf = prefixes.pop()
                rows.append({"word": wtext.replace("/", ""),
                             "lemma": OSHB_PREFIX.get(lem_parts[-1].strip(), (lem_parts[-1],))[0],
                             "lexgloss": pf["gloss"], "strong": None,
                             "postag": oshb_to_ud(morph_parts[len(lem_parts) - 1], mlang) if len(lem_parts) - 1 < len(morph_parts) else "ADP",
                             "prefixes": prefixes, "ketiv": ketiv,
                             "ref": f"{verse.get('osisID')}/{el.get('id')}"})
                continue
            num = re.match(r"(\d+)", lem_parts[main_i]).group(1) if main_i is not None else None
            lex = lexicon.get(f"H{num}", {}) if num else {}
            main_morph = morph_parts[main_i] if main_i is not None and main_i < len(morph_parts) else ""
            rows.append({"word": wtext.replace("/", ""),
                         "lemma": lex.get("lemma") or (f"H{num}" if num else ""),
                         "lexgloss": lex.get("def") or None,
                         "strong": f"H{num}" if num else None,
                         "postag": oshb_to_ud(main_morph, mlang) if main_morph else "X",
                         "prefixes": prefixes, "ketiv": ketiv,
                         "ref": f"{verse.get('osisID')}/{el.get('id')}"})
            if num in QERE_PERPETUUM:
                # the divine name is written with the vowels of the word read in its place (qere
                # perpetuum): the reading is sounded. After a prefix the reading's first vowel, the
                # hateph under its aleph, is the one the scribes already wrote under the prefix
                # (לַיהוָה = la + ʾdōnāy, לֵיהוִה = lē + ʾlōhîm): the reading is the prefix as written,
                # then the word with that hateph dropped (pin 167)
                head, tail = QERE_PERPETUUM[num]
                # the accents, and the meteg with which the Leningrad text writes a verse-final silluq
                accents = "".join(c for c in wtext.split("/")[-1] if "\u0591" <= c <= "\u05AE" or c == "\u05BD")
                if prefixes:
                    head = "".join(pf["form"] for pf in prefixes) + head.replace("\u05B2", "", 1).replace("\u05B1", "", 1)
                rows[-1]["qere"] = head + accents + tail
                rows[-1]["perpetuum"] = True
        out[int(vs)] = rows
    return out


def load_conllu_prefix(path: Path, prefix: str) -> dict[int, dict]:
    """Sentences whose sent_id starts with `prefix`, numbered 1.. in file order (e.g. the lines of
    one poem in the Kyoto Classical Chinese treebank: KR4h0169_233_par1_1-5, _6-10, ...)."""
    out: dict[int, dict] = {}
    cur: dict | None = None
    n = 0
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if line.startswith("# sent_id = "):
                sid = line[len("# sent_id = "):].strip()
                cur = None
                if sid.startswith(prefix):
                    n += 1
                    cur = {"sent_id": sid, "text": "", "rows": []}
                    out[n] = cur
            elif cur is not None and line.startswith("# text = "):
                cur["text"] = line[len("# text = "):]
            elif cur is not None and line and not line.startswith("#"):
                c = line.split("\t")
                if "-" in c[0] or "." in c[0]:
                    continue
                cur["rows"].append({"id": c[0], "form": c[1], "lemma": c[2], "upos": c[3], "feats": c[5],
                                    "misc": c[9] if len(c) > 9 else "_"})
    return out


# ---------------------------------------------------------------- citation stream (Vedic treebank)
def load_conllu_citation(paths: list[Path], text: str, chapter: str) -> list[dict]:
    """Every word row of the sentences cited as `text` `chapter` (e.g. ṚV 1, 1), in file order,
    across the given files. The Vedic treebank splits and joins sentences without regard to verse
    boundaries, so the words are returned as one stream for the edition to consume in order."""
    import re as _re
    out: list[dict] = []
    for path in paths:
        block: list[str] = []
        with Path(path).open(encoding="utf-8") as f:
            for line in list(f) + [""]:
                line = line.rstrip("\n")
                if line:
                    block.append(line)
                    continue
                if not block:
                    continue
                meta = {m.group(1): m.group(2).strip() for l in block
                        if (m := _re.match(r"#\s*([\w_]+)\s*=\s*(.*)", l))}
                if meta.get("citation_text") == text and meta.get("citation_chapter") == chapter:
                    sid = meta.get("sent_id", "?")
                    for l in block:
                        if l.startswith("#"):
                            continue
                        c = l.split("\t")
                        if "-" in c[0] or "." in c[0]:
                            continue
                        misc = dict(kv.split("=", 1) for kv in c[9].split("|") if "=" in kv) if len(c) > 9 else {}
                        out.append({"form": c[1], "lemma": c[2], "upos": c[3], "feats": c[5],
                                    "ref": f"{sid}/{c[0]}", "unsandhied": misc.get("Unsandhied", c[1])})
                block = []
    return out


# ---------------------------------------------------------------- GLAUx (automatically parsed Greek)
def load_glaux(path: Path, subdocs: list[str], sentences: list[int] | None = None) -> list[dict]:
    """Words of the GLAUx sentences whose citation (subdoc) is in `subdocs`, in file order,
    punctuation dropped. GLAUx is AGDT-format XML parsed automatically (Keersmaekers, Pedalion
    project); its citations are strings such as '1.1', '2.1.3' or Bekker '1.980a'. A passage that
    begins or ends inside a subdoc names its first and last sentence ids in `sentences`."""
    want = set(subdocs)
    lo, hi = sentences if sentences else (None, None)
    words: list[dict] = []
    for _, el in ET.iterparse(path):
        if el.tag != "sentence":
            continue
        sid = int(el.get("id") or 0)
        if lo is not None and not lo <= sid <= hi:
            el.clear()
            continue
        if (el.get("subdoc") or "") in want:
            for w in el.findall("word"):
                # punctuation, and the empty placeholders GLAUx keeps for words the editor deletes
                if (w.get("postag") or "").startswith("u") or not w.get("form"):
                    continue
                words.append({"sentence": el.get("id"), "word": w.get("id"), "form": w.get("form"),
                              "lemma": w.get("lemma"), "postag": w.get("postag"),
                              "relation": w.get("relation"), "head": w.get("head")})
        el.clear()
    return words


# ---------------------------------------------------------------- verse-keyed UD (UD Italian-Old)
def load_conllu_verse(path: Path, token_prefix: str, verse_key: str = "Verso",
                      match: dict | None = None) -> dict[int, list[dict]]:
    """{verse number: [printed token]} for the UD rows whose MISC UniqueTokenId starts with
    `token_prefix` (e.g. 'OldItalian_Dante_Inferno-', the part before the sentence number) and whose
    MISC fields equal `match` (e.g. {'Canto': '1'}). A printed token is a plain word or a UD
    multiword token (Nel = in + il) with its words: {form, words: [{lemma, upos, feats}], ref}."""
    out: dict[int, list[dict]] = {}
    span_end, cur = 0, None
    with Path(path).open(encoding="utf-8") as f:
        for line in f:
            if not line.strip() or line.startswith("#"):
                span_end, cur = 0, None
                continue
            c = line.rstrip("\n").split("\t")
            misc = dict(kv.split("=", 1) for kv in c[9].split("|") if "=" in kv) if len(c) > 9 else {}
            uid = misc.get("UniqueTokenId", "")
            if not uid.startswith(token_prefix) or any(misc.get(k) != str(v) for k, v in (match or {}).items()):
                continue
            ref = "/".join(uid.rsplit("_", 1))
            verse = int(misc.get(verse_key, "0"))
            if "-" in c[0]:
                a, b = (int(x) for x in c[0].split("-"))
                cur = {"form": c[1], "words": [], "ref": ref}
                out.setdefault(verse, []).append(cur)
                span_end = b
                continue
            if "." in c[0]:
                continue
            word = {"lemma": c[2], "upos": c[3], "feats": c[5]}
            if cur is not None and int(c[0]) <= span_end:
                cur["words"].append(word)
                if int(c[0]) == span_end:
                    cur, span_end = None, 0
                continue
            out.setdefault(verse, []).append({"form": c[1], "words": [word], "ref": ref})
    return out
