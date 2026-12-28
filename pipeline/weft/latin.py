"""Latin orthography -> syllables -> stress -> IPA and respelling, per pronunciation scheme.

Latin spelling does not mark vowel length, and stress depends on it, so every word must come
through the quantity table (``data/lat_quantities.yaml``): lowercase form -> macronized form,
with ``+`` before an enclitic (``prīmā+que``). A word missing from the table is phonemized
from its bare spelling and reported as ``quantity-unknown``.

Stress: one syllable, that one; two, the first; three or more, the penult if it is heavy (long
vowel, diphthong, or closed), otherwise the antepenult. Before an enclitic (-que, -ne, -ve) the
stress falls on the host's last syllable: PRĪ-mā but prī-MĀ-que. Every scheme keeps this rule
except the French method of `as-first-read`, which stresses the last syllable. In the later
schemes vowel length sets only the stress; the vowel's quality follows the reader's own language.

Schemes (ten). The first is the default; the others are "as first read" for authors who wrote
after Latin was no longer spoken as a first language, each in the reader's own country's manner.
Each section of the module below gives its rules and evidence; all but the first two are
reconstructions from indirect evidence and are labelled approximate.

classical         Restored pronunciation of the late Republic (after W. S. Allen, *Vox Latina*):
                  c and g always hard, v = w, ae = ai, vowel length audible.
ecclesiastical    Italianate church Latin: c and g soften before e, i, ae, oe; v = v; ae = e;
                  vowel quality ignores length.
anglo-latin       A clerk in England around 1215: c before e and i = ts, soft g and consonantal
                  i = dʒ, h silent, v = v.
anglo-norman      A cleric in Normandy or Norman England around 1070 (the Bayeux Tapestry): c
                  before e and i = ts, soft g = dʒ, u = y, as in the French of the time.
danish-medieval   A Danish cleric around 1200 (Saxo): soft c = s, g always hard, consonantal u
                  and v = v, qu = kv, th = t, h sounded but k in mihi (michi).
italian-humanist  Northern Italy in the 1480s (Pico): Italian vowels, soft c = ch, gn = ny, s
                  between vowels = z.
low-countries     The Low Countries around 1500 (Erasmus): Dutch vowels, long in open syllables,
                  u as Dutch uu, g a fricative.
tudor-english     England around 1516 (More): the English method at an early stage of the Great
                  Vowel Shift.
german-humanist   Saxony around 1517 (Luther): stressed open vowels long, c before front vowels
                  = ts, qu = kv, v = f.
as-first-read     Takes a `dialect`: english (Newton, the English method of the 1680s, stressed
                  open vowels with English long values) or french (Descartes, the 1640s, final
                  stress, u = y, nasal vowels); also dutch, tudor and italian, the rules of the
                  three humanist schemes above.

Word-initial i before a vowel is the consonant of iam, except before another i (iīs, iīdem) and in
the Greek words listed in VOCALIC_I (iambus, Iōnia).
"""
from __future__ import annotations

import re
import unicodedata as ud
from dataclasses import dataclass

VERSION = "0.1"
MACRON = "̄"
APART = "\u0308"      # in a quantity table: this vowel begins a syllable of its own (Danaüm, Trōïus)
TIE = "\u0361"        # in a quantity table: this vowel and the next are one syllable (Te͡ucrī, aure͡īs)
VOWELS = set("aeiouy")
DIPHTHONGS = {"ae", "au", "oe"}
# eu is one syllable only in these words (seu, neu, heu and the Gaulish leuca); in deus, meus, eum it is two
EU_WORDS = {"seu", "neu", "ceu", "heu", "heus", "leuca", "leucae", "leucam", "leucas", "leucis"}
# Greek words whose initial i before a vowel is a vowel, not the consonant of iam (Allen, Vox Latina, ch. 2):
# the forms of iambus, Iōnia and Iōnes, iōta. Latin words in ii- (iīs, iīdem) are handled by the rule itself
VOCALIC_I = {"iambus", "iambi", "iambo", "iambum", "iambe", "iambos", "iota", "ionia", "ioniae", "ioniam",
             "iones", "ionum", "ionibus", "ionas", "ionius", "ionium", "ionio", "ionii", "ionicus", "ionica", "ionicum", "ionios"}
ENCLITICS = ("que", "ne", "ve")
STOPS = set("pbtdcgk") | {"ph", "th", "ch"}
LIQUIDS = set("lr")
PUNCT = ",.;:!?()[]“”‘’\"—"


@dataclass
class Seg:
    text: str            # letters as written, lowercase, macrons removed
    vowel: bool
    long: bool = False
    apart: bool = False      # marked with a diaeresis: never the second half of a diphthong, never a consonant


def _segments(word: str) -> list[Seg]:
    """Split into consonant units and vowel nuclei. qu, ch, ph, th are single units; x is k+s."""
    s = ud.normalize("NFD", word.lower())
    chars: list[tuple[str, bool]] = []
    tied: set[int] = set()
    apart: set[int] = set()
    for ch in s:
        if ch == MACRON and chars:
            chars[-1] = (chars[-1][0], True)
        elif ch == APART and chars:
            apart.add(len(chars) - 1)
        elif ch == TIE and chars:
            tied.add(len(chars) - 1)
        elif not ud.combining(ch):
            chars.append((ch, False))
    plain = "".join(ch for ch, _ in chars)
    segs: list[Seg] = []
    i = 0
    while i < len(chars):
        c, mac = chars[i]
        nxt = chars[i + 1][0] if i + 1 < len(chars) else ""
        if c == "q" and nxt == "u":
            segs.append(Seg("qu", False)); i += 2; continue
        if c == "g" and nxt == "u" and i > 0 and chars[i - 1][0] == "n" and i + 2 < len(chars) \
                and chars[i + 2][0] in VOWELS and chars[i + 2][0] != "u":
            segs.append(Seg("gu", False)); i += 2; continue        # sanguis, lingua: u is consonantal after ng
        if c in "cpt" and nxt == "h":
            segs.append(Seg(c + "h", False)); i += 2; continue
        if c == "x":
            segs.append(Seg("k", False)); segs.append(Seg("s", False)); i += 1; continue
        if c == "i" and i == 0 and nxt in VOWELS and nxt != "i" and 1 not in apart and len(chars) > 2 and plain not in VOCALIC_I:
            segs.append(Seg("j", False)); i += 1; continue      # iūnctus, iam: consonantal i; not iīs, iīdem (pin 75)
        if c in VOWELS:
            pair = c + nxt
            if i in tied and nxt in VOWELS:
                segs.append(Seg(pair, True, True)); i += 2; continue
            if i + 1 not in apart and (pair in DIPHTHONGS or (pair == "eu" and plain in EU_WORDS)) and not mac \
                    and not (i + 1 < len(chars) and chars[i + 1][1]):
                segs.append(Seg(pair, True, True)); i += 2; continue
            segs.append(Seg(c, True, mac, i in apart)); i += 1; continue
        segs.append(Seg(c, False)); i += 1
    return segs


@dataclass
class Syl:
    onset: list[Seg]
    nucleus: Seg
    coda: list[Seg]

    @property
    def heavy(self) -> bool:
        return self.nucleus.long or bool(self.coda)


def syllabify(word: str) -> list[Syl]:
    segs = _segments(word)
    vi = [i for i, s in enumerate(segs) if s.vowel]
    if not vi:
        return []
    syls = [Syl([], segs[i], []) for i in vi]
    syls[0].onset = segs[: vi[0]]
    syls[-1].coda = segs[vi[-1] + 1 :]
    for n in range(len(vi) - 1):
        cl = segs[vi[n] + 1 : vi[n + 1]]
        if not cl:
            continue
        # stop + liquid begins the next syllable, except tl and dl, which Latin never allows
        if len(cl) >= 2 and cl[-2].text in STOPS and cl[-1].text in LIQUIDS and cl[-2].text + cl[-1].text not in ("tl", "dl"):
            cut = len(cl) - 2          # muta cum liquida: stays together, syllable stays light
        else:
            cut = len(cl) - 1
        syls[n].coda = cl[:cut]
        syls[n + 1].onset = cl[cut:]
    return syls


def stress_index(syls: list[Syl], host_len: int | None = None) -> int:
    n = len(syls)
    if host_len is not None and host_len <= n:
        return host_len - 1              # enclitic, or one that has lost its vowel (illūc+ from illūce): stress the host's last syllable
    if n <= 2:
        return 0
    return n - 2 if syls[n - 2].heavy else n - 3


# ---------------------------------------------------------------- schemes
def _front(seg: Seg | None) -> bool:
    return seg is not None and seg.vowel and seg.text[0] in "eiy" or (seg is not None and seg.text in ("ae", "oe"))


def _vowel_ipa(v: Seg, scheme: str) -> str:
    if scheme == "classical":
        if v.text in DIPHTHONGS or v.text == "eu":
            return {"ae": "ae", "au": "au", "oe": "oe", "eu": "eu"}[v.text]   # plain: the non-syllabic mark breaks web fonts
        if len(v.text) == 2:
            return {"e": "e", "i": "i", "o": "o", "u": "u"}.get(v.text[0], v.text[0]) + v.text[1]      # two vowels run together (synizesis)
        short = {"a": "a", "e": "ɛ", "i": "ɪ", "o": "ɔ", "u": "ʊ", "y": "ʏ"}[v.text]
        long_ = {"a": "aː", "e": "eː", "i": "iː", "o": "oː", "u": "uː", "y": "yː"}[v.text]
        return long_ if v.long else short
    if len(v.text) == 2 and v.text not in ("ae", "oe", "au", "eu"):
        return _vowel_ipa(Seg(v.text[0], True), scheme) + _vowel_ipa(Seg(v.text[1], True), scheme)
    return {"ae": "ɛ", "oe": "ɛ", "au": "au", "eu": "eu", "a": "a", "e": "ɛ", "i": "i", "o": "ɔ", "u": "u", "y": "i"}[v.text]


def _cons_ipa(c: Seg, nxt: Seg | None, prev: Seg | None, scheme: str) -> str:
    t = c.text
    if scheme == "classical":
        return {"c": "k", "k": "k", "qu": "kʷ", "gu": "ɡʷ", "v": "w", "j": "j", "ch": "kʰ", "ph": "pʰ",
                "th": "tʰ", "h": "h", "z": "dz", "g": "ɡ"}.get(t, "ŋ" if t == "n" and nxt and nxt.text in ("c", "g", "qu", "gu", "k") else t)
    if scheme == "anglo-latin":
        # Latin as read in England around 1215, in the French manner: soft c = ts (becoming s
        # during the 1200s), soft g and consonantal i/j = dʒ, h silent, v = v
        if t == "c":
            return "ts" if _front(nxt) else "k"
        if t == "g":
            return "dʒ" if _front(nxt) else "ɡ"
        return {"k": "k", "qu": "kw", "gu": "ɡw", "v": "v", "j": "dʒ", "ch": "k", "ph": "f", "th": "t",
                "h": "", "z": "dz", "x": "ks"}.get(t, "ŋ" if t == "n" and nxt and nxt.text in ("c", "g", "qu", "gu", "k") else t)
    # ecclesiastical
    if t == "c":
        return "tʃ" if _front(nxt) else "k"
    if t == "g":
        if nxt and nxt.text == "n":
            return ""                     # gn = ɲ, sounded with the following syllable
        return "dʒ" if _front(nxt) else "ɡ"
    if t == "n" and prev and prev.text == "g":
        return "ɲ"
    if t == "s" and nxt and nxt.text == "c":
        return "s"
    if t == "h" and prev and nxt and prev.text[:1] in "iī" and nxt.text[:1] in "iī":
        return "k"                        # mihi, nihil and their compounds: MEE-kee, NEE-keel
    return {"k": "k", "qu": "kw", "gu": "ɡw", "v": "v", "j": "j", "ch": "k", "ph": "f", "th": "t",
            "h": "", "z": "dz", "x": "ks"}.get(t, "ŋ" if t == "n" and nxt and nxt.text in ("c", "g", "qu", "gu", "k") else t)


def _syl_ipa(syls: list[Syl], scheme: str) -> list[str]:
    flat: list[tuple[int, Seg]] = []
    for n, s in enumerate(syls):
        for seg in s.onset + [s.nucleus] + s.coda:
            flat.append((n, seg))
    parts = [""] * len(syls)
    for k, (n, seg) in enumerate(flat):
        nxt = flat[k + 1][1] if k + 1 < len(flat) else None
        prev = flat[k - 1][1] if k > 0 else None
        if seg.vowel:
            parts[n] += _vowel_ipa(seg, scheme)
        else:
            # ecclesiastical sc before a front vowel = ʃ
            if scheme == "ecclesiastical" and seg.text == "s" and nxt and nxt.text == "c" and _front(flat[k + 2][1] if k + 2 < len(flat) else None):
                parts[n] += "ʃ"; continue
            if scheme == "ecclesiastical" and seg.text == "c" and prev and prev.text == "s" and _front(nxt):
                continue
            # ecclesiastical ti before a vowel = tsi (natio), except after s, t, x and word-initially
            if (scheme in ("ecclesiastical", "anglo-latin") and seg.text == "t" and nxt and nxt.text == "i" and k > 0
                    and k + 2 < len(flat) and flat[k + 2][1].vowel and not (prev and prev.text in ("s", "t", "k"))):
                parts[n] += "ts"; continue
            if scheme == "anglo-latin" and seg.text == "s" and prev and prev.vowel and nxt and nxt.vowel:
                parts[n] += "z"; continue                  # French-style: s between vowels = z
            # n before a soft c or g stays n (incipit, quinci, angelus); ŋ only before a hard velar
            if (scheme in ("ecclesiastical", "anglo-latin") and seg.text == "n" and nxt and nxt.text in ("c", "g")
                    and k + 2 < len(flat) and _front(flat[k + 2][1])):
                parts[n] += "n"; continue
            parts[n] += _cons_ipa(seg, nxt, prev, scheme)
    return parts


RESPELL = {
    "classical": [("ae", "ai"), ("au", "ow"), ("oe", "oy"), ("aː", "aa"), ("eː", "ay"), ("iː", "ee"),
                  ("oː", "oh"), ("uː", "oo"), ("yː", "üü"), ("kʷ", "kw"), ("ɡʷ", "gw"), ("kʰ", "kʰ"), ("pʰ", "pʰ"),
                  ("tʰ", "tʰ"), ("ɛ", "e"), ("ɪ", "i"), ("ɔ", "o"), ("ʊ", "u"), ("ʏ", "ü"), ("ŋ", "ng"), ("ɡ", "g"),
                  ("j", "y")],
    "ecclesiastical": [("au", "ow"), ("tʃ", "ch"), ("dʒ", "j"), ("ʃ", "sh"), ("ɲ", "ny"), ("ɡ", "g"),
                       ("ɛ", "e"), ("ɔ", "o"), ("i", "ee"), ("u", "oo"), ("ŋ", "ng"), ("j", "y")],
    "anglo-latin": [("au", "ow"), ("dʒ", "j"), ("ts", "ts"), ("ɡ", "g"),
                    ("ɛ", "e"), ("ɔ", "o"), ("i", "ee"), ("u", "oo"), ("ŋ", "ng")],
}
KEY = {
    "classical": [
        ("a / aa", "a as in father, short / held long"),
        ("e / ay", "e as in pet / long close e, as in they without the glide"),
        ("i / ee", "i as in pit / ee as in machine"),
        ("o / oh", "o as in pot / oh as in go without the glide"),
        ("u / oo", "u as in put / oo as in food"),
        ("ai, ow, oy", "ae, au, oe: aisle, cow, boy"),
        ("k, g", "c and g are always hard: Kikero, not Sisero"),
        ("w", "v is w: weni, widi, wiki"),
        ("y", "consonantal i, as in yes: iūnctus = yoonk-tus"),
        ("kw", "qu"),
        ("kʰ pʰ tʰ", "Greek loans: k, p, t with a puff of breath"),
        ("CAPS", "stressed syllable, by the penultimate rule"),
    ],
    "ecclesiastical": [
        ("a e ee o oo", "pure Italian vowels; length changes stress, not quality"),
        ("e", "ae and oe are both e: caelum = CHE-loom"),
        ("ch", "c before e, i, ae, oe: as in church"),
        ("j", "g before e, i, ae, oe: as in gem"),
        ("sh", "sc before e, i"),
        ("ny", "gn, as in canyon"),
        ("(silent)", "h, except in mihi and nihil, where it is k: MEE-kee, NEE-keel"),
        ("v", "v as in English"),
        ("y", "consonantal i, as in yes"),
        ("CAPS", "stressed syllable, same position as classical"),
    ],
}
KEY_ANGLO = [
    ("a e ee o oo", "plain vowels; long and short no longer differ in sound, only in stress"),
    ("e", "ae and oe are both e: the medieval spelling terre for terrae records this"),
    ("ts", "c before e and i, as in bits; by the late 1200s it became s"),
    ("j", "g before e and i, and the letter j: as in judge"),
    ("(silent)", "h is not sounded: homo = omo"),
    ("v", "v as in English"),
    ("z", "s between vowels, as in French prison"),
    ("CAPS", "stressed syllable, by the classical penultimate rule, which medieval readers kept"),
    ("caution", "reconstructed from spelling and from French and English sound history; approximate"),
]

SCHEME_LABELS = {
    "anglo-latin": "Anglo-Latin: as a clerk in England read Latin around 1215 (approximate)",
    "classical": "Classical: restored pronunciation of Cicero's and Ovid's Rome",
    "ecclesiastical": "Ecclesiastical: Italianate church Latin",
}


def _respell_one(ipa: str, scheme: str) -> str:
    out, i = [], 0
    table = RESPELL[scheme]
    while i < len(ipa):
        for a, b in table:
            if ipa.startswith(a, i):
                out.append(b); i += len(a); break
        else:
            out.append(ipa[i]); i += 1
    return "".join(out)


def apply_quantity(word: str, table: dict[str, str]) -> tuple[str, bool]:
    key = ud.normalize("NFC", word.lower())
    if key in table:
        return ud.normalize("NFC", table[key]), True
    if any(c in ("\u0304", "\u0306") for c in ud.normalize("NFD", word)):
        return word, True        # a form that carries its own lengths (an edition token's n: meă, senātūs)
    return word, False


def phonemize(word: str, scheme: str, quantities: dict[str, str] | None = None, dialect: str | None = None, **_) -> dict:
    if scheme == "as-first-read":
        return national(word, dialect or "english", quantities)
    w = "".join(ch for ch in word if ch not in PUNCT)
    known = False
    if quantities is not None:
        w, known = apply_quantity(w, quantities)
    host_len = None
    if "+" in w:
        host, enc = w.split("+", 1)
        host_len = len(syllabify(host))
        w = host + enc
    # An enclitic is never guessed from spelling ("bene", "quisque" would break); only the
    # table's "+" marks one.
    syls = syllabify(w)
    if not syls:
        return {"ipa": w, "respell": w, "syllables": 0, "known": known}
    si = stress_index(syls, host_len)
    ipas = _syl_ipa(syls, scheme)
    spells = []
    for n, ip in enumerate(ipas):
        r = _respell_one(ip, scheme)
        spells.append(r.upper() if n == si and len(syls) > 1 else r)
    ipa = ".".join(("ˈ" if n == si and len(syls) > 1 else "") + ip for n, ip in enumerate(ipas))
    return {"ipa": ipa, "respell": "-".join(spells), "syllables": len(syls), "known": known}

KEY["anglo-latin"] = KEY_ANGLO


# ---------------------------------------------------------------- national pronunciations, 1600s
# "As first read" for early-modern Latin depends on the reader's country. The scheme
# `as-first-read` takes a `dialect`: english (Newton, Cambridge, 1680s) or french (Descartes,
# 1640s). Both are reconstructions from contemporary grammars and later accounts (W. S. Allen,
# Vox Latina, appendix); treat them as approximate.

_ENG_LONG = {"a": ("eɪ", "ay"), "e": ("iː", "ee"), "i": ("aɪ", "eye"), "y": ("aɪ", "eye"),
             "o": ("oʊ", "oh"), "u": ("juː", "yoo"), "ae": ("iː", "ee"), "oe": ("iː", "ee"), "au": ("ɔː", "aw"), "eu": ("juː", "yoo")}
_ENG_SHORT = {"a": ("æ", "a"), "e": ("ɛ", "e"), "i": ("ɪ", "i"), "y": ("ɪ", "i"),
              "o": ("ɒ", "o"), "u": ("ʌ", "u"), "ae": ("iː", "ee"), "oe": ("iː", "ee"), "au": ("ɔː", "aw"), "eu": ("juː", "yoo")}
_ENG_FINAL = {"a": ("ə", "uh"), "e": ("iː", "ee"), "i": ("aɪ", "eye"), "o": ("oʊ", "oh"), "u": ("juː", "yoo")}
_FR_V = {"a": ("a", "a"), "e": ("e", "e"), "i": ("i", "ee"), "y": ("i", "ee"), "o": ("o", "o"),
         "u": ("y", "ü"), "ae": ("e", "e"), "oe": ("e", "e"), "au": ("o", "o"), "eu": ("ø", "eu")}
_FR_NASAL = {"a": ("ɑ̃", "an"), "e": ("ɑ̃", "an"), "i": ("ɛ̃", "in"), "o": ("ɔ̃", "on"), "u": ("ɔ̃", "on")}


def _national(syls: list[Syl], stress: int, dialect: str) -> list[tuple[str, str]]:
    """(ipa, respell) per syllable for the English or French method."""
    flat: list[tuple[int, Seg]] = []
    for n, s in enumerate(syls):
        for seg in s.onset + [s.nucleus] + s.coda:
            flat.append((n, seg))
    ipa = [""] * len(syls)
    sp = [""] * len(syls)
    last = len(syls) - 1
    for k, (n, seg) in enumerate(flat):
        nxt = flat[k + 1][1] if k + 1 < len(flat) else None
        nxt2 = flat[k + 2][1] if k + 2 < len(flat) else None
        prev = flat[k - 1][1] if k > 0 else None
        t = seg.text
        if seg.vowel:
            syl = syls[n]
            if dialect == "english":
                open_ = not syl.coda
                if n == stress:
                    antepenult = len(syls) >= 3 and stress == len(syls) - 3
                    # antepenults shorten (VI-ri-bus), except before a single consonant plus i or e
                    # and another vowel, which keeps them long (RAY-di-us, kon-TRAY-ri-as)
                    before_hiatus = (n + 2 < len(syls) and syls[n + 1].nucleus.text in ("i", "e")
                                     and not syls[n + 1].coda and not syls[n + 2].onset)
                    shorten = antepenult and t != "u" and not before_hiatus
                    table = _ENG_LONG if open_ and not shorten else _ENG_SHORT
                elif n == last and open_:
                    table = _ENG_FINAL if t in _ENG_FINAL else _ENG_SHORT
                elif open_ and t == "u":
                    table = _ENG_LONG                      # u stays yoo in open syllables: mū-TAY-ree
                else:
                    table = _ENG_SHORT
                if n == last and t == "e" and syl.coda and syl.coda[-1].text == "s" and len(syl.coda) == 1:
                    a, b = ("iː", "ee")                    # final -es = eez: actiones, partes
                else:
                    a, b = table.get(t, (t, t))
                if b == "eye" and sp[n]:
                    b = "ye"                               # after a consonant: NYE-sye, SEN-dye
            else:
                nxt_onset = syls[n + 1].onset[0].text if n + 1 < len(syls) and syls[n + 1].onset else ""
                nasal = (syl.coda and syl.coda[0].text in ("m", "n") and n != last
                         and nxt_onset not in ("m", "n"))    # no nasal vowel before another m or n: omnium
                a, b = _FR_NASAL[t] if nasal and t in _FR_NASAL else _FR_V.get(t, (t, t))
                if n == last and t == "u" and syl.coda and syl.coda[0].text in ("m", "n"):
                    a, b = ("ɔ", "o")                      # final -um = om: sum, dominum
            ipa[n] += a; sp[n] += b
            continue
        front = nxt is not None and nxt.vowel and (nxt.text[0] in "eiy" or nxt.text in ("ae", "oe"))
        if t == "c":
            a, b = ("s", "s") if front else ("k", "k")
        elif t == "g":
            if front:
                a, b = ("dʒ", "j") if dialect == "english" else ("ʒ", "zh")
            else:
                a, b = ("ɡ", "g")
        elif t == "j":
            a, b = ("dʒ", "j") if dialect == "english" else ("ʒ", "zh")
        elif t == "qu":
            a, b = ("kw", "kw") if dialect == "english" else ("k", "k")
        elif t == "gu":
            a, b = ("ɡw", "gw") if dialect == "english" else ("ɡ", "g")
        elif t == "t" and nxt is not None and nxt.text == "i" and nxt2 is not None and nxt2.vowel and k > 0 \
                and not (prev is not None and prev.text in ("s", "t", "k")):
            a, b = ("ʃ", "sh") if dialect == "english" else ("s", "s")
        elif t == "s" and dialect == "french" and prev is not None and prev.vowel and nxt is not None and nxt.vowel:
            a, b = ("z", "z")
        elif t == "s" and dialect == "english" and nxt is None and prev is not None and prev.text == "e" and n == last:
            a, b = ("z", "z")                              # English method: final -es = eez
        elif t == "h":
            a, b = ("h", "h") if dialect == "english" else ("", "")
        elif t == "ph":
            a, b = ("f", "f")
        elif t in ("ch", "th"):
            a, b = (t[0], t[0])
        elif t == "k" and dialect == "french" and nxt is not None and nxt.text == "s" and k <= 2 \
                and flat[0][1].text == "e":
            a, b = ("ɡ", "g")                              # ex- before a vowel = egz: existere
        elif t == "s" and dialect == "french" and prev is not None and prev.text == "k" and k <= 3 \
                and nxt is not None and nxt.vowel and flat[0][1].text == "e":
            a, b = ("z", "z")
        elif t in ("m", "n") and dialect == "french" and prev is not None and prev.vowel and seg in syls[n].coda \
                and n != last and _FR_NASAL.get(prev.text) \
                and not (n + 1 < len(syls) and syls[n + 1].onset and syls[n + 1].onset[0].text in ("m", "n")):
            a, b = ("", "")                                # absorbed into the nasal vowel
        else:
            a, b = (t, t)
        ipa[n] += a; sp[n] += b
    return list(zip(ipa, sp))


def national(word: str, dialect: str, quantities: dict[str, str] | None = None) -> dict:
    w = "".join(ch for ch in word if ch not in PUNCT)
    known = False
    if quantities is not None:
        w, known = apply_quantity(w, quantities)
    host_len = None
    if "+" in w:
        host, enc = w.split("+", 1)
        host_len = len(syllabify(host))
        w = host + enc
    syls = syllabify(w)
    if not syls:
        return {"ipa": w, "respell": w, "syllables": 0, "known": known}
    stress = len(syls) - 1 if dialect == "french" else stress_index(syls, host_len)
    parts = _national(syls, stress, dialect)
    one = len(syls) == 1
    ipa = ".".join(("ˈ" if j == stress and not one else "") + p[0] for j, p in enumerate(parts))
    resp = "-".join(p[1].upper() if j == stress and not one else p[1] for j, p in enumerate(parts))
    return {"ipa": ipa, "respell": resp, "syllables": len(syls), "known": known}


KEY["as-first-read"] = [
    ("", "Each author's Latin as read in his own country: Newton's in the English manner of the 1680s, Descartes's in the French manner of the 1640s. Reconstructed from contemporary grammars; approximate."),
    ("ay, ee, eye, oh, yoo", "English method: a stressed vowel in an open syllable takes its English long value, so statu = STAY-tyoo"),
    ("sh", "English method: ti before a vowel, as in mutation"),
    ("ee (final e), eye (final i)", "English method: omne = OM-nee, dirigi = DI-ri-jye"),
    ("ü", "French method: u as in French tu"),
    ("an, on, in", "French method: nasal vowels before m or n"),
    ("zh", "French method: g before e and i, and j, as in measure"),
    ("CAPS", "stress: Latin position in the English method; always the last syllable in the French method"),
]
# as-first-read reads each section in its author's national manner (the section's `dialect`); a work
# shows only the key rows for the dialects it uses (key_for), so a page on Descartes does not explain
# the English method
KEY_BY_DIALECT = {"as-first-read": {
    "english": [
        ("", "Latin as read in England in the 1680s: the English method. Reconstructed from contemporary grammars; approximate."),
        ("ay, ee, eye, oh, yoo", "a stressed vowel in an open syllable takes its English long value, so statu = STAY-tyoo"),
        ("sh", "ti before a vowel, as in mutation"),
        ("ee (final e), eye (final i)", "omne = OM-nee, dirigi = DI-ri-jye"),
        ("CAPS", "stress: in the Latin position"),
    ],
    "french": [
        ("", "Latin as read in France in the 1640s: the French method. Reconstructed from contemporary grammars; approximate."),
        ("ü", "u as in French tu"),
        ("an, on, in", "nasal vowels before m or n"),
        ("zh", "g before e and i, and j, as in measure"),
        ("CAPS", "stress: always the last syllable"),
    ],
}}
SCHEME_LABELS["as-first-read"] = "As first read: in the author's own country's manner (approximate)"


def key_for(scheme: str, dialects: set[str]) -> list:
    """The key for a scheme, narrowed to the dialects a work uses where the scheme is read by dialect.
    A work with a dialect the narrowed key does not cover gets the whole key."""
    by = KEY_BY_DIALECT.get(scheme)
    if not by or not dialects or not dialects <= set(by):
        return KEY[scheme]
    if len(dialects) == 1:
        return by[next(iter(dialects))]
    return KEY[scheme]


# ---------------------------------------------------------------- humanist readings, 1480s to 1510s
# Three more national manners of reading Latin, for humanist authors of the generation before
# the reforms of pronunciation. Each is its own scheme, so each has its own key; the same rules
# are also reachable through `as-first-read` with a section `dialect` (dutch, tudor, italian).
# All three keep the classical stress position (the penultimate rule), as readers of the time
# did. Vowel quantity sets only the stress; vowel quality follows the reader's own language.
#
#   low-countries     Latin in the Low Countries around 1500 (Erasmus): Dutch vowel values,
#                     long in open syllables and short in closed ones; u as Dutch uu (front
#                     rounded); g a fricative everywhere; soft c = s; ti before a vowel = tsi;
#                     ch = kh. Reconstructed from Middle Dutch sound history and the later
#                     Dutch school tradition; approximate.
#   tudor-english     Latin in England around 1516 (More): the English method at an earlier stage
#                     of the Great Vowel Shift. Stressed open vowels take English long values,
#                     but a is still aa, o is still aw, i is a glide ei, and short u is u as in
#                     put; ti before a vowel = si, not yet sh. Approximate.
#   italian-humanist  Latin in northern Italy in the 1480s (Pico): Italian vowels, soft c = ch,
#                     soft g = j, gn = ny, sc before e and i = sh, ti before a vowel = tsi, h
#                     silent, s between vowels = z (a northern trait). Close to the later
#                     ecclesiastical reading, which descends from it. Approximate.

HUMANIST = {"low-countries": "dutch", "tudor-english": "tudor", "italian-humanist": "italian"}

_NL_LONG = {"a": ("aː", "aa"), "e": ("eː", "ay"), "i": ("iː", "ee"), "y": ("iː", "ee"), "o": ("oː", "oh"),
            "u": ("yː", "üü"), "ae": ("eː", "ay"), "oe": ("eː", "ay"), "au": ("ɑu", "ow"), "eu": ("øː", "eu")}
_NL_SHORT = {"a": ("ɑ", "a"), "e": ("ɛ", "e"), "i": ("ɪ", "i"), "y": ("ɪ", "i"), "o": ("ɔ", "o"),
             "u": ("ʏ", "ü"), "ae": ("eː", "ay"), "oe": ("eː", "ay"), "au": ("ɑu", "ow"), "eu": ("øː", "eu")}
_TU_LONG = {"a": ("aː", "aa"), "e": ("iː", "ee"), "i": ("əi", "ei"), "y": ("əi", "ei"), "o": ("ɔː", "aw"),
            "u": ("iu", "yoo"), "ae": ("iː", "ee"), "oe": ("iː", "ee"), "au": ("au", "ow")}
_TU_SHORT = {"a": ("a", "a"), "e": ("ɛ", "e"), "i": ("ɪ", "i"), "y": ("ɪ", "i"), "o": ("ɔ", "o"),
             "u": ("ʊ", "u"), "ae": ("iː", "ee"), "oe": ("iː", "ee"), "au": ("au", "ow")}
_TU_FINAL = {"a": ("a", "a"), "e": ("iː", "ee"), "i": ("əi", "ei"), "y": ("əi", "ei"), "o": ("ɔː", "aw"), "u": ("iu", "yoo")}
_IT_V = {"a": ("a", "a"), "e": ("e", "e"), "i": ("i", "ee"), "y": ("i", "ee"), "o": ("o", "o"),
         "u": ("u", "oo"), "ae": ("ɛ", "e"), "oe": ("ɛ", "e"), "au": ("au", "ow")}


def _humanist(syls: list[Syl], stress: int, dialect: str) -> list[tuple[str, str]]:
    """(ipa, respell) per syllable for the dutch, tudor and italian readings."""
    flat: list[tuple[int, Seg]] = []
    for n, s in enumerate(syls):
        for seg in s.onset + [s.nucleus] + s.coda:
            flat.append((n, seg))
    ipa = [""] * len(syls)
    sp = [""] * len(syls)
    last = len(syls) - 1

    def front(seg: Seg | None) -> bool:
        return seg is not None and seg.vowel and (seg.text[0] in "eiy" or seg.text in ("ae", "oe"))

    for k, (n, seg) in enumerate(flat):
        nxt = flat[k + 1][1] if k + 1 < len(flat) else None
        nxt2 = flat[k + 2][1] if k + 2 < len(flat) else None
        prev = flat[k - 1][1] if k > 0 else None
        t = seg.text
        if seg.vowel:
            syl = syls[n]
            open_ = not syl.coda
            if dialect == "dutch":
                a, b = (_NL_LONG if open_ else _NL_SHORT).get(t, (t, t))
            elif dialect == "tudor":
                if n == stress:
                    antepenult = len(syls) >= 3 and stress == len(syls) - 3
                    before_hiatus = (n + 2 < len(syls) and syls[n + 1].nucleus.text in ("i", "e")
                                     and not syls[n + 1].coda and not syls[n + 2].onset)
                    # i stays short here even before hiatus (Fabricius = fa-BRI-si-us)
                    shorten = antepenult and t != "u" and not (before_hiatus and t not in ("i", "y"))
                    table = _TU_LONG if open_ and not shorten else _TU_SHORT
                elif n == last and open_:
                    table = _TU_FINAL if t in _TU_FINAL else _TU_SHORT
                elif open_ and t == "u":
                    table = _TU_LONG
                else:
                    table = _TU_SHORT
                if n == last and t == "e" and len(syl.coda) == 1 and syl.coda[0].text == "s":
                    a, b = ("iː", "ee")                    # final -es = eez
                else:
                    a, b = table.get(t, (t, t))
            else:
                a, b = _IT_V.get(t, (t, t))
            ipa[n] += a; sp[n] += b
            continue
        ti = (t == "t" and nxt is not None and nxt.text == "i" and nxt2 is not None and nxt2.vowel and k > 0
              and not (prev is not None and prev.text in ("s", "t", "k")))
        if t == "c" and prev is not None and prev.text == "s" and front(nxt):
            a, b = ("", "")                                # sc before e, i: one sound, written at the s
        elif t == "s" and nxt is not None and nxt.text == "c" and front(nxt2):
            a, b = ("ʃ", "sh") if dialect == "italian" else ("s", "s")
        elif t == "c":
            if front(nxt):
                a, b = ("tʃ", "ch") if dialect == "italian" else ("s", "s")
            else:
                a, b = ("k", "k")
        elif t == "g":
            if dialect == "dutch":
                a, b = ("ɣ", "gh")
            elif dialect == "italian" and nxt is not None and nxt.text == "n":
                a, b = ("", "")                            # gn = ny, written at the n
            elif front(nxt):
                a, b = ("dʒ", "j")
            else:
                a, b = ("ɡ", "g")
        elif t == "n" and dialect == "italian" and prev is not None and prev.text == "g":
            a, b = ("ɲ", "ny")
        elif t == "j":
            a, b = ("dʒ", "j") if dialect == "tudor" else ("j", "y")
        elif t == "qu":
            a, b = ("kw", "kw")
        elif t == "gu":
            a, b = ("ɡw", "gw")
        elif ti:
            a, b = ("s", "s") if dialect == "tudor" else ("ts", "ts")
        elif t == "s" and prev is not None and prev.vowel and nxt is not None and nxt.vowel:
            a, b = ("z", "z")                              # s between vowels is voiced in all three
        elif t == "s" and dialect == "tudor" and nxt is None and prev is not None and prev.text == "e" and n == last:
            a, b = ("z", "z")
        elif t == "h":
            a, b = ("", "") if dialect == "italian" else ("h", "h")
        elif t == "ch":
            a, b = ("x", "kh") if dialect == "dutch" else ("k", "k")
        elif t == "ph":
            a, b = ("f", "f")
        elif t == "th":
            a, b = ("t", "t")
        elif t == "z":
            a, b = ("dz", "dz") if dialect == "italian" else ("z", "z")
        elif t == "n" and nxt is not None and nxt.text in ("c", "g", "qu", "gu", "k") and not (dialect == "italian" and nxt.text == "g" and nxt2 is not None and nxt2.text == "n"):
            a, b = ("ŋ", "ng")
        else:
            a, b = (t, t)
        ipa[n] += a; sp[n] += b
    return list(zip(ipa, sp))


def humanist(word: str, dialect: str, quantities: dict[str, str] | None = None) -> dict:
    w = "".join(ch for ch in word if ch not in PUNCT)
    known = False
    if quantities is not None:
        w, known = apply_quantity(w, quantities)
    host_len = None
    if "+" in w:
        host, enc = w.split("+", 1)
        host_len = len(syllabify(host))
        w = host + enc
    syls = syllabify(w)
    if not syls:
        return {"ipa": w, "respell": w, "syllables": 0, "known": known}
    stress = stress_index(syls, host_len)
    parts = _humanist(syls, stress, dialect)
    one = len(syls) == 1
    ipa = ".".join(("ˈ" if j == stress and not one else "") + p[0] for j, p in enumerate(parts))
    resp = "-".join(p[1].upper() if j == stress and not one else p[1] for j, p in enumerate(parts))
    return {"ipa": ipa, "respell": resp, "syllables": len(syls), "known": known}


_phonemize_v01 = phonemize


def phonemize(word: str, scheme: str, quantities: dict[str, str] | None = None, dialect: str | None = None, **kw) -> dict:  # noqa: F811
    """Adds the humanist schemes; every other scheme and dialect goes through unchanged."""
    if scheme in HUMANIST:
        return humanist(word, HUMANIST[scheme], quantities)
    if scheme == "as-first-read" and dialect in HUMANIST.values():
        return humanist(word, dialect, quantities)
    return _phonemize_v01(word, scheme, quantities, dialect=dialect, **kw)


KEY["low-countries"] = [
    ("", "Latin as read in the Low Countries around 1500, Erasmus's own country and generation. Reconstructed from Middle Dutch sound history and the later Dutch school tradition; approximate."),
    ("aa, ay, ee, oh, üü", "a vowel in an open syllable is long: a as in father, e as in they (no glide), i as in machine, o as in go (no glide), u as Dutch uu or French u"),
    ("a, e, i, o, ü", "a vowel in a closed syllable is short; ü is short Dutch u, as in Dutch put"),
    ("ay", "ae and oe are both long e"),
    ("gh", "g is a voiced throat fricative, as in Dutch goed, before every vowel"),
    ("kh", "ch, as in Scottish loch"),
    ("s", "c before e and i"),
    ("ts", "ti before a vowel: gratia = GHRAA-tsee-aa"),
    ("z", "s between vowels"),
    ("y", "consonantal i, as in yes"),
    ("CAPS", "stressed syllable, by the classical penultimate rule"),
]
KEY["tudor-english"] = [
    ("", "Latin as read in England around 1516, Thomas More's generation: the English method at an earlier stage of the Great Vowel Shift than Newton's. Approximate."),
    ("aa, ee, ei, aw, yoo", "a stressed vowel in an open syllable takes its English long value of the time: a as in father, e as in see, i as a glide from uh to ee, o as in law, u as you"),
    ("u", "short u as in put; the vowel of cut came later"),
    ("ee (final e), ei (final i)", "a final e is ee and a final i is ei"),
    ("s", "c before e and i; also ti before a vowel, as si (later sh)"),
    ("j", "g before e and i, and consonantal i, as in judge"),
    ("z", "s between vowels and in final -es, as in English Caesar"),
    ("CAPS", "stressed syllable, by the classical penultimate rule"),
]
KEY["italian-humanist"] = [
    ("", "Latin as read in northern Italy in the 1480s, Pico's country and decade. Close to the later ecclesiastical reading; approximate."),
    ("a e ee o oo", "Italian vowels; length changes the stress, not the quality"),
    ("e", "ae and oe are both e"),
    ("ch", "c before e, i, ae, oe, as in church"),
    ("j", "g before e, i, ae, oe, as in gem"),
    ("sh", "sc before e and i"),
    ("ny", "gn, as in canyon"),
    ("ts", "ti before a vowel: gratia = GRA-tsee-a"),
    ("z", "s between vowels, as in northern Italian rosa"),
    ("(silent)", "h is not sounded: homo = O-mo"),
    ("CAPS", "stressed syllable, by the classical penultimate rule"),
]
SCHEME_LABELS["low-countries"] = "As first read: Latin in the Low Countries around 1500 (approximate)"
SCHEME_LABELS["tudor-english"] = "As first read: Latin in England around 1516 (approximate)"
SCHEME_LABELS["italian-humanist"] = "As first read: Latin in northern Italy in the 1480s (approximate)"


# ---------------------------------------------------------------- German reading, about 1517
# Latin as read in Saxony around 1517 (Luther at Wittenberg). Added as its own scheme, after the
# humanist ones, so that no existing scheme changes. The evidence is indirect: the later German
# school pronunciation of Latin (which kept c = ts, qu = kv, hard g, ti = tsi into the 1800s), the
# sound system of Early New High German (open-syllable lengthening, final devoicing, z = ts, the
# letter v = f), and humanist complaints about German habits of reading, such as Erasmus's in
# De recta pronuntiatione (1528). No description of Luther's own Latin survives. Approximate.
#
#   german-humanist   stressed vowels in open syllables long, all others short (the German
#                     lengthening rule); ae and oe = long e; c before e, i, y, ae, oe = ts, so sc
#                     there = sts; g always hard; qu = kv; consonantal u/v = f (the weakest point:
#                     v or w is also possible); z = ts; ti before a vowel = tsi; s before a vowel at
#                     the start of a word or between vowels = z; final b, d, g devoiced to p, t, k;
#                     h sounded; ch = k, ph = f, th = t. Stress by the classical penultimate rule.
#
# Abbreviations in early prints (.i. for id est, S. for sacrae, R. P. for reverendo patre) are read
# through the quantity table. A work may key the printed form with its punctuation or capital
# (".i", "S"); this lookup applies only when such a key exists, so works without one are unchanged.

_DE_LONG = {"a": ("aː", "aa"), "e": ("eː", "ay"), "i": ("iː", "ee"), "y": ("yː", "üü"), "o": ("oː", "oh"),
            "u": ("uː", "oo"), "ae": ("eː", "ay"), "oe": ("eː", "ay"), "au": ("au", "ow")}
_DE_SHORT = {"a": ("a", "a"), "e": ("ɛ", "e"), "i": ("ɪ", "i"), "y": ("ʏ", "ü"), "o": ("ɔ", "o"),
             "u": ("ʊ", "u"), "ae": ("eː", "ay"), "oe": ("eː", "ay"), "au": ("au", "ow")}
_DE_DEVOICE = {"b": ("p", "p"), "d": ("t", "t"), "g": ("k", "k")}


def _german(syls: list[Syl], stress: int) -> list[tuple[str, str]]:
    """(ipa, respell) per syllable for the German reading of about 1517."""
    flat: list[tuple[int, Seg]] = []
    for n, s in enumerate(syls):
        for seg in s.onset + [s.nucleus] + s.coda:
            flat.append((n, seg))
    ipa = [""] * len(syls)
    sp = [""] * len(syls)

    def front(seg: Seg | None) -> bool:
        return seg is not None and seg.vowel and (seg.text[0] in "eiy" or seg.text in ("ae", "oe"))

    for k, (n, seg) in enumerate(flat):
        nxt = flat[k + 1][1] if k + 1 < len(flat) else None
        nxt2 = flat[k + 2][1] if k + 2 < len(flat) else None
        prev = flat[k - 1][1] if k > 0 else None
        t = seg.text
        if seg.vowel:
            open_ = not syls[n].coda
            a, b = (_DE_LONG if (n == stress and open_) else _DE_SHORT).get(t, (t, t))
            ipa[n] += a; sp[n] += b
            continue
        if t == "c":
            a, b = ("ts", "ts") if front(nxt) else ("k", "k")
        elif t in ("v", "u"):
            a, b = ("f", "f")
        elif t == "qu":
            a, b = ("kv", "kv")
        elif t == "gu":
            a, b = ("ɡv", "gv")
        elif t == "j":
            a, b = ("j", "y")
        elif t == "z":
            a, b = ("ts", "ts")
        elif t == "t" and nxt is not None and nxt.text == "i" and nxt2 is not None and nxt2.vowel and k > 0 \
                and not (prev is not None and prev.text in ("s", "t", "k")):
            a, b = ("ts", "ts")
        elif t == "s" and nxt is not None and nxt.vowel and (prev is None or prev.vowel):
            a, b = ("z", "z")
        elif t in _DE_DEVOICE and nxt is None:
            a, b = _DE_DEVOICE[t]
        elif t == "g":
            a, b = ("ɡ", "g")
        elif t == "ch":
            a, b = ("k", "k")
        elif t == "ph":
            a, b = ("f", "f")
        elif t == "th":
            a, b = ("t", "t")
        elif t == "n" and nxt is not None and nxt.text in ("c", "g", "qu", "gu", "k"):
            a, b = ("ŋ", "ng")
        else:
            a, b = (t, t)
        ipa[n] += a; sp[n] += b
    return list(zip(ipa, sp))


def german(word: str, quantities: dict[str, str] | None = None) -> dict:
    w = "".join(ch for ch in word if ch not in PUNCT)
    known = False
    if quantities is not None:
        w, known = apply_quantity(w, quantities)
    host_len = None
    if "+" in w:
        host, enc = w.split("+", 1)
        host_len = len(syllabify(host))
        w = host + enc
    syls = syllabify(w)
    if not syls:
        return {"ipa": w, "respell": w, "syllables": 0, "known": known}
    stress = stress_index(syls, host_len)
    parts = _german(syls, stress)
    one = len(syls) == 1
    ipa = ".".join(("ˈ" if j == stress and not one else "") + p[0] for j, p in enumerate(parts))
    resp = "-".join(p[1].upper() if j == stress and not one else p[1] for j, p in enumerate(parts))
    return {"ipa": ipa, "respell": resp, "syllables": len(syls), "known": known}


def _printed_key(word: str, quantities: dict[str, str] | None):
    """A table may key an abbreviation as printed (".i", "S", "XII"). Only such keys change the
    lookup: the entry is moved under the plain form for this one word."""
    if not quantities:
        return quantities
    plain = "".join(ch for ch in word if ch not in PUNCT).lower()
    for raw in (word, word.lower()):
        if raw != plain and raw in quantities:
            from collections import ChainMap
            return ChainMap({plain: quantities[raw]}, quantities)
    return quantities


_phonemize_v02 = phonemize


def phonemize(word: str, scheme: str, quantities: dict[str, str] | None = None, dialect: str | None = None, **kw) -> dict:  # noqa: F811
    """Adds the German reading and printed-form abbreviation keys; everything else unchanged."""
    quantities = _printed_key(word, quantities)
    if scheme == "german-humanist" or (scheme == "as-first-read" and dialect == "german"):
        return german(word, quantities)
    return _phonemize_v02(word, scheme, quantities, dialect=dialect, **kw)


KEY["german-humanist"] = [
    ("", "Latin as read in Saxony around 1517, Luther's country and decade. Reconstructed from the later German school pronunciation of Latin and from the sound history of Early New High German; no description of Luther's own Latin survives. Approximate."),
    ("aa, ay, ee, oh, oo", "a stressed vowel in an open syllable is long: a as in father, e as in they (no glide), i as in machine, o as in go (no glide), u as in food"),
    ("a, e, i, o, u", "every other vowel is short: u as in put"),
    ("ay", "ae and oe are both long e; the prints often write plain e (pena for poena)"),
    ("ts", "c before e, i, y, ae, oe, as in German Zeit: Cicero = TSEE-tse-ro; also z, and ti before a vowel (gratia = GRAA-tsi-a)"),
    ("sts", "sc before e and i: scilicet = stsi-LI-tset"),
    ("g", "g is always hard, as in get, even before e and i"),
    ("kv", "qu, as in German Quelle"),
    ("f", "consonantal u or v, as German v in Vater: vita = FEE-ta. The least certain point: v or w is also possible"),
    ("z", "s before a vowel at the start of a word or between vowels, as in German Sonne"),
    ("t, p, k (final)", "final d, b, g lose their voice, as in German: ad = at, quod = kvot"),
    ("ü", "y, as in German über"),
    ("CAPS", "stressed syllable, by the classical penultimate rule"),
]
SCHEME_LABELS["german-humanist"] = "As first read: Latin in Saxony around 1517 (approximate)"


# ---------------------------------------------------------------- Norman reading, about 1070
# Latin as a cleric trained in Normandy, or in England after 1066, most likely read it around
# 1070 (the captions of the Bayeux Tapestry). Added as its own scheme, after all the others, so no
# existing scheme changes. The evidence is indirect and later than the text in several places:
#
#   - Old French sound history. Latin c before e and i had become [ts] in French (cent, cire),
#     and g before e and i, with consonantal i, had become [dʒ] (gent, jeune); both kept those
#     values until the 1200s, when they simplified to [s] and [ʒ]. Clerks are assumed to have read
#     Latin letters with the values the same letters had in their French (Roger Wright's argument
#     that Latin was read aloud in the vernacular manner until the Carolingian reform, and that
#     the reform restored one sound per letter but not Roman values).
#   - Anglo-Norman and Old French spelling, which write ce/ci for [ts] and g/j for [dʒ], drop
#     Latin h (ome, ore), and write e for Latin ae and oe; the captions themselves write
#     PRELIUM and EDIFICARE for proelium and aedificare.
#   - Later descriptions of French reading of Latin (the French method of the 1500s to 1800s,
#     W. S. Allen, Vox Latina, appendix), which keeps soft c as s, soft g as zh, u as French u,
#     and final stress. Of these only u as [y] is projected back here: French had fronted Latin u
#     to [y] well before 1066, so a French-speaking reader most likely said [y] in Latin too.
#     Final stress is not projected back: rhythmic Latin verse and the cursus of 11th-century
#     prose still depend on the Latin penultimate accent, so clerks of this date kept it.
#
#   anglo-norman   c before e, i, y, ae, oe = ts; g there and the letter j = dʒ; h silent;
#                  consonantal u/v = v; w (VV on the tapestry) = w; qu = kw; ti before a vowel
#                  = tsi; s between vowels = z; ae and oe = e; u = y (French u); length is not
#                  heard, only stress; ch = k, ph = f, th = t, x = ks, ð (Old English) = ð.
#                  Stress by the classical penultimate rule.
#
# Weakest points: u as [y] (some scholars date the fronting later or doubt it carried over to
# Latin); h, which Norman French kept in Germanic words (hache, haste), so Harold may have
# kept his h; and whether qu was still [kw]. Names (Harold, Willelm, Bagias, Pevenese, Hestinga)
# are read as written, through the same rules.

_NOR_V = {"a": ("a", "a"), "e": ("ɛ", "e"), "i": ("i", "ee"), "y": ("i", "ee"), "o": ("ɔ", "o"),
          "u": ("y", "ü"), "ae": ("ɛ", "e"), "oe": ("ɛ", "e"), "au": ("au", "ow")}


def _norman(syls: list[Syl]) -> list[tuple[str, str]]:
    """(ipa, respell) per syllable for the Norman reading of about 1070."""
    flat: list[tuple[int, Seg]] = []
    for n, s in enumerate(syls):
        for seg in s.onset + [s.nucleus] + s.coda:
            flat.append((n, seg))
    ipa = [""] * len(syls)
    sp = [""] * len(syls)

    def front(seg: Seg | None) -> bool:
        return seg is not None and seg.vowel and (seg.text[0] in "eiy" or seg.text in ("ae", "oe"))

    for k, (n, seg) in enumerate(flat):
        nxt = flat[k + 1][1] if k + 1 < len(flat) else None
        nxt2 = flat[k + 2][1] if k + 2 < len(flat) else None
        prev = flat[k - 1][1] if k > 0 else None
        t = seg.text
        if seg.vowel:
            a, b = _NOR_V.get(t, (t, t))
            ipa[n] += a; sp[n] += b
            continue
        if t == "c":
            a, b = ("ts", "ts") if front(nxt) else ("k", "k")
        elif t == "g":
            a, b = ("dʒ", "j") if front(nxt) else ("ɡ", "g")
        elif t == "j":
            a, b = ("dʒ", "j")
        elif t == "qu":
            a, b = ("kw", "kw")
        elif t == "gu":
            a, b = ("ɡw", "gw")
        elif t == "t" and nxt is not None and nxt.text == "i" and nxt2 is not None and nxt2.vowel and k > 0 \
                and not (prev is not None and prev.text in ("s", "t", "k")):
            a, b = ("ts", "ts")
        elif t == "s" and prev is not None and prev.vowel and nxt is not None and nxt.vowel:
            a, b = ("z", "z")
        elif t == "h":
            a, b = ("", "")
        elif t in ("ch", "k"):
            a, b = ("k", "k")
        elif t == "ph":
            a, b = ("f", "f")
        elif t == "th":
            a, b = ("t", "t")
        elif t == "ð":
            a, b = ("ð", "dh")
        elif t == "z":
            a, b = ("dz", "dz")
        elif t == "n" and nxt is not None and nxt.text in ("c", "g", "qu", "gu", "k"):
            a, b = ("ŋ", "ng")
        else:
            a, b = (t, t)
        ipa[n] += a; sp[n] += b
    return list(zip(ipa, sp))


def norman(word: str, quantities: dict[str, str] | None = None) -> dict:
    w = "".join(ch for ch in word if ch not in PUNCT)
    known = False
    if quantities is not None:
        w, known = apply_quantity(w, quantities)
    host_len = None
    if "+" in w:
        host, enc = w.split("+", 1)
        host_len = len(syllabify(host))
        w = host + enc
    syls = syllabify(w)
    if not syls:
        return {"ipa": w, "respell": w, "syllables": 0, "known": known}
    stress = stress_index(syls, host_len)
    parts = _norman(syls)
    one = len(syls) == 1
    ipa = ".".join(("ˈ" if j == stress and not one else "") + p[0] for j, p in enumerate(parts))
    resp = "-".join(p[1].upper() if j == stress and not one else p[1] for j, p in enumerate(parts))
    return {"ipa": ipa, "respell": resp, "syllables": len(syls), "known": known}


_phonemize_v03 = phonemize


def phonemize(word: str, scheme: str, quantities: dict[str, str] | None = None, dialect: str | None = None, **kw) -> dict:  # noqa: F811
    """Adds the Norman reading of about 1070; every other scheme goes through unchanged."""
    if scheme == "anglo-norman" or (scheme == "as-first-read" and dialect == "norman"):
        return norman(word, _printed_key(word, quantities))
    return _phonemize_v03(word, scheme, quantities, dialect=dialect, **kw)


KEY["anglo-norman"] = [
    ("", "Latin as a cleric trained in Normandy, or in England after 1066, most likely read it around 1070. Reconstructed from Old French and Anglo-Norman sound history and spelling, and from later accounts of French reading of Latin; no description of the period survives. Approximate."),
    ("a e ee o", "plain vowels; long and short no longer differ in sound, only in where the stress falls"),
    ("ü", "u, as in French tu: the French fronting of Latin u, assumed to carry over into Latin. The least certain point; oo is also possible"),
    ("e", "ae and oe are both e; the captions themselves write PRELIUM and EDIFICARE"),
    ("ts", "c before e and i, as in bits: Old French cent was tsent until the 1200s; also ti before a vowel"),
    ("j", "g before e and i, and the letter j, as in judge: Old French gent was jent"),
    ("(silent)", "h is not sounded: hic = eek. Norman French kept h in Germanic words, so Harold may have kept his"),
    ("v, w", "v as in English; w (written VV on the tapestry) as in English"),
    ("z", "s between vowels, as in French rose"),
    ("dh", "ð, the Old English letter in GYRÐ, as th in this"),
    ("CAPS", "stressed syllable, by the classical penultimate rule, which clerks of this date still kept"),
]
SCHEME_LABELS["anglo-norman"] = "As first read: Latin in Normandy and Norman England around 1070 (approximate)"


# ---------------------------------------------------------------- Danish reading, about 1200
# Latin as a Danish cleric most likely read it around 1200, when Saxo Grammaticus wrote the Gesta
# Danorum (about 1185 to 1208) for Archbishop Absalon and his successor Anders Sunesen. Added as its
# own scheme, after all the others, so no existing scheme changes. No description of how Danes
# sounded Latin at this date survives; the rules below rest on indirect evidence:
#
#   - Schooling. Absalon studied in Paris and in 1165 brought William, a canon of Sainte-Geneviève
#     there and later abbot of Æbelholt, to reform Danish houses; Anders Sunesen studied in Paris,
#     Italy and England (Arnold of Lübeck, Chronica Slavorum). The Danish church was
#     under Hamburg-Bremen until Lund became an archbishopric in 1103/04, and German clerics served
#     in Denmark throughout the 1100s. A Danish reader had French and German models, and his own
#     Danish sound system.
#   - Old Danish and Old Norse forms of Latin and Greek church names. Cecilia gives Danish Sidsel
#     and Icelandic Sesselja (c before e, i = s; Old Danish had no ts); Michael gives Danish Mikkel
#     (ch = k); Georgius gives Danish Jørgen, which may show g before e as j (see weakest points).
#   - The spellings of Holder's text, which follows medieval orthography: ci for ti before a vowel
#     (gracia, expedicione) shows ti and ci sounding alike, so ti there takes the value of c; e for
#     ae and oe (celum, pena) shows both as e; y for i in names (Syuardus, Sygne, Roskyldensis) and
#     Greek words (clypeo, lachrymis) shows y and i sounding alike; michi, which Holder prints 61
#     times against 7 mihi, shows the h of mihi said as k. (Holder prints nihil, never nichil, so
#     nihil keeps its h; these counts are for the whole of Holder's text, not book 9 alone.)
#   - Old Danish sound history: þ was becoming t at the start of words (Danish ting, tak beside
#     Icelandic þing, þakk) around this time, so th in Latin and in Norse names (Thora) = t; Old
#     Danish had no voiced z, so s between vowels stays s; it had h, so h is sounded.
#   - Quantitative verse. Saxo's poems in the Gesta and Anders Sunesen's Hexaemeron (about 1200)
#     are in classical metres, so these writers knew vowel quantity; the classical penultimate
#     stress rule is kept.
#
#   danish-medieval  c before e, i, y, ae, oe = s (so sc there is s + s); ti before a vowel = si (not
#                    after s, t, x, or at the start of a word); g always hard, gn = g + n; j and
#                    consonantal i = j; consonantal u, v and w = v; qu = kv, gu after n = gv;
#                    h sounded, except between the vowels of mihi, where it is k, as the
#                    spelling michi shows; ch = k (so michi and nichil as written give k), ph = f,
#                    th = t, x = ks, z = s; s between vowels = s; ae and oe = e; y = i; u = u;
#                    length is not heard, only stress. Stress by the classical penultimate rule.
#
# Medieval spelling is read as written. Consonantal u is found from the spelling: at the start of
# a word before a vowel (uirtus, uel), and between vowels (Siuardus, Syuardus, nouus); a word
# beginning iu before another vowel is I + v (Iuarus, Iuo), and iuu before a vowel is j + u + v
# (iuuenis). i between vowels is j (cuius, eius, maior). A word not in the quantity table as
# printed is looked up again with its consonantal u written v (uirtus as virtus).
#
# Weakest points: c before front vowels as s rather than ts (a Paris-trained reader of about 1200
# may still have said ts, as French did until the 1200s); g before e and i kept hard (Jørgen may
# instead show a soft j, though Low German Jürgen offers another route for that name); h sounded
# (French-trained readers dropped it); v rather than w for consonantal u and w (the Danish change
# of w to v is not securely dated); vowel length not heard (the Scandinavian lengthening of
# stressed vowels in open syllables may already have reached Latin reading in Denmark, as the
# German rule does in german-humanist); u as u rather than French ü. Norse names (Regnerus,
# Siuardus, Waldemarus) take the Latin stress rule like any other word, and a Dane may have
# stressed them on the first syllable as in Danish; the quantity table decides. The date of þ to t
# in Danish is approximate, so a Dane may still have said þ in Norse names. A consonant
# followed by uu is read as u + u (tuus, fluuius), so seruus and paruus need a table entry.

_DK_V = {"a": ("a", "a"), "e": ("ɛ", "e"), "i": ("i", "ee"), "y": ("i", "ee"), "o": ("ɔ", "o"),
         "u": ("u", "oo"), "ae": ("ɛ", "e"), "oe": ("ɛ", "e"), "au": ("au", "ow")}


def _dk_consonantal(w: str) -> str:
    """Write the consonantal u of medieval spelling as v, and i between vowels as j, so that
    syllabify sees consonants. Macrons and the enclitic + are kept."""
    units: list[str] = []
    for ch in ud.normalize("NFD", w):
        if ud.combining(ch) and units:
            units[-1] += ch
        else:
            units.append(ch)
    base = [u[0].lower() for u in units]
    out = list(units)

    def vowel(k: int) -> bool:
        if not (0 <= k < len(base)) or base[k] not in VOWELS or out[k][0] in "vj":
            return False
        if base[k] == "u" and k > 0 and (base[k - 1] == "q" or (base[k - 1] == "g" and k > 1 and base[k - 2] == "n")):
            return False                     # the u of qu and ngu is not a vowel
        return True

    start = 0
    if len(base) > 2 and base[0] == "i" and base[1] == "u":
        if base[2] == "u" and vowel(3):
            out[0] = "j" + out[0][1:]; out[2] = "v" + out[2][1:]; start = 3    # iuuenis
        elif vowel(2) and base[2] != "u":
            out[1] = "v" + out[1][1:]; start = 2                              # Iuarus, Iuo
    for k in range(start, len(base)):
        if base[k] == "u" and vowel(k) and vowel(k + 1) and (k == 0 or vowel(k - 1)):
            out[k] = "v" + out[k][1:]
        elif base[k] == "i" and k > 0 and vowel(k) and vowel(k - 1) and vowel(k + 1):
            out[k] = "j" + out[k][1:]
    return ud.normalize("NFC", "".join(out))


def _danish(syls: list[Syl], plain: str) -> list[tuple[str, str]]:
    """(ipa, respell) per syllable for the Danish reading of about 1200. plain is the word in
    lowercase letters, used for the h of mihi."""
    flat: list[tuple[int, Seg]] = []
    for n, s in enumerate(syls):
        for seg in s.onset + [s.nucleus] + s.coda:
            flat.append((n, seg))
    ipa = [""] * len(syls)
    sp = [""] * len(syls)
    h_is_k = plain.startswith("mihi")

    def front(seg: Seg | None) -> bool:
        return seg is not None and seg.vowel and (seg.text[0] in "eiy" or seg.text in ("ae", "oe"))

    for k, (n, seg) in enumerate(flat):
        nxt = flat[k + 1][1] if k + 1 < len(flat) else None
        nxt2 = flat[k + 2][1] if k + 2 < len(flat) else None
        prev = flat[k - 1][1] if k > 0 else None
        t = seg.text
        if seg.vowel:
            a, b = _DK_V.get(t, (t, t))
            ipa[n] += a; sp[n] += b
            continue
        if t == "c":
            if front(nxt) and prev is not None and prev.text == "s" and flat[k - 1][0] == n:
                a, b = ("", "")              # sc before a front vowel, in one onset: s
            else:
                a, b = ("s", "s") if front(nxt) else ("k", "k")
        elif t == "t" and nxt is not None and nxt.text == "i" and nxt2 is not None and nxt2.vowel and k > 0 \
                and not (prev is not None and prev.text in ("s", "t", "k")):
            a, b = ("s", "s")
        elif t == "g":
            a, b = ("ɡ", "g")
        elif t == "j":
            a, b = ("j", "y")
        elif t in ("v", "w"):
            a, b = ("v", "v")
        elif t == "qu":
            a, b = ("kv", "kv")
        elif t == "gu":
            a, b = ("ɡv", "gv")
        elif t == "h":
            a, b = ("k", "k") if (h_is_k and prev is not None and prev.vowel and nxt is not None and nxt.vowel) else ("h", "h")
        elif t in ("ch", "k"):
            a, b = ("k", "k")
        elif t == "ph":
            a, b = ("f", "f")
        elif t == "th":
            a, b = ("t", "t")
        elif t == "z":
            a, b = ("s", "s")
        elif t == "n" and nxt is not None and nxt.text in ("c", "g", "qu", "gu", "k") and not (nxt.text == "c" and front(nxt2)):
            a, b = ("ŋ", "ng")
        else:
            a, b = (t, t)
        ipa[n] += a; sp[n] += b
    return list(zip(ipa, sp))


def danish(word: str, quantities: dict[str, str] | None = None) -> dict:
    w = "".join(ch for ch in word if ch not in PUNCT)
    known = False
    if quantities is not None:
        w, known = apply_quantity(w, quantities)
        if not known:
            alt = _dk_consonantal(w).replace("j", "i")
            if alt != w:
                found, known = apply_quantity(alt, quantities)
                if known:
                    w = found
    w = _dk_consonantal(w)
    plain = "".join(ch for ch in ud.normalize("NFD", w.lower()) if ch.isalpha() and not ud.combining(ch))
    host_len = None
    if "+" in w:
        host, enc = w.split("+", 1)
        host_len = len(syllabify(host))
        w = host + enc
    syls = syllabify(w)
    if not syls:
        return {"ipa": w, "respell": w, "syllables": 0, "known": known}
    stress = stress_index(syls, host_len)
    parts = _danish(syls, plain)
    one = len(syls) == 1
    ipa = ".".join(("ˈ" if j == stress and not one else "") + p[0] for j, p in enumerate(parts))
    resp = "-".join(p[1].upper() if j == stress and not one else p[1] for j, p in enumerate(parts))
    return {"ipa": ipa, "respell": resp, "syllables": len(syls), "known": known}


_phonemize_v04 = phonemize


def phonemize(word: str, scheme: str, quantities: dict[str, str] | None = None, dialect: str | None = None, **kw) -> dict:  # noqa: F811
    """Adds the Danish reading of about 1200; every other scheme goes through unchanged."""
    if scheme == "danish-medieval" or (scheme == "as-first-read" and dialect == "danish"):
        return danish(word, _printed_key(word, quantities))
    return _phonemize_v04(word, scheme, quantities, dialect=dialect, **kw)


KEY["danish-medieval"] = [
    ("", "Latin as a Danish cleric most likely read it around 1200, when Saxo wrote. Reconstructed from the French and German schooling of Danish clergy, Old Danish forms of church names (Sidsel from Cecilia, Mikkel from Michael), Old Danish sound history, and the medieval spellings of the text itself; no description of the period survives. Approximate."),
    ("a e ee o oo", "plain vowels; long and short no longer differ in sound, only in where the stress falls"),
    ("e", "ae and oe are both e; Holder's text writes celum for caelum and pena for poena"),
    ("ee", "y is read as i; Holder's text writes Syuardus beside Siuardus"),
    ("s", "c before e, i and y, as in sit: Danish Sidsel from Cecilia; also ti before a vowel, which Holder's text writes ci (gracia = GRA-see-a). The least certain point: ts, as in French of the time, is also possible"),
    ("g", "g is always hard, as in get, even before e and i"),
    ("y", "j and consonantal i, as in yes: cuius = KOO-yoos"),
    ("v", "consonantal u and the letter w, as in English v: uirtus = VEER-toos, Waldemarus. w is also possible"),
    ("kv", "qu"),
    ("h", "h is sounded, except in michi (mihi), where Holder's spelling shows k"),
    ("t", "th, in Latin words and in Norse names (Thora): Danish was turning þ into t around this time"),
    ("s (between vowels)", "s stays s; Danish had no z"),
    ("CAPS", "stressed syllable, by the classical penultimate rule; Saxo and Anders Sunesen wrote quantitative verse"),
]
SCHEME_LABELS["danish-medieval"] = "As first read: Latin in Denmark around 1200 (approximate)"


# ---------------------------------------------------------------- vowel length from Lewis and Short (pin 21)
def lexicon_long_positions(form: str, lemma: str) -> set[int] | None:
    """Positions (in the form's bare letters, j as i, v as u) of the vowels its lemma's Lewis and Short headword
    marks long, carried onto the form where the letters line up (the stem); None without the headword list or a
    marked headword. Endings are not given: a dictionary headword shows the stem, not the inflection."""
    from difflib import SequenceMatcher
    from . import lexica
    marks = lexica.ls_long_marks()
    if not marks or not lemma:
        return None
    head = marks.get(lexica.bare_lat(re.sub(r"\d+$", "", lemma)))
    if not head:
        return None
    fb, hb = lexica.bare_lat(form), head.lower()
    raw = re.sub(r"[^a-z]", "", "".join(c for c in ud.normalize("NFD", form.lower().replace("æ", "ae").replace("œ", "oe")) if not ud.combining(c)))
    # the headword's last syllable is its own ending (aedēs, the nominative): its marks carry over only to
    # the headword itself, never to another form (aede, aedem are short)
    vow = [k for k, c in enumerate(hb) if c in "aeiouy"]
    last = vow[-1] if vow else len(hb)
    while last > 0 and hb[last - 1] in "aeiouy":
        last -= 1
    stem_end = len(hb) if fb == hb else last
    out = set()
    for blk in SequenceMatcher(None, hb, fb, autojunk=False).get_matching_blocks():
        if blk.size < 3:                 # a short chance match (nec against nē) carries nothing
            continue
        for i in range(blk.size):
            j = blk.b + i
            if blk.a + i < stem_end and head[blk.a + i].isupper() and raw[j:j + 1] not in ("v", "j"):   # never a consonantal v or j
                out.add(j)
    return out


# ---------------------------------------------------------------- hexameter scanner
# Scans one Latin dactylic hexameter from its printed words and returns the Weft meter string
# ("—◡◡|——|...|—×"), in the shape of weft.greek.scan_hexameter, whose search over the 32 schemes of
# feet it shares (greek.hexameter_fits). Each syllable gets the weights it can bear and a cost for each.
#
# Where a vowel's length comes from, in order: a diphthong (ae, au, oe; eu only in the words the module
# lists); the work's quantity table, whose unmarked vowels are short; the long vowels of the lemma's Lewis
# and Short headword, carried onto the stem; rules for endings, read from the token's morphology where the
# treebank or the overlay gives it (ablative -ā, dative and ablative plural -īs, the thematic vowel of the
# first, second and fourth conjugations, perfect -ēre, genitive plural -ārum and -ōrum); a vowel before
# another vowel in the same word is short. A vowel that none of these settles is open: either length, at
# a small cost when long, and the template decides.
#
# Line rules: a final vowel, diphthong or vowel + m is elided before a word that begins with a vowel or
# h (prodelision before est and es, whose e is lost instead); hiatus is allowed at a cost. Two consonants
# make position across word boundaries (x and z count as two, h as none, qu and gu before a vowel as
# one); a stop or f followed by l or r inside a word may make position or not, and does not after a final
# short vowel; i between vowels (cuius, maior)
# is a consonant written once and sounded twice. The fifth foot is a dactyl unless the line cannot be one
# otherwise (a small cost on the spondee). Each costed choice the winner used beyond the small ones is
# reported as a failure class, so a reviewer sees where the scan leaned on a rule.
# Not modeled: synizesis outside the short list below, iambic shortening, lengthening in arsis as a
# license of its own (it is the costed "lengthening" choices), and vowel lengths in Greek names that the
# table and Lewis and Short do not give.

SCANNER_VERSION = "0.1"
SCAN_COST = {
    "assumed-long": 0.3,             # a vowel no source settles, scanned long
    "mcl-long": 0.3,                 # stop + liquid inside a word making position
    "assumed-long-final": 0.4,       # the same for a final syllable
    "spondaic-fifth": 1.0,           # a spondee in the fifth foot
    "final-o-short": 1.0,            # a final -ō scanned short (Ovid's nescio, puto)
    "ending-short": 1.5,             # an ending the rules read long (-ēs, -ī, -ā ablative), scanned short
    "ending-long": 1.5,              # an ending the rules read short (-us, -is, -e, -a), scanned long
    "mcl-long-across": 1.5,          # a final short vowel lengthened by stop + liquid opening the next word
    "synizesis": 2.0,                # two vowels of a word read as one syllable (alveō)
    "i-vocalic": 1.5,                # i between vowels read as a vowel (Greek names: Naias, Peneia)
    "long-before-vowel": 2.0,        # a vowel before a vowel in the same word, scanned long
    "lexicon-long-short": 2.0,       # a Lewis and Short long vowel scanned short
    "lengthening-final-consonant": 2.0,   # a short syllable closed by a final consonant, before a vowel, scanned long
    "lengthening": 3.0,              # a vowel the table gives short, scanned long
    "shortening": 3.0,               # a diphthong or a vowel the table gives long, scanned short
    "hiatus": 3.0,                   # no elision where the next word begins with a vowel
    "position-ignored": 4.0,         # two consonants not making position
}
SCAN_QUIET = {None, "assumed-long", "assumed-long-final", "mcl-long", "spondaic-fifth"}
# genitives in -ius whose i Latin poets scan either way (illīus, illius)
_IUS_LEMMAS = {"ille", "ipse", "iste", "unus", "nullus", "solus", "totus", "alius", "alter", "uter", "neuter",
               "ullus", "uterque"}
_AMBI_I = {"mihi", "tibi", "sibi", "ibi", "ubi", "nisi", "quasi", "uti", "alicubi"}
_SHORT_O = {"ego", "modo", "duo", "cito", "quomodo", "dummodo", "postmodo", "tantummodo", "nescio", "immo"}
_HOC = {"hoc", "hic", "hac", "huc", "sic", "non", "illic", "istic", "illuc", "istuc", "adhuc"}   # long, or hocc
# words read with synizesis as a matter of course: de-in-de is two syllables, de-est one
_SYNIZESIS = {"ei", "hei", "deinde", "dein", "proinde", "deinceps", "dehinc", "deest", "deerat", "deerit", "deesse", "deero",
              "deerant", "deesset", "cui", "huic"}
# words in -que that are not a host plus the enclitic
_QUE_WORDS = {"atque", "neque", "quoque", "usque", "undique", "denique", "itaque", "utique", "ubique", "absque",
              "plerumque", "quandoque", "uterque", "utraque", "utrumque", "utrique", "quisque", "quaeque",
              "quodque", "quidque", "quemque", "quamque", "cuique", "quique", "quoque", "quaque", "quosque",
              "quasque", "quibusque", "quorumque", "quarumque", "cuiusque", "unusquisque", "quicumque",
              "quaecumque", "quodcumque", "quocumque", "quacumque", "quamque", "uterque", "utercumque", "namque"}
# third-conjugation verbs in -io (capiō, capere), told from the fourth (audiō, audīre) by their stems
_IO3 = re.compile(r"((fac|fic|iac|iic|ic|cap|cip|cup|rap|rip|sap|sip|par|quat|cut|spic|lic|fug|mor|pat|pet|grad|gred)i(o|or)|orior)$")


def _lexicon_form(key: str, lemma: str | None) -> str:
    """The form with the long vowels of its lemma's Lewis and Short headword marked."""
    if not lemma:
        return key
    pos = lexicon_long_positions(key, lemma)
    if not pos:
        return key
    # Lewis and Short marks a vowel before a stop and l or r as common (lā̆crima); the mark carries
    # over as long, so it is dropped and the verse decides
    pos = {p for p in pos if not (key[p + 1:p + 2] in "pbtdcgkf" and key[p + 1:p + 2] and key[p + 2:p + 3] in ("l", "r")
                                  and key[p + 2:p + 3])}
    if not pos:
        return key
    from . import lexica
    if lexica.bare_lat(re.sub(r"\d+$", "", lemma)) in _LS_NOT_HIATUS:
        pos = {p for p in pos if key[p - 1:p + 1] not in ("ae", "oe")}
    from .quantities import macronize
    return macronize(key, pos)


# Lewis and Short marks the e of Phoebē's oe, which is a diphthong all the same
_LS_NOT_HIATUS = {"phoebe"}


def _lexicon_hiatus(key: str, lemma: str | None) -> list[int]:
    """(offset, first vowel long) for each ae or oe pair in the form that the lemma's Lewis and Short
    headword marks as two vowels."""
    from . import lexica
    marks = lexica.ls_long_marks() if lemma else None
    if not marks:
        return []
    lb = lexica.bare_lat(re.sub(r"\d+$", "", lemma))
    head = marks.get(lb)
    if not head or lb in _LS_NOT_HIATUS:
        return []
    fb = lexica.bare_lat(key)
    out = []
    for i in range(len(head) - 1):
        pair = head[i:i + 2]
        if pair.lower() in ("ae", "oe") and pair != pair.lower() and fb[:i + 2] == head[:i + 2].lower():
            out.append((i, pair[0].isupper()))
    return out


def _morph(m: str | None) -> dict:
    m = "" if (m or "")[:1].isupper() else m          # a Universal Dependencies tag (NOUN|...), not a 9-character one
    m = (m or "").ljust(9, "-")
    return {"pos": m[0], "person": m[1], "number": m[2], "tense": m[3], "mood": m[4], "voice": m[5],
            "gender": m[6], "case": m[7], "degree": m[8], "known": m[0] not in "-"}


def _x_offsets(form: str, segs: list[Seg]) -> list[int]:
    bare = "".join(c for c in ud.normalize("NFD", form.lower()) if not ud.combining(c))
    out, p, k = [], 0, 0
    while k < len(segs):
        s = segs[k]
        if s.text == "k" and bare[p:p + 1] == "x":
            out += [p, p]; p += 1; k += 2
            continue
        out.append(p)
        p += len(s.text)
        k += 1
    return out


def _final_options(v: Seg, tail: str, host: str, nvow: int, lemma: str, mo: dict, greek: bool = False) -> dict:
    """Options for the last vowel of a word (or of the host before -que), from the ending's letters and
    the token's morphology. ``tail`` is the consonants after the vowel."""
    C = SCAN_COST
    long_ = lambda why="ending-short", c=None: {"L": (0, None), "S": (C[why] if c is None else c, why)}
    short = lambda why="ending-long", c=None: {"S": (0, None), "L": (C[why] if c is None else c, why)}
    open_ = {"S": (0, None), "L": (C["assumed-long-final"], "assumed-long-final")}
    x, pos, case, num = v.text, mo["pos"], mo["case"], mo["number"]
    declinable = pos in "napmv" and case != "-"
    if not tail:
        if host in ("que", "ve"):
            return short("lengthening")                          # an enclitic printed apart (“quid” que)
        if nvow == 1:
            return long_()                                       # mē, dē, quī, sī, nē
        if x == "a":
            if declinable and case == "b" or (pos == "v" and mo["mood"] == "m"):
                return long_()                                   # ablative -ā, imperative amā
            return short() if declinable else open_              # nominative and neuter plural -a; adverbs vary
        if x == "e":
            if pos == "v" and mo["mood"] == "m" and lemma.endswith(("eo", "eor")):
                return long_()                                   # monē
            if case == "b" and (lemma.endswith("ies") or lemma in ("res", "spes", "fides")):
                return long_()                                   # fifth declension diē, rē
            return open_ if pos in "d-" or greek else short()   # Greek -ē (Daphnē)
        if x == "i":
            return {"S": (0, None), "L": (0.2, None)} if host in _AMBI_I else long_()
        if x == "o":
            # the dative and ablative -ō never shortens; a verb's -ō now and then does in Ovid (nescio)
            return long_("ending-short", 2.5) if declinable else long_("final-o-short")
        if x == "u":
            return long_()
        return open_
    if tail == "s":
        if x == "a" and host.endswith(("idas", "adas")) and declinable and num == "p":
            return short()                                       # Greek accusative plural -ăs (Naiadas)
        if x == "a":
            return long_()
        if x == "e" and host.endswith(("ides", "ades")) and declinable and num == "p" and case in "nv":
            return short()                                       # Greek nominative plural -ĕs (Naiades)
        if x == "e":
            if host == "es" or (pos == "v" and lemma.endswith("sum")):
                return short()                                   # es, potes, ades
            if pos == "n" and num == "s" and case in "nv":
                return open_                                     # mīles, quiēs
            return long_()
        if x == "o":
            if greek or (case in "nv" and num == "s" and pos == "n"):
                return short() if greek else open_               # Greek -ŏs (Claros, Phorōnidos); Latin -ōs or -ŏs
            return long_()
        if x == "i":
            if declinable and num == "p" and case in "db":
                return long_()                                   # dative and ablative plural -īs
            if nvow == 1 or not declinable or (num == "p" and case == "a"):
                return open_                                     # verbs (audīs, capis), accusative -īs or -ēs
            return short()                                       # genitive and nominative -is
        if x == "u":
            if declinable and ((num == "s" and case == "g") or (num == "p" and case in "nav")):
                return long_()                                   # fourth declension -ūs
            return open_ if nvow == 1 or not declinable else short()
        return open_
    if len(tail) == 1 or tail in ("qu", "ch", "ph", "th"):
        if host in _HOC:
            return {"L": (0, None), "S": (0.5, None)}
        if greek and x == "o" and tail == "n":
            return open_                                         # Greek -ōn (Phaethōn), -on (Ilion)
        if nvow == 1:
            return open_
        return short("lengthening-final-consonant")             # -at, -it, -or, -er before a vowel
    return {"L": (0, None), "S": (0, None)}                      # closed by two consonants: position decides


def _medial_rule(k: int, segs: list[Seg], offs: list[int], host: str, lemma: str, mo: dict) -> str | None:
    """'long' or 'short' for a medial vowel the rules settle, else None."""
    v, off = segs[k], offs[k]
    rest = host[off + len(v.text):]
    nxt = segs[k + 1] if k + 1 < len(segs) else None
    nxt2 = segs[k + 2] if k + 2 < len(segs) else None
    pos = mo["pos"]
    lem = re.sub(r"\d+$", "", lemma or "").lower().replace("j", "i")
    if pos == "v" and lem:
        # thematic vowel: amā-re, monē-bat, audī-tus; not before a final t, nt, m, r or l
        th = stem = None
        if lem.endswith(("eo", "eor")):
            th, stem = "e", lem[: -2 if lem.endswith("eo") else -3]
        elif lem.endswith(("io", "ior")):
            if not _IO3.search(lem):
                th, stem = "i", lem[: -2 if lem.endswith("io") else -3]
        elif lem.endswith(("o", "or")) and lem not in ("do", "circumdo", "sum", "possum", "eo", "fero", "volo", "nolo", "malo"):
            th, stem = "a", lem[: -1 if lem.endswith("o") else -2]
        if th and stem and len(stem) >= 2 and off == len(stem) and v.text == th and host.startswith(stem) \
                and (th == "a" or mo["tense"] not in "rlt") \
                and rest not in ("t", "nt", "m", "r", "l", "") and not (nxt and nxt.vowel):
            return "long"
        if mo["tense"] == "r" and mo["number"] == "p" and mo["person"] == "3" and v.text == "e" \
                and (rest in ("re", "runt")) and off == len(host) - 1 - len(rest):
            return "long"                                        # perfect -ēre, -ērunt
        if mo["tense"] in "if" and nxt and nxt.text == "b" and nxt2 and nxt2.vowel and v.text in "ae" \
                and lem not in ("do", "circumdo") \
                and rest[1:2] in ("a", "o", "i", "u"):
            return "long"                                        # imperfect and future -ābat, -ēbō
    if pos in "napmv" and mo["case"] == "g" and mo["number"] == "p" and rest in ("rum",) and v.text in "ao" \
            and not (pos == "n" and mo["gender"] == "n" and lem.endswith("us")):
        return "long"                                            # -ārum, -ōrum; not nemorum, temporum
    if host.endswith(("ibus", "ubus")) and off == len(host) - 4 and lem not in ("res", "dies"):
        return "short"
    if mo["degree"] == "c" and v.text == "o" and host[off - 2:off] == "ri" and rest[:1] == "r" and rest[1:2] in tuple("aeiou"):
        return "long"                                            # comparative -iōris
    if pos == "n" and lem:
        if lem.endswith("or") and mo["gender"] == "m" and off == len(lem) - 2 and host.startswith(lem) and len(host) > len(lem):
            return "long"                                        # terror, terrōris
        if lem.endswith("o") and off == len(lem) - 1 and host.startswith(lem + "n"):
            return "long"                                        # leō, leōnis
        if lem.endswith(("as", "us")) and off == len(lem) - 2 and host.startswith(lem[:-1] + "t"):
            return "long"                                        # aetās, aetātis; virtūs, virtūtis
    return None


def _scan_word(raw: str, quantities: dict | None, lemma: str | None, morph: str | None, enclitic,
               i_vocalic: bool = False, merges: frozenset = frozenset()) -> dict:
    """One word's segments (h removed, i between vowels doubled) and, for each vowel, its options in
    an open syllable: {"L": (cost, reason), "S": (cost, reason)}. ``merges`` names vowel pairs (by the
    first one's segment index) to read as one syllable; the pairs that may be are returned as
    ``merge_sites``, with their cost and reason."""
    C = SCAN_COST
    w = "".join(c for c in raw if c not in PUNCT)
    key = ud.normalize("NFC", w.lower())
    lem = re.sub(r"\d+$", "", lemma or "").lower()
    mo = _morph(morph)
    # ne printed as a word is the conjunction nē; the table's ne is the enclitic
    in_table = bool(quantities) and key in quantities and key != "ne"
    if in_table:
        form = ud.normalize("NFC", quantities[key]).replace("+", "")
    else:
        form = _lexicon_form(key, lemma)
    segs = _segments(form)
    offs = _x_offsets(form, segs)
    if not in_table:
        # a pair Lewis and Short marks as two vowels (āēr, poēta, Danaē) stays two in every form of the
        # lemma, though the marks themselves carry only onto the stem
        hiatus = _lexicon_hiatus(key, lemma)
        two = re.match(r"(c)oer|(c)oem|(ph)aeth", key)               # co-erceō, Pha-ethōn
        if two and not hiatus:
            hiatus = [(len(next(g for g in two.groups() if g)), False)]
        for p, first_long in hiatus:
            for k, s in enumerate(segs):
                if offs[k] == p and s.vowel and len(s.text) == 2:
                    segs[k:k + 1] = [Seg(s.text[0], True, first_long), Seg(s.text[1], True)]
                    offs[k:k + 1] = [p, p + 1]
                    break
    bare = "".join(c for c in ud.normalize("NFD", form.lower()) if not ud.combining(c))
    plain = bare
    if plain in _SYNIZESIS and "\u0308" not in ud.normalize("NFD", form):     # dehïnc: the table keeps the two apart
        for k in range(len(segs) - 1):
            a, b = segs[k], segs[k + 1]
            if a.vowel and (b.vowel or (b.text == "h" and k + 2 < len(segs) and segs[k + 2].vowel)):
                j = k + 1 if b.vowel else k + 2
                segs[k] = Seg(a.text + segs[j].text, True, True)
                del segs[k + 1:j + 1], offs[k + 1:j + 1]
                break
    if re.search(r"suad|suav|suesc|suet|^suas(i|er)", plain):        # not suas, "his own"
        for k in range(1, len(segs) - 1):
            if segs[k].text == "u" and segs[k - 1].text == "s" and segs[k + 1].vowel:
                segs[k - 1:k + 1] = [Seg("sv", False)]           # suādeō: sw, one consonant
                offs[k:k + 1] = []
                break
    initial_h = bool(segs) and segs[0].text == "h"
    keep = [k for k, s in enumerate(segs) if s.text != "h"]
    segs, offs = [segs[k] for k in keep], [offs[k] for k in keep]
    has_iv = False
    for k in range(1, len(segs) - 1):
        s = segs[k]
        if s.text == "j" and segs[k - 1].vowel and segs[k + 1].vowel:
            segs[k] = Seg("jj", False)                           # a table's cujus, as cuius
        if s.vowel and s.text == "i" and not s.long and not s.apart and segs[k - 1].vowel and segs[k + 1].vowel:
            has_iv = True
            if not i_vocalic:
                segs[k] = Seg("jj", False)                       # cuius, maior: i sounded twice
    # i after a prefix, before u or a or the e of iacio, is a consonant: con-iugis, ad-iuvo, ob-iectus
    pre = re.match(r"(con|ad|in|ob|sub|ab|dis|per|trans|circum)i(u|a|ec)", plain)
    if pre:
        for k, s in enumerate(segs):
            if offs[k] == len(pre.group(1)) and s.vowel and s.text == "i" and not s.long:
                segs[k] = Seg("j", False)
                break
    vi = [k for k, s in enumerate(segs) if s.vowel]
    # the host before an enclitic -que (-ne, -ve when the token says so)
    enc = (enclitic or {}).get("form", "") if isinstance(enclitic, dict) else ("-que" if enclitic else "")
    if not enc and key.endswith("que") and key not in _QUE_WORDS and not lem.endswith("que") and len(vi) >= 2:
        enc = "-que"
    enc_k = vi[-1] if enc and len(vi) >= 2 and bare.endswith(enc.lstrip("-")) else None
    host_vi = vi[:-1] if enc_k is not None else vi
    host_end = offs[enc_k - 1] if enc_k is not None else len(bare)
    host = bare[:host_end] if enc_k is not None else bare
    # a name (its lemma capitalized) is mostly Greek here: long vowels before vowels (Lȳcāōn), -ŏs, -ē
    name = bool(lemma) and lemma[:1].isupper()
    opts = {}
    for n, k in enumerate(vi):
        v = segs[k]
        nxt = segs[k + 1] if k + 1 < len(segs) else None
        if k == host_vi[-1] and host in _AMBI_I:
            opts[k] = {"S": (0, None), "L": (0.2, None)}         # mihi, tibi, ubi: either
            continue
        if k == host_vi[-1] and host in _SHORT_O:
            opts[k] = {"S": (0, None), "L": (1.0, "ending-long")}   # modo, ego
            continue
        if k == enc_k:
            opts[k] = {"S": (0, None), "L": (C["lengthening"], "lengthening")}
            continue
        if v.long and len(v.text) == 2 and v.text != "ui":
            # a diphthong; prae before a vowel (praeeunt) shortens more readily
            opts[k] = {"L": (0, None), "S": (1.5 if nxt and nxt.vowel else C["shortening"], "shortening")}
            continue
        if v.long:
            final = k == host_vi[-1]
            if final and v.text == "o" and not (nxt and nxt.vowel) and len(host_vi) > 1:
                opts[k] = _final_options(v, "", host, len(host_vi), lem, mo, name)
            elif in_table or len(v.text) == 2:
                opts[k] = {"L": (0, None), "S": (C["shortening"], "shortening")}
            else:
                opts[k] = {"L": (0, None), "S": (C["lexicon-long-short"], "lexicon-long-short")}
            continue
        if in_table:
            # the table is keyed by form, not by case: nova is short as a neuter plural, long as an ablative
            ruled = _final_options(v, "".join(s.text for s in segs[k + 1:(enc_k - 1 if enc_k is not None else len(segs))]),
                                   host, len(host_vi), lem, mo, name) if k == host_vi[-1] and mo["known"] else {}
            lc = 1.0 if ruled.get("L", (1,))[0] == 0 else C["lengthening"]
            if k != host_vi[-1]:
                lc += 0.5                  # poets lengthen a short ending, hardly ever a vowel inside the word
            opts[k] = {"S": (0, None), "L": (lc, "lengthening")}
            continue
        if nxt and nxt.vowel:
            if v.text == "i" and host.endswith("ius") and offs[k] == len(host) - 3 and lem in _IUS_LEMMAS:
                opts[k] = {"S": (0, None), "L": (0.2, None)}
            elif lem == "fio" and v.text == "i" and not bare[offs[k] + 1:].startswith("er"):
                opts[k] = {"L": (0, None), "S": (C["ending-short"], "ending-short")}
            else:
                opts[k] = {"S": (0, None), "L": (1.0 if name else C["long-before-vowel"], "long-before-vowel")}
            continue
        if k == host_vi[-1]:
            tail = "".join(s.text for s in segs[k + 1:(enc_k - 1 if enc_k is not None else len(segs))])
            opts[k] = _final_options(v, tail, host, len(host_vi), lem, mo, name)
            continue
        r = _medial_rule(k, segs, offs, host, lem, mo)
        if r == "long":
            opts[k] = {"L": (0, None), "S": (C["ending-short"], "ending-short")}
        elif r == "short":
            opts[k] = {"S": (0, None), "L": (C["ending-long"], "ending-long")}
        else:
            opts[k] = {"S": (0, None), "L": (C["assumed-long"], "assumed-long")}
    # vowel pairs that may be read as one syllable: eu in Greek names (Deucalion, Enipeus) and, at a
    # higher cost, in Latin words; e before a final vowel (alveō, synizesis)
    sites = []
    for n in range(len(vi) - 1):
        k = vi[n]
        if vi[n + 1] != k + 1 or k == enc_k or vi[n + 1] == enc_k or segs[k].text != "e" or segs[k].long:
            continue
        if segs[k + 1].text == "u":
            sites.append((k, 0.5 if name else C["synizesis"], "eu-diphthong"))
        elif vi[n + 1] == vi[-1] and segs[k + 1].text in "aoi":
            sites.append((k, C["synizesis"], "synizesis"))
    for k in sorted(merges, reverse=True):
        a, b = segs[k], segs[k + 1]
        segs[k:k + 2] = [Seg(a.text + b.text, True, True)]
        o = {"L": (0, None), "S": (C["shortening"], "shortening")} if b.text == "u" else opts.get(k + 1)
        opts = {(j if j < k else j - 1): v for j, v in opts.items() if j not in (k, k + 1)}
        opts[k] = o
    first = segs[0] if segs else None
    last = segs[-1] if segs else None
    elide = 0
    if last and last.vowel:
        elide = 1
    elif last and last.text == "m" and len(segs) > 1 and segs[-2].vowel:
        elide = 2
    return {"segs": segs, "opts": opts, "vowel_initial": bool(first and first.vowel), "initial_h": initial_h,
            "elide": elide, "est": key in ("est", "es"), "has_iv": has_iv, "key": key, "merge_sites": sites,
            "name": name}


def scan_hexameter(words: list[str], quantities: dict | None = None, lemmas: list | None = None,
                   morphs: list | None = None, enclitics: list | None = None, detail: bool = False, fits=None):
    """Scan one Latin dactylic hexameter. ``words`` are the line's surfaces as printed (punctuation
    tolerated); ``quantities`` is the work's merged quantity table; ``lemmas``, ``morphs`` and ``enclitics``,
    when given, are the tokens' lemma, 9-character morphology tag and enclitic record, one per word. Returns
    (metre string or None, [(failure class, sample)]); with ``detail``, a third item: the indices of the
    words whose final syllable the winning scan elides. ``fits`` puts another measure's templates in place
    of the hexameter's (scan_line)."""
    from .greek import hexameter_fits
    C = SCAN_COST
    n = len(words)
    pick = lambda xs, i: xs[i] if xs and i < len(xs) else None
    cache = {}

    def word(i, ivoc, merges=frozenset()):
        if (i, ivoc, merges) not in cache:
            cache[(i, ivoc, merges)] = _scan_word(words[i], quantities, pick(lemmas, i), pick(morphs, i),
                                                  pick(enclitics, i), ivoc, merges)
        return cache[(i, ivoc, merges)]

    base = [word(i, False) for i in range(n)]
    sites = [("join", i) for i in range(n - 1) if base[i]["elide"] and base[i + 1]["vowel_initial"]]
    sites += [("ivoc", i) for i in range(n) if base[i]["has_iv"]]
    sites += [("merge", i, k, c, why) for i in range(n) for k, c, why in base[i]["merge_sites"]]
    best = []
    for mask in range(1 << len(sites)):
        on = {sites[k] for k in range(len(sites)) if mask >> k & 1}     # hiatus at a join; i read as a vowel
        ws = [word(i, ("ivoc", i) in on, frozenset(st[2] for st in on if st[0] == "merge" and st[1] == i))
              for i in range(n)]
        cost0, flags0, elided = 0.0, [], []
        trim = [[0, len(w["segs"])] for w in ws]
        for st in sites:
            kind, i = st[0], st[1]
            if kind == "merge":
                if st in on:
                    cost0 += st[3]
                    flags0.append((f"metre-{st[4]}", words[i]))
                continue
            if kind != "join":
                if (kind, i) in on:
                    # names (Naias, Pēnēia) are mostly Greek, where the i is a vowel
                    cost0 += C["i-vocalic"] / 2 if base[i]["name"] else C["i-vocalic"]
                    flags0.append(("metre-i-vocalic", words[i]))
                continue
            if (kind, i) in on:
                cost0 += C["hiatus"]
                flags0.append(("metre-hiatus", f"{words[i]} {words[i + 1]}"))
            elif ws[i + 1]["est"]:
                trim[i + 1][0] = 1                               # prodelision: mare est -> marest
            else:
                trim[i][1] -= ws[i]["elide"]
                elided.append(i)
        units = []
        for i, w in enumerate(ws):
            for k in range(trim[i][0], trim[i][1]):
                s = w["segs"][k]
                units.append(("V", i, s, w["opts"].get(k)) if s.vowel else ("C", i, s, None))
        nuclei = []
        for k, u in enumerate(units):
            if u[0] != "V":
                continue
            cons, j = [], k + 1
            while j < len(units) and units[j][0] == "C":
                cons.append((units[j][1], units[j][2].text))
                j += 1
            nuclei.append((u, cons))
        opts = []
        for k, ((_, wi, seg, o), cons) in enumerate(nuclei):
            if k == len(nuclei) - 1:
                opts.append({"L": (0, None), "S": (0, None)})
                continue
            nunits = sum(2 if c in ("z", "jj") else 1 for _, c in cons)
            if nunits >= 2:
                # tl and dl do not begin a Latin syllable, but do in Greek names (Atlantiades)
                mcl = len(cons) == 2 and cons[0][1] in STOPS | {"f"} and cons[1][1] in LIQUIDS and cons[0][0] == cons[1][0] \
                    and (cons[0][1] + cons[1][1] not in ("tl", "dl") or base[wi]["name"])
                if mcl and "S" in o:
                    across = cons[0][0] != wi
                    why = "mcl-long-across" if across else "mcl-long"
                    lc = o["S"][0] + C[why]
                    L = o["L"] if "L" in o and o["L"][0] <= lc else (lc, why)
                    opts.append({"S": o["S"], "L": L})
                else:
                    opts.append({"L": (0, None), "S": (C["position-ignored"], "position-ignored")})
                continue
            opts.append(o)
        if fits:
            starts = [k == 0 or nuclei[k][0][1] != nuclei[k - 1][0][1] for k in range(len(nuclei))]
            found = fits(opts, cost0, [{"first_in_word": x} for x in starts])
        else:
            found = hexameter_fits(opts, cost0, lambda f: C["spondaic-fifth"] if f[4] == "S" else 0)
        for cost, metre, used in found:
            flags = list(flags0)
            for k, why in used:
                if why not in SCAN_QUIET:
                    flags.append((f"metre-{why}", f"{words[nuclei[k][0][1]]} (syllable {k + 1})"))
            if not fits and metre.split("|")[4] == "——":
                flags.append(("metre-spondaic-fifth", " ".join(words)))
            best.append((round(cost, 3), metre, flags, elided))
    if not best:
        return (None, [("metre-no-fit", " ".join(words))]) + (([],) if detail else ())
    best.sort(key=lambda b: b[0])
    cost, metre, flags, elided = best[0]
    ties = [b for b in best[1:] if b[0] == cost and b[1] != metre]
    if ties:
        flags = flags + [("metre-ambiguous", f"{metre} or {ties[0][1]}")]
    return (metre, flags, elided) if detail else (metre, flags)


# Catullus' other measures, each as the weights of its lines (L long, S short, X either). The foot that opens a
# hendecasyllable is free, but never two shorts; the limping iambic (choliambic) is an iambic trimeter whose
# last foot drags, long for short, and its first and fifth places are free. Resolution (two shorts for a long)
# is not modeled in either: no line of the poems built so far needs it.
_HENDECASYLLABLE, _CHOLIAMBIC = ("LL", "LS", "SL"), ("LL", "LS", "SL", "SS")
_MEASURES = {"hexameter", "pentameter", "sapphic", "adonic", "hendecasyllabic", "choliambic"}


def measure_templates(name: str):
    """The templates of a declared measure other than the hexameter, or None. The pentameter and the lines of
    the Sapphic stanza are the Greek scanner's (greek.metre_templates), with its `sapphic+2` and `adonic-2`
    for a word that runs over the verse end. `sapphic~` is a Sapphic line whose last vowel is elided before
    the first word of the next line (omnium / ilia): it has a twelfth syllable, which the row leaves out;
    `hexameter~` is a hexameter that runs on in the same way (locorumque / erramus). `hexameter-part` is a
    half-line, the opening of a hexameter the poet left unfinished: any run of its syllables from the first,
    the last of them free. The row shows only the feet that are there."""
    from .greek import _feet_patterns, metre_templates
    sign = {"L": "—", "S": "◡", "X": "×", "|": "|"}
    show = lambda t: "".join(sign[c] for c in t)
    weights = lambda t: [c for c in t if c != "|"]
    if name == "hendecasyllabic":
        return [(weights(b + "LSSLSLSLX"), show(b + "LSSLSLSLX")) for b in _HENDECASYLLABLE]
    if name == "choliambic":
        return [(weights(t), show(t)) for a, b in _CHOLIAMBIC for t in (f"{a}LSL|{b}LSL|SLLX",)]
    if name in ("hexameter~", "hexameter-part"):
        lines = ["|".join("LSS" if f == "D" else "LL" for f in feet) + "|LX" for feet in _feet_patterns()]
        if name == "hexameter~":
            return [(weights(t) + ["X"], show(t)) for t in lines]
        # a lone long that ends the piece is written as the free syllable, whatever foot it opens
        cut = {t[:k] + "X" for t in lines for k in range(1, len(t) - 1) if t[k] != "|"}
        return [(weights(t), show(t)) for t in sorted(cut)]
    if name.endswith("~"):
        return [(t + ["X"], shown) for t, shown in metre_templates(name[:-1]) or []] or None
    return metre_templates(name)


def scan_line(words: list[str], name: str, quantities: dict | None = None, lemmas: list | None = None,
              morphs: list | None = None, enclitics: list | None = None, detail: bool = False):
    """Scan one Latin line in a declared measure: hexameter, pentameter, hendecasyllabic, choliambic, or a line
    of the Sapphic stanza (sapphic, adonic). All but the hexameter take the hexameter scanner's syllable weights
    and costs against the measure's templates (measure_templates). Returns what scan_hexameter returns; any
    other measure is metre-unknown."""
    from .greek import _template_fits
    base = re.split(r"[-+~]", name)[0]
    templates = measure_templates(name) if base in _MEASURES and name != "hexameter" else None
    if templates is None and name != "hexameter":
        return (None, [("metre-unknown", name)]) + (([],) if detail else ())
    if name.endswith("~") and words and not re.search(r"[aeiouy]m?$", words[-1].strip(PUNCT).lower()):
        return (None, [("metre-no-fit", " ".join(words))]) + (([],) if detail else ())     # nothing to elide
    fits = _template_fits(templates) if templates else None
    return scan_hexameter(words, quantities, lemmas, morphs, enclitics, detail, fits)
