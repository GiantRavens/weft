"""Ashokan Prakrit of the north-west: Hultzsch's transliteration -> Kharoshthi, supplied length -> IPA.

The rock edicts of Ashoka (about 256 BC) are in several Prakrits. This module covers one of them, the dialect of
the copies at Shahbazgarhi and Mansehra, an early form of Gandhari, written in the Kharoshthi script. The edition
prints the transliteration of E. Hultzsch, Inscriptions of Asoka (Corpus Inscriptionum Indicarum I, 1925):
ch chh are c and c with breath, sh is retroflex, ś palatal, ṁ the nasal sign (anusvara), ksh one sign for k + sh.

What the script leaves out
--------------------------
Kharoshthi has no signs for long vowels: Hultzsch notes that every a, i and u may stand for the short or the long vowel.
It writes a doubled consonant once (ladha for laddha), and the nasal sign is often left out. A token may therefore
carry a fuller form `n`, supplied by Weft, with three kinds of addition and no other:
    a macron on a vowel, a consonant doubled, a nasal sign added.
The section's `vocalization` map {form: ground} says what each addition rests on, first of all the Sanskrit
counterpart. token_fields copies the ground into the word's provenance and reports a form that has none, or that
changes a written letter. A word without `n` is sounded as it is written.

The r in dhrama, savra, Priadraśi is sounded where the rock writes it. Hultzsch held that the spelling hides the
order dharma, sarva, Priadarśi; Salomon counts the moved r as a feature of the language.

Scheme
------
gandhara-256bc  north-western Prakrit as the rock writes it, about 256 BC, reconstructed. Values are those of the
                Sanskrit letters. e and o are long, and short before two consonants. ṁ takes the place of the stop
                after it and otherwise makes the vowel nasal. The stress is not known and is not marked.

The Kharoshthi row is generated from the transliteration letter by letter; a doubt sign or a restored letter is not
marked there. The numeral 4 is four strokes, as on the rubbing in Hultzsch's plate.
"""
from __future__ import annotations

import re
import unicodedata as ud

VERSION = "0.1"
SCRIPT_LABEL = "Script (Kharoshthi)"
SCRIPT_WORD = "Kharoshthi"
SHOW_TRANSLIT = False                # the surface already is the transliteration

SCHEME_LABELS = {
    "gandhara-256bc": "North-western Prakrit of about 256 BC, reconstructed: the script leaves out long vowels and doubled consonants, and Weft supplies them (conjectural)",
}
KEY = {
    "gandhara-256bc": [
        ["uh / aa", "short a as in 'about'; long a as in 'father'"],
        ["ay / oh", "long e and long o, held without a glide; before two consonants they are short, e and o"],
        ["ee / oo", "long i and long u; single i and u are short"],
        ["kʰ tʰ pʰ gʰ dʰ bʰ", "k, t, p, g, d, b with a puff of breath after them"],
        ["ṭ ḍ ṇ", "t, d, n with the tip of the tongue curled back"],
        ["sh / ṣh", "sh with the tongue forward, as in 'she'; ṣh with the tongue curled back"],
        ["ⁿ", "the vowel before it is said through the nose"],
        ["ng / ny", "ng as in 'sing'; ny as in 'canyon'"],
        ["r", "tapped, as in Spanish 'pero'"],
        ["v", "between English v and w"],
        ["doubled letters", "held longer, as in Italian 'atto'; Weft supplies most of them"],
        ["no capitals", "the stress of this language is not known, so none is marked"],
    ],
}
SUPPLIED, AS_WRITTEN = 0.3, 0.5      # confidence: a form with letters supplied, a form sounded as written

LAYERS = {"script": {"src": f"weft.ashokan {VERSION}: Kharoshthi generated from the transliteration"}}

# ---------------------------------------------------------------- letters
CONS = {"k": "𐨐", "kh": "𐨑", "g": "𐨒", "gh": "𐨓", "ch": "𐨕", "chh": "𐨖", "j": "𐨗", "ñ": "𐨙", "ṭ": "𐨚", "ṭh": "𐨛",
        "ḍ": "𐨜", "ḍh": "𐨝", "ṇ": "𐨞", "t": "𐨟", "th": "𐨠", "d": "𐨡", "dh": "𐨢", "n": "𐨣", "p": "𐨤", "ph": "𐨥",
        "b": "𐨦", "bh": "𐨧", "m": "𐨨", "y": "𐨩", "r": "𐨪", "l": "𐨫", "v": "𐨬", "ś": "𐨭", "sh": "𐨮", "s": "𐨯", "h": "𐨱"}
SIGN = {"a": "", "i": "𐨁", "u": "𐨂", "e": "𐨅", "o": "𐨆"}
CARRIER, ANUSVARA, VIRAMA = "𐨀", "𐨎", "𐨿"
NUMERAL = {"4": "𐩀𐩀𐩀𐩀"}
SHORT_OF = {"ā": "a", "ī": "i", "ū": "u"}
VOWELS = set("aiueo") | set(SHORT_OF)
UNIT = re.compile(r"chh|kh|gh|ch|jh|ṭh|ḍh|th|dh|ph|bh|sh|[a-zāīūñṭḍṇśṁ]")


def bare(surface: str) -> str:
    """The written letters: without the editor's brackets and hyphens, in lower case."""
    return re.sub(r"[\[\]\-]", "", ud.normalize("NFC", surface)).lower()


def units(word: str) -> list[str]:
    return UNIT.findall(word)


def to_kharoshthi(word: str) -> tuple[str, list[str]]:
    """The signs in the order they are read. The characters run right to left on their own."""
    if word in NUMERAL:
        return NUMERAL[word], []
    us, out, missing, prev_c = units(word), "", [], False
    if "".join(us) != word:
        missing.append(word)
    for u in us:
        if u in SIGN:
            out += ("" if prev_c else CARRIER) + SIGN[u]
            prev_c = False
        elif u == "ṁ":
            out += ANUSVARA
            prev_c = False
        elif u in CONS:
            out += (VIRAMA if prev_c else "") + CONS[u]
            prev_c = True
        else:
            missing.append(u)
    return out, missing


def fits(written: str, said: str) -> bool:
    """Whether `said` is `written` with nothing but macrons, doublings and nasal signs added."""
    pat = ""
    us = units(written)
    for k, u in enumerate(us):
        if u in SIGN:
            long = {v: k_ for k_, v in SHORT_OF.items()}.get(u, u)
            pat += f"[{u}{long}]" + ("" if us[k + 1:k + 2] == ["ṁ"] else "ṁ?")
        elif u == "ṁ":
            pat += "ṁ"
        else:                                # the first half of a double has no breath: ddh, chchh, shsh
            half = u if u in ("sh", "ch") else "ch" if u == "chh" else u[0]
            pat += f"(?:{half})?{u}"
    return re.fullmatch(pat, said) is not None


def token_fields(surface: str, et: dict, group: dict) -> tuple[dict, list[tuple[str, str]]]:
    written, fails = bare(surface), []
    script, missing = to_kharoshthi(written)
    if missing:
        fails.append(("kharoshthi-sign-missing", f"{surface} {missing}"))
    out = {"script": script}
    said = et.get("n")
    if not said:
        out |= {"prov": {"sound": "reconstructed: sounded as it is written, nothing supplied"}, "conf": {"sound": AS_WRITTEN}}
        return out, fails
    if written not in NUMERAL and not fits(written, said.lower()):
        fails.append(("vocalization-letters-differ", f"{surface} vs {said}"))
    ground = (group.get("vocalization") or {}).get(said)
    if not ground:
        return out, fails + [("vocalization-without-basis", said)]
    out |= {"prov": {"sound": f"reconstructed (conjectural): {ground}"}, "conf": {"sound": SUPPLIED}}
    return out, fails


# ---------------------------------------------------------------- sound
IPA_V = {"a": "ɐ", "ā": "aː", "i": "i", "ī": "iː", "u": "u", "ū": "uː", "e": "eː", "o": "oː"}
IPA_C = {"k": "k", "kh": "kʰ", "g": "ɡ", "gh": "ɡʱ", "ch": "tɕ", "chh": "tɕʰ", "j": "dʑ", "jh": "dʑʱ", "ñ": "ɲ",
         "ṭ": "ʈ", "ṭh": "ʈʰ", "ḍ": "ɖ", "ḍh": "ɖʱ", "ṇ": "ɳ", "t": "t", "th": "tʰ", "d": "d", "dh": "dʱ", "n": "n",
         "p": "p", "ph": "pʰ", "b": "b", "bh": "bʱ", "m": "m", "y": "j", "r": "ɾ", "l": "l", "v": "ʋ",
         "ś": "ɕ", "sh": "ʂ", "s": "s", "h": "ɦ", "ŋ": "ŋ"}
RSP_V = {"a": "uh", "ā": "aa", "i": "i", "ī": "ee", "u": "u", "ū": "oo", "e": "ay", "o": "oh"}
RSP_C = {"kh": "kʰ", "gh": "gʰ", "chh": "chʰ", "jh": "jʰ", "ñ": "ny", "ṭh": "ṭʰ", "ḍh": "ḍʰ", "th": "tʰ", "dh": "dʰ",
         "ph": "pʰ", "bh": "bʰ", "ś": "sh", "sh": "ṣh", "ŋ": "ng"}
PLACE = {**dict.fromkeys(("k", "kh", "g", "gh"), "ŋ"), **dict.fromkeys(("ch", "chh", "j", "jh", "ñ"), "ñ"),
         **dict.fromkeys(("ṭ", "ṭh", "ḍ", "ḍh", "ṇ"), "ṇ"), **dict.fromkeys(("t", "th", "d", "dh", "n"), "n"),
         **dict.fromkeys(("p", "ph", "b", "bh", "m"), "m")}


def phonemize(word: str, scheme: str = "gandhara-256bc", quantities=None, **_) -> dict:
    us = units(bare(word))
    segs: list[tuple[str, bool]] = []        # (letter, nasal vowel)
    for k, u in enumerate(us):
        if u == "ṁ":
            nasal = PLACE.get(us[k + 1]) if k + 1 < len(us) else None
            if nasal:
                segs.append((nasal, False))
            elif segs:
                segs[-1] = (segs[-1][0], True)
        else:
            segs.append((u, False))
    vi = [k for k, (s, _n) in enumerate(segs) if s in VOWELS]
    if not vi:
        return {"ipa": "", "respell": "", "syllables": 0}
    bounds = [0]
    for a, b in zip(vi, vi[1:]):           # one consonant opens the next syllable; of three, the last two do if the last is r, y or v
        bounds.append(b if b - a == 1 else b - 2 if b - a > 3 and segs[b - 1][0] in "ryv" else b - 1)
    bounds.append(len(segs))
    ipa, rsp = [], []
    for j, v in enumerate(vi):
        syl = segs[bounds[j]:bounds[j + 1]]
        closed = bounds[j + 1] - v > 1       # a consonant ends the syllable: e and o are short
        i, r = "", ""
        for k, (s, nasal) in enumerate(syl):
            if s in VOWELS:
                x = IPA_V[s]
                y = RSP_V[s]
                if closed and s in "eo":
                    x, y = s, s
                i += ud.normalize("NFC", x[0] + "̃" + x[1:]) if nasal else x
                r += y + ("ⁿ" if nasal else "")
            else:
                half = {"ch": "t", "j": "d"}.get(s) if k + 1 == len(syl) else None     # the first half of chch, jj is held
                i += half or IPA_C[s]
                r += half or RSP_C.get(s, s)
        ipa.append(i)
        rsp.append(r)
    return {"ipa": ".".join(ipa), "respell": "-".join(rsp), "syllables": len(vi)}
