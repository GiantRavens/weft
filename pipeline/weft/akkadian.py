"""Akkadian: sign readings -> cuneiform, and a hand normalization -> sound.

An Akkadian text reaches us as cuneiform signs. Scholars publish it in two further forms:
a transliteration, which names each sign by one of its readings (ša-me-e), and a normalization,
which writes the word as it is thought to have been said (šamê). Weft keeps all three:

  t    the edition's transliteration, verbatim (here R. F. Harper, 1904, with his conventions:
       superscript ilu for the divine determinative, no homophone indices, capitals for signs
       read as Sumerian words)
  sg   the signs as read today, in Oracc conventions (indices, {d} and {ki} for determinatives,
       capitals for logograms). Hand-entered, because Harper's readings do not always identify
       the sign: his u may be the sign U, Ú or Ù. The cuneiform row is generated from sg.
  n    the normalized Old Babylonian form, hand-entered. It drives the sound.

The cuneiform comes from a value table built from the Oracc Sign List (CC0), `build_sign_table`.
A reading the table does not know is reported as `sign-unmapped`, never guessed. A sensor counts
Harper's signs against the modern reading and reports `sign-count-differs-from-harper` where the
two analyses of the same line disagree (a personal-name wedge Harper leaves out, a sign he reads
as two). Where Harper writes a whole word for a logogram (mâtim, dârî) the count is not compared.

A work whose text comes from Oracc (`treebank.format: keyed`, as the Cyrus Cylinder) needs no `sg`: Oracc's own
transliteration names the signs. Its tokens carry `ref`, the Oracc word, through which `load_treebank` reads the
lemma, and the cuneiform row keeps the brackets of the edition ([ ] lost, ⸢ ⸣ damaged, x unread, … a gap).

Schemes
-------
ob-1750    Old Babylonian as it may have been spoken in Babylon around 1750 BC. Approximate
           throughout. Follows the view, argued by Streck and Kogan among others, that š was a
           plain s and the letters s, z, ṣ were affricates (ts, dz, ts'), and treats the
           "emphatic" ṭ, q, ṣ as ejectives. Both points are debated.
bab-540    Babylonian as it may have been read aloud in Babylon about 540 BC. Approximate. The rules, each with its
           source, stand above `_word_late`; docs/languages.md sets out the evidence.
classroom  The conventional reading of Assyriology classes: š as sh, emphatics as plain t, s,
           and a back q. A reading convention, not a claim about ancient speech.

Vowel length is written in the normalization (ā, and â for a vowel from contraction). Stress is
not written in cuneiform; both schemes place it by the rule of the modern grammars (Huehnergard,
A Grammar of Akkadian, stress section): a final syllable with a contracted vowel or with a long
vowel before a consonant takes the stress; otherwise the last heavy syllable before the final
one; otherwise the first. The rule is a scholarly inference.
"""
from __future__ import annotations

import re
import unicodedata as ud
from pathlib import Path

VERSION = "0.1"
SCRIPT_LABEL = "Script (cuneiform)"
SCRIPT_WORD = "cuneiform"
SHOW_TRANSLIT = True
TRANSLIT_LABEL = "Normalization"          # the normalization (n) is shown under the transliteration

DATA = Path(__file__).parent / "data" / "akk_osl_values.tsv"
OSL_COMMIT = "193cadfb13bccae6f1f36a8e100ce5660b9e1605"

LAYERS = {
    "script": {"src": f"weft.akkadian {VERSION}: cuneiform generated from the hand sign reading "
                      f"via the Oracc Sign List (CC0), commit {OSL_COMMIT[:7]}"},
    "translit": {"src": "Weft edition: hand-entered Old Babylonian normalization"},
    "signs": {"src": "Weft edition: hand sign reading in Oracc conventions, checked against the stele"},
}

# the provenance lines for a text read from Oracc (draft uses them where the treebank is keyed)
KEYED_LAYERS = {
    "script": {"src": f"weft.akkadian {VERSION}: cuneiform generated from the Oracc transliteration "
                      f"via the Oracc Sign List (CC0), commit {OSL_COMMIT[:7]}; brackets as in the transliteration"},
    "translit": {"src": "Weft edition: normalization, from the one in Oracc, corrected"},
    "signs": {"src": "the Oracc transliteration, damage marks removed"},
}
WANTS_TOKEN = True                        # phonemize reads `end` from the edition token

# ---------------------------------------------------------------- sign table
SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def _key(value: str) -> str:
    """Lookup form of a sign reading: lower case, index digits as subscripts, h for ḫ, ʾ for aleph."""
    v = ud.normalize("NFC", value.strip()).lower().translate(SUB)
    return v.replace("ḫ", "h").replace("’", "ʾ").replace("'", "ʾ").rstrip("?")


def build_sign_table(osl: Path, out: Path, commit: str = OSL_COMMIT) -> int:
    """Oracc Sign List (osl.asl) -> value<TAB>sign name<TAB>cuneiform. Values listed under a
    sign's variant forms are skipped; a value claimed by two signs keeps the first."""
    import hashlib
    rows: dict[str, tuple[str, str]] = {}
    cun: dict[str, str] = {}
    vals: list[tuple[str, str]] = []
    name, inform = None, False
    for line in osl.read_text(encoding="utf-8").splitlines():
        parts = line.split(None, 1)
        tag = parts[0] if parts else ""
        arg = parts[1].strip() if len(parts) > 1 else ""
        if tag == "@sign":
            name, inform = arg, False
        elif tag.startswith("@form"):
            inform = True
        elif tag == "@end" and arg.startswith("form"):
            inform = False
        elif tag == "@end" and arg.startswith("sign"):
            name, inform = None, False
        elif tag == "@ucun" and name and not inform:
            cun[name] = arg
        elif tag == "@v" and name and not inform and arg:
            vals.append((_key(arg.split()[0]), name))
    for v, n in vals:
        if v not in rows and n in cun:
            rows[v] = (n, cun[n])
    sha = hashlib.sha256(osl.read_bytes()).hexdigest()
    head = ("# Sign values from the Oracc Sign List (osl.asl), CC0, https://github.com/oracc/osl\n"
            f"# commit {commit}, osl.asl sha256 {sha}\n"
            "# Built by weft.akkadian.build_sign_table. value<TAB>sign<TAB>cuneiform\n")
    out.write_text(head + "".join(f"{v}\t{n}\t{c}\n" for v, (n, c) in sorted(rows.items())), encoding="utf-8")
    return len(rows)


_TABLE: dict[str, tuple[str, str]] | None = None


def signs_table() -> dict[str, tuple[str, str]]:
    global _TABLE
    if _TABLE is None:
        _TABLE = {}
        for line in DATA.read_text(encoding="utf-8").splitlines():
            if line and not line.startswith("#"):
                v, n, c = line.split("\t")
                _TABLE[v] = (n, c)
    return _TABLE


def split_signs(reading: str) -> list[str]:
    """'{d}a-nun-na-ki' -> ['d', 'a', 'nun', 'na', 'ki']; 'KA₂.DINGIR.RA{ki}' -> ['KA₂', 'DINGIR', 'RA', 'ki'].
    Determinatives in braces are signs too. Spaces separate words of a phrase."""
    out = []
    for word in reading.split():
        for piece in re.split(r"(\{[^}]+\})", word):
            if piece.startswith("{"):
                out.append(piece[1:-1])
            else:
                out += [p for p in re.split(r"[-.]", piece) if p]
    return out


def to_cuneiform(reading: str) -> tuple[str, list[str]]:
    """Cuneiform for a sign reading, and the readings the sign list does not know."""
    table = signs_table()
    out, missing = [], []
    for s in split_signs(reading):
        hit = table.get(_key(s))
        if hit:
            out.append(hit[1])
        else:
            missing.append(s)
    return "".join(out), missing


# ---------------------------------------------------------------- Harper's transliteration
SUPER = {"ilu": "ⁱˡᵘ", "alu": "ᵃˡᵘ"}
SYLL = re.compile(r"^[bdgḫhklmnpqḳrsṣštṭwyz]?[aeiu][bdgḫhklmnpqḳrsṣštṭwyz]?$")


def harper_sign_count(t: str, det: str | None) -> int | None:
    """Number of signs Harper's transliteration names, or None when he writes a logogram as a
    whole word (mâtim, dârî, Marduk), whose sign count his reading does not show."""
    body = t[len(det):] if det else t
    n = 1 if det else 0
    for part in re.split(r"[-.+]", body):
        p = re.sub(r"[()]", "", part)
        if p in ("’", "'"):
            n += 1
        elif p.isupper():
            n += 1
        elif SYLL.match(p.lower()):
            n += 1
        else:
            return None
    return n


NUMERALS = {"2": "𒈫", "10": "𒌋"}           # 2(diš) and 1(u), as Oracc spells the numbers out in its data
_FRAG = re.compile(r"\.\.\.|[\[\]⸢⸣{}.\-]|[^\[\]⸢⸣{}.\-]+")


def oracc_cuneiform(frag: str) -> tuple[str, list[str]]:
    """An Oracc word as printed (⸢KUR⸣-[šu-me-ri]) -> its cuneiform with the same brackets, and the readings the
    sign list does not know. x is a sign that cannot be read; ... is a gap."""
    table, out, missing, det = signs_table(), [], [], False
    for piece in _FRAG.findall(ud.normalize("NFC", frag)):
        if piece == "...":
            out.append("…")
        elif piece in "[]⸢⸣":
            out.append(piece)
        elif piece in "{}":
            det = piece == "{"
        elif piece in NUMERALS:
            out.append(NUMERALS[piece])
        elif piece == "x":
            out.append("x")
        elif piece not in ".-":
            hit = table.get("diš" if det and piece == "m" else _key(piece))      # {m}: the single wedge before a man's name
            if hit:
                out.append(hit[1])
            else:
                missing.append(piece)
    return "".join(out), missing


def load_treebank(path: Path, spec: dict) -> dict[str, dict]:
    """Draft's keyed format: {Oracc word: row} for one Oracc corpus file. The lemma is Oracc's citation form (ḫ for its
    h) and the tag its part of speech alone; Oracc gives no case, number or person for Akkadian. A broken piece has no
    lemma and is tagged X."""
    from . import sumerian
    rows: dict[str, dict] = {}
    for ref, node in sumerian.oracc_words(str(path)).items():
        f = node.get("f", {})
        rows[ref] = {"form": node.get("frag"), "ref": ref, "lemma": f.get("cf", "…").replace("h", "ḫ"),
                     "postag": sumerian.UPOS.get(f.get("epos") or f.get("pos"), "X")}
        if f.get("pos") == "n":                                 # a numeral written with number signs
            rows[ref].update(lemma=node.get("frag"), postag="NUM")
        elif not f.get("cf") and f.get("pos") != "u":           # u: Oracc marks the piece as not to be lemmatized
            rows[ref]["lemma_missing"] = True
    return rows


def token_fields(surface: str, et: dict, group: dict, tb_row: dict | None = None) -> tuple[dict, list[tuple[str, str]]]:
    fields: dict = {}
    fails: list[tuple[str, str]] = []
    if tb_row is not None:
        cun, missing = oracc_cuneiform(surface)
        return {"signs": re.sub(r"[\[\]⸢⸣]", "", surface), "script": cun}, [("sign-unmapped", f"{s} in {surface}") for s in missing]
    det = et.get("det")
    if det:
        # Harper prints the determinative raised, as the tablet's unpronounced sign
        fields["surface"] = SUPER.get(det, det) + surface[len(det):]
    sg = et.get("sg")
    if not sg:
        fails.append(("sign-reading-missing", surface))
        return fields, fails
    fields["signs"] = sg
    cun, missing = to_cuneiform(sg)
    fields["script"] = cun
    for s in missing:
        fails.append(("sign-unmapped", f"{s} in {sg}"))
    h = harper_sign_count(surface, det)
    k = len(split_signs(sg))
    if h is not None and h != k:
        fails.append(("sign-count-differs-from-harper", f"{surface}: Harper {h}, reading {sg} {k}"))
    return fields, fails


# ---------------------------------------------------------------- sound
SHORT = set("aeiu")
LONG = set("āēīū")
CONTRACTED = set("âêîû")
BASE = {"ā": "a", "ē": "e", "ī": "i", "ū": "u", "â": "a", "ê": "e", "î": "i", "û": "u"}
CONS = set("bdgḫklmnpqrsṣštṭwyzʾ")

IPA_C = {
    "ob-1750": {"b": "b", "d": "d", "g": "ɡ", "ḫ": "x", "k": "k", "l": "l", "m": "m", "n": "n",
                "p": "p", "q": "kʼ", "r": "r", "s": "ts", "ṣ": "tsʼ", "š": "s", "t": "t",
                "ṭ": "tʼ", "w": "w", "y": "j", "z": "dz", "ʾ": "ʔ"},
    "bab-540": {"b": "b", "d": "d", "g": "ɡ", "ḫ": "x", "k": "kʰ", "l": "l", "m": "m", "n": "n",
                "p": "pʰ", "q": "kʼ", "r": "r", "s": "s", "ṣ": "sʼ", "š": "ʃ", "t": "tʰ",
                "ṭ": "tʼ", "w": "w", "y": "j", "z": "z", "ʾ": "ʔ"},
    "classroom": {"b": "b", "d": "d", "g": "ɡ", "ḫ": "x", "k": "k", "l": "l", "m": "m", "n": "n",
                  "p": "p", "q": "q", "r": "r", "s": "s", "ṣ": "sˤ", "š": "ʃ", "t": "t",
                  "ṭ": "tˤ", "w": "w", "y": "j", "z": "z", "ʾ": "ʔ"},
}
RSP_C = {
    "ob-1750": {"ḫ": "kh", "q": "k'", "s": "ts", "ṣ": "ts'", "š": "s", "ṭ": "t'", "z": "dz", "ʾ": "ʔ"},
    "bab-540": {"ḫ": "kh", "q": "k'", "ṣ": "s'", "š": "sh", "ṭ": "t'", "ʾ": "ʔ"},
    "classroom": {"ḫ": "kh", "ṣ": "s", "š": "sh", "ṭ": "t", "ʾ": "ʔ"},
}
RSP_V = {"a": "a", "e": "e", "i": "i", "u": "u", "ā": "aa", "ē": "ay", "ī": "ee", "ū": "oo",
         "â": "aa", "ê": "ay", "î": "ee", "û": "oo"}


def _segments(word: str) -> list[str]:
    w = ud.normalize("NFC", word).lower().replace("'", "ʾ").replace("’", "ʾ")
    return [c for c in w if c in SHORT | LONG | CONTRACTED | CONS]


def _syllables(segs: list[str]) -> list[list[str]]:
    """One consonant before a vowel opens its syllable; other consonants close the syllable before."""
    vi = [k for k, s in enumerate(segs) if s not in CONS]
    if not vi:
        return [segs] if segs else []
    bounds = [0]
    for a, b in zip(vi, vi[1:]):
        bounds.append(b if b - a == 1 else b - 1)
    bounds.append(len(segs))
    return [segs[bounds[j]:bounds[j + 1]] for j in range(len(vi))]


def _stress(sylls: list[list[str]]) -> int | None:
    if len(sylls) < 2:
        return None
    def nucleus(sy):
        return next(s for s in sy if s not in CONS)
    def heavy(sy):
        v = nucleus(sy)
        return v in LONG or v in CONTRACTED or sy[-1] in CONS
    last = sylls[-1]
    v = nucleus(last)
    if v in CONTRACTED or (v in LONG and last[-1] in CONS):
        return len(sylls) - 1
    for k in range(len(sylls) - 2, -1, -1):
        if heavy(sylls[k]):
            return k
    return 0


def _word(word: str, scheme: str) -> tuple[str, str, int]:
    sylls = _syllables(_segments(word))
    st = _stress(sylls)
    ipa, rsp = [], []
    for k, sy in enumerate(sylls):
        i = "".join(IPA_C[scheme][s] if s in CONS else BASE.get(s, s) + ("ː" if s in LONG | CONTRACTED else "")
                     for s in sy)
        r = "".join(RSP_C[scheme].get(s, s) if s in CONS else RSP_V[s] for s in sy)
        if k == st:
            i, r = "ˈ" + i, r.upper()
        ipa.append(i)
        rsp.append(r)
    return ".".join(ipa), "-".join(rsp), len(sylls)


# The late rules (bab-540), on the full written form:
#  1. A short vowel at the end of a word is not said, nor the m of an old case ending (šalimtim: after t, and where the
#     edition marks `end: mimation`), which the scribes still wrote. G. Hueter, Grammatical Studies in the Akkadian Dialects of Babylon and Uruk 556-500 B.C. (1996), part 2
#     §5 and appendix §2; M. P. Streck, Late Babylonian in Aramaic Epigraphs on Cuneiform Tablets (2017), p. 187. This
#     edition keeps long vowels, a last -ma (particle or not) and the suffix -ya whole, and words of one syllable.
#  2. A doubled consonant left at the end is single (libbi: lib); two different ones are parted by the vowel before them
#     (qabli: qabal), unless the second is t (kabitt-, šalimt-). Hueter, appendix §2, i to iii, from the Graeco-Babyloniaca.
#  3. A single m between vowels is w (Šamaš: Šawaš); at the start of a word and doubled it is m. Streck 2017, p. 182-184.
#  4. š is sh, s is s. Streck 2017, p. 184-185: Aramaic scribes wrote them with their own š and s.
#  5. A word that is written with a vowel first began with a glottal stop (IPA only). Streck 2017, p. 185-186.
#  6. The stress stays on the syllable that has it in the full form. This is an inference: Hueter, part 2 §5, after E. E.
#     Knudsen (1980), supports it for words like qabli.
def _late_segments(word: str, end: str) -> tuple[list[str], int | None]:
    """The segments said in bab-540 and the place of the stressed vowel among them (None: no stress marked)."""
    segs = _segments(word)
    sylls = _syllables(segs)
    st = _stress(sylls)
    n = 0
    stressed = None
    if st is not None:
        n = sum(len(s) for s in sylls[:st])
        stressed = n + next(k for k, s in enumerate(sylls[st]) if s not in CONS)
    tail: list[str] = []
    if len(sylls) > 1 and segs[-2:] in (["m", "a"], ["y", "a"]):
        segs, tail = segs[:-2], segs[-2:]
    elif len(sylls) > 1 and end != "kept":
        if len(segs) > 3 and segs[-1] == "m" and segs[-2] in "aiu" and (segs[-3] == "t" or end == "mimation"):
            segs = segs[:-1]                                    # mimation after the feminine t: -tim, -tam, -tum
        if segs[-1] in SHORT:
            segs = segs[:-1]
            if len(segs) > 2 and segs[-1] in CONS and segs[-2] in CONS:
                if segs[-1] == segs[-2]:
                    segs = segs[:-1]
                elif segs[-1] != "t":
                    v = next(s for s in reversed(segs[:-1]) if s not in CONS)
                    segs = segs[:-1] + [BASE.get(v, v), segs[-1]]
    vowel = lambda k: 0 <= k < len(segs) and segs[k] not in CONS
    segs = ["w" if s == "m" and vowel(k - 1) and vowel(k + 1) else s for k, s in enumerate(segs)]
    return segs + tail, stressed


def _word_late(word: str, end: str = "") -> tuple[str, str, int]:
    segs, stressed = _late_segments(word, end)
    sylls, ipa, rsp, at = _syllables(segs), [], [], 0
    for sy in sylls:
        i = "".join(IPA_C["bab-540"][s] if s in CONS else BASE.get(s, s) + ("ː" if s in LONG | CONTRACTED else "") for s in sy)
        r = "".join(RSP_C["bab-540"].get(s, s) if s in CONS else RSP_V[s] for s in sy)
        if at == 0 and sy[0] not in CONS:
            i = "ʔ" + i
        if stressed is not None and len(sylls) > 1 and at <= stressed < at + len(sy):
            i, r = "ˈ" + i, r.upper()
        at += len(sy)
        ipa.append(i)
        rsp.append(r)
    return ".".join(ipa), "-".join(rsp), len(sylls)


def phonemize(word: str, scheme: str = "ob-1750", quantities=None, etok: dict | None = None, **_) -> dict:
    """A normalized form, one word or a short phrase (mārim rēštîm), in the given scheme."""
    if word == "…":                                             # a gap or an unread sign: nothing to say
        return {"ipa": "…", "respell": "…", "syllables": 0}
    if scheme == "bab-540":
        end = (etok or {}).get("end", "")
        parts = [_word_late(w, end) for w in re.split(r"[ -]", word) if w]
    else:
        parts = [_word(w, scheme) for w in word.split()]
    return {"ipa": " ".join(p[0] for p in parts), "respell": " ".join(p[1] for p in parts),
            "syllables": sum(p[2] for p in parts)}


KEY = {
    "ob-1750": [
        ("", "Old Babylonian as it may have sounded in Babylon around 1750 BC. This is a reconstruction and approximate throughout. It rests on how the script spells words, on words borrowed into and out of Akkadian, and on comparison with other Semitic languages. Where scholars disagree, as on the sibilants, the page follows one view and names it."),
        ("CAPS", "the stressed syllable. Cuneiform does not mark stress; the position follows the rule of the modern grammars, which is inferred"),
        ("aa, ay, ee, oo", "long vowels, held about twice as long: ā ē ī ū, and â ê î û, long vowels formed when two vowels merged"),
        ("a, e, i, u", "short vowels: a as in father but short, e as in bet, i as in bit, u as in put"),
        ("s", "the letter š. On the view followed here, Old Babylonian š was a plain s"),
        ("ts, dz", "the letters s and z on the same view: the ts of cats and the ds of beds"),
        ("t', k', ts'", "the emphatic consonants ṭ, q, ṣ, taken here as ejectives: said with the throat closed and a popping release. Their exact sound is not known"),
        ("kh", "ḫ, a rasping sound as in Scottish loch"),
        ("ʔ", "the glottal stop, the catch in uh-oh"),
        ("doubled letters", "a doubled consonant is held longer: dan-num"),
    ],
    "bab-540": [
        ("", "Babylonian as it may have sounded in Babylon about 540 BC, some twelve hundred years after Hammurabi. It is a reconstruction and approximate. The best evidence is outside the cuneiform: notes in Aramaic letters on clay tablets of this time, and a few later school tablets on which Babylonian words are spelled in Greek letters."),
        ("CAPS", "the stressed syllable. Cuneiform does not mark stress; the place follows the rule of the modern grammars, which is inferred"),
        ("missing endings", "a short vowel at the end of a word was written and no longer said, so šarru, king, is shar. The same goes for the old ending -im: šalimtim is sha-limt"),
        ("an added vowel", "where two different consonants are left at the end, a short vowel parts them: qabli, battle, is ka-bal with a hard k"),
        ("w", "the letter w, and also a single m between two vowels: Šamaš was said Shawash"),
        ("sh, s, z", "the letters š, s and z, as in English. The ts and dz of the Old Babylonian scheme are not used here"),
        ("t', k', s'", "the emphatic consonants ṭ, q, ṣ, taken here as said with the throat closed and a popping release. Their exact sound is not known"),
        ("t, k, p", "with a puff of breath, as at the start of tin, kin and pin"),
        ("aa, ay, ee, oo", "long vowels, held about twice as long: ā ē ī ū, and â ê î û, long vowels formed when two vowels merged"),
        ("a, e, i, u", "short vowels: a as in father but short, e as in bet, i as in bit, u as in put"),
        ("kh", "ḫ, a rasping sound as in Scottish loch"),
        ("ʔ", "the glottal stop, the catch in uh-oh"),
        ("…", "a gap in the clay, or a sign that cannot be read"),
    ],
    "classroom": [
        ("", "The reading taught in Assyriology classes today, which follows the normalization letter by letter. It is a convention for reading aloud, not a claim about ancient speech."),
        ("CAPS", "stress, placed by the modern grammars' rule"),
        ("sh", "the letter š"),
        ("s, t", "the emphatic ṣ and ṭ, usually said as plain s and t; some teachers give them the throaty quality of the Arabic emphatics"),
        ("q", "a k made further back in the mouth"),
        ("kh", "ḫ, as in Scottish loch"),
        ("ʔ", "the glottal stop, the catch in uh-oh"),
        ("aa, ay, ee, oo", "long vowels, held about twice as long"),
        ("doubled letters", "a doubled consonant is held longer"),
    ],
}
SCHEME_LABELS = {
    "ob-1750": "Old Babylonian, around 1750 BC (approximate)",
    "bab-540": "Babylonian of the 6th century BC (approximate)",
    "classroom": "Assyriological classroom reading",
}


if __name__ == "__main__":
    # python -m weft.akkadian build-signs <osl.asl>: rebuild data/akk_osl_values.tsv
    import sys
    if len(sys.argv) >= 3 and sys.argv[1] == "build-signs":
        print(build_sign_table(Path(sys.argv[2]), DATA), "values")
    else:
        for w in sys.argv[1:]:
            for s in KEY:
                print(w, s, phonemize(w, s))
