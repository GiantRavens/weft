"""Spanish sound layer (weft.spanish): Castilian of about 1492, modern Castilian, the River Plate about
1918 and Granada about 1931.

Scope. Columbus's letter (1493) uses c1492 and modern. Horacio Quiroga's La tortuga gigante (1918) uses
rioplata-1918 and modern; poems of Federico García Lorca printed in 1931 use granada-1931 and modern. The
last section of this docstring is about those two schemes. What follows here is about Columbus's letter announcing the first voyage, in the
Spanish text printed at Barcelona in 1493. The printed spelling is kept in the edition (u for v,
fallé, nonbre, the Catalan-influenced spellings of the Barcelona compositor), and each token gives
its modern spelling by hand in `n`; the page shows it as "Modern spelling".

How the sound is made. Neither spelling is a safe guide to the sound of 1492 on its own: the print
is inconsistent (fallé and hallaron, i and y and e for the same conjunction, s for ss), and the
modern spelling has lost the distinctions that matter (s and ss, ç and z, x and j). So the 1492
form comes from a hand-written lexicon, `pipeline/weft/data/es_lexicon.yaml`, keyed by the modern
spelling. Each value is the word in a normalized spelling of the period, one letter per sound, in
the manner Nebrija recommends (Gramática de la lengua castellana, 1492, book 1, chapters 5-10;
Reglas de orthographía, 1517): ç and c before e/i, z, s, ss, x, j and g before e/i, h, v and b are
each read with one value, below. This module turns that spelling into IPA. An edition token may
override the lookup with `o` (the 1490s spelling for this occurrence: the conjunction printed e,
not y) or with `ipa` ({scheme: ipa}).

The modern form is computed from `n` by the rules of standard Castilian spelling, so a modern
reading needs no hand entry.

Schemes
-------
c1492    Castilian as an educated reader at the court of the Catholic Monarchs would have read the
         letter aloud in 1493, approximate. Evidence: Nebrija's Gramática (1492) and Reglas de
         orthographía (1517), which describe the letters as sounds; his Vocabulario
         español-latino (about 1495) for which words had aspirated h; and the modern synthesis in
         Rafael Lapesa, Historia de la lengua española, and Ralph Penny, A History of the Spanish
         Language, on the medieval sibilants. What the scheme assumes:
         - Six sibilants, three voiceless and three voiced: ç (and c before e, i) = [ts]; z =
           [dz]; ss, and s at the start or end of a word or next to a consonant = [s]; single s
           between vowels = [z]; x = [ʃ]; j, and g before e, i = [ʒ]. The s and z were apical
           (tongue tip raised, as in northern Spain today); the IPA writes plain s and z and the
           KEY says so. The devoicing and merger of these pairs began in the 16th century and is
           not applied. How far the [ts] and [dz] were already losing their stop element by 1492
           is uncertain; they are kept as affricates, the value Nebrija's descriptions support.
         - h from Latin f before a vowel (hallar, hermoso, hazer, hierro, hoja) is an aspiration
           [h]. Nebrija writes these words with h and treats h as a sound. The Barcelona print
           mostly keeps the older spelling f (fallé, fermosas, fazen, fierro, foia); that spelling
           was conservative by 1492, and a Castilian reader of the Toledo norm said [h]. Northern
           speakers (Old Castile) had already lost the aspiration, and a Portuguese or Italian
           reader would have said [f]. h from Latin h (hombres, haber, aunque) is silent. f
           before ue and r stays [f] (fue, frutos).
         - b and v are kept apart: b = [b], v (and u used as a consonant) = [β], a bilabial
           fricative. Medieval Castilian kept two phonemes in the middle of words (cabo with b,
           cavallo with v); at the start of words the distinction was weaker. The lexicon follows
           the spelling of the period for each word. The merger was under way and this point is
           uncertain.
         - ll = [ʎ], ñ = [ɲ], ch = [tʃ], y before a vowel = [ʝ], r tap and rr (and initial r)
           trill, as today.
         - Stress falls where it falls today in every word of the passage, by the same written
           rules. Learned words (illustríssimos, comemoración, concepción) are read with their
           letters.
         Columbus's own speech is NOT modeled. He was Genoese by birth, lived in Portugal for
         about a decade before coming to Castile, and his written Spanish shows Portuguese
         features (Ramón Menéndez Pidal, La lengua de Cristóbal Colón, 1940). The scheme models a
         Castilian reader of the printed text, not the writer.
modern   Standard Castilian of Spain today: c before e, i and z = [θ], j and g before e, i = [x],
         h silent, b and v both [b], ll = [ʝ] (yeísmo, the usual modern pronunciation). Broad
         transcription: the softening of b, d, g between vowels ([β ð ɣ]) is not shown.
rioplata-1918, granada-1931   see "The twentieth century" below.

Each word is phonemized alone. Synalepha and linking between words are not modeled. CAPS mark
the stressed syllable; clitics (articles, most prepositions, object pronouns, que) carry none.

Edition token fields (texts/<work>/edition.yaml)
-----------------------------------------------
t      the word as printed, punctuation attached (Señor:, ésta,); split off into punct
n      the modern spelling; lowercase except proper names. Two words for a contraction (della ->
       de ella), each phonemized
o      the 1490s spelling for this occurrence, overriding the lexicon (the conjunction e)
ipa    {scheme: ipa} override for this occurrence
next   what comes after the word, for the schemes of the 20th century: v a vowel, c a consonant, s the
       sound s, p a pause (a mark of punctuation, or the end of
       a line of verse; a sentence of prose runs on). A token that has it needs no
       entry in the 1490s lexicon, and needs `n` only where today's spelling is another (fué, vió)
weak   true: said without stress here, whatever the scheme (como "as", cuando "when", una voice may
       lean on); false: stressed, though the list of unstressed words has it (un)

The twentieth century
---------------------
The sound is computed from the modern spelling (`n`), as for `modern`, and then changed by the rules of
the scheme. Sources opened for it:
  NT    Tomás Navarro Tomás, Manual de pronunciación española (3rd edition, Madrid, 1926; the first is of
        1918), by section
  HU    Pedro Henríquez Ureña, Observaciones sobre el español en América, Revista de Filología Española 8
        (1921), pages 357-390, by page
  CC    Germán Canale and Magdalena Coll, Historia y presente del yeísmo (rehilado) en el Uruguay, Lexis 40
        (2016), pages 5-40
  Col   Germán Coloma, Argentine Spanish, Journal of the International Phonetic Association 48 (2018)
Which words are unstressed follows NT 166-170: the definite article, prepositions, conjunctions, object
pronouns, mi tu su, the relatives que quien como cuando donde, tan, and cada. Un and una are stressed.

rioplata-1918    The educated speech of Buenos Aires and Montevideo about 1918, for a writer who was born
                 in Salto (Uruguay) and published in Buenos Aires.
  - Seseo: c before e, i and z are [s], like s (NT 93). The s is made with the blade of the tongue, not
    with its tip as in Castile (NT 106, HU 374).
  - y and ll are one sound, [ʒ], the s of measure: lluvia, yo, caballo. NT 121: this has become general in
    Argentina; HU 368: the y that is or comes near the French j is characteristic of Argentina and
    Uruguay. CC cite a witness of 1867-1868 for Buenos Aires and the country around Montevideo. The voiceless sound of Buenos
    Aires today ([ʃ]) is later: CC, after Fontanella de Weinberg, date its start about 1930. Schools
    taught that ll should be kept apart (NT 124 quotes an Argentine handbook of 1914; CC quote Uruguayan
    readers of 1899), so a careful reader may have said [ʎ]; the scheme does not.
  - s before a consonant is a light breath, [h] (respelled ʰ), inside a word and at its end: esto, los
    monos. Before a vowel or a pause it stays [s]. HU 376 names Argentina among the lands where s is
    weakened at the end of a syllable; Col gives [h] before a consonant as the standard of today. That an
    educated reader of 1918 did so when reading aloud is likely and not proved: NT 109 rejects it as a
    vulgarism, common in the popular speech of parts of Spain and America.
    After n (construía) s is kept. Two s that meet (trescientas) are one.
  - j, and g before e, i = [x], near the Castilian sound but never trilled (HU 369-370). NT 131 gives a
    breath as general in Spanish America; HU and Col, who speak of Argentina itself, are followed.
  - Adverbs in -mente have two stresses (NT 165, note).
  - Broad, as in `modern`: b d g soften between vowels, and this is not shown.

granada-1931     An educated reader of the city of Granada about 1931, for the poems of Lorca, who was born
                 near it in 1898. How much Andalusian such a reader kept when reading verse aloud is a
                 judgment, and the scheme is approximate. It is not a model of the poet's own voice, of which
                 no confirmed recording is known. More sources:
  MS    Juan Antonio Moya Corral and Marcin Sosiński, La distinción s/θ en Granada: el punto de partida y la
        situación actual, in El español de Granada (2021); they quote Navarro Tomás, Espinosa and
        Rodríguez-Castellano, La frontera del andaluz (1933), page 249
  - Seseo: z and soft c are [s]. MS: the Granada of the first half of the century was in essence a city of
    seseo and ceceo; in 1933 ceceo was heard chiefly from the common people and was losing ground to seseo
    and to the distinction of s and z. Some educated people will have kept the two apart, as the second
    scheme does. NT 93: seseo was accepted in the most cultivated circles, though in verse the
    distinction was expected.
  - s at the end of a syllable, before a consonant or a pause, is a light breath, [h] (ʰ). NT 106 states this
    of Andalusian speech in general, and holds that correct Spanish does not admit it; educated speakers differ less (NT 2). Before a vowel a
    final s stays [s]. The opening of the vowel before a lost s is not shown.
  - j, and g before e, i = [h], a breath and not a scrape (NT 131 gives it as general in some regions of Spain; MS
    speak of the change from [h] to the Castilian [x] in Granada as a later one).
  - y and ll are one sound, [ʝ] (NT 124: Andalusia is among the regions where this is most general; of an Andalusian it
    is not held a fault). Navarro Tomás notes a y like [ʒ] in parts of Andalusia (NT 121); it is not used.
  - r and l are kept apart at the end of a syllable: their confusion belonged to popular speech (NT 115).
"""
from __future__ import annotations

import re
import unicodedata as ud
from pathlib import Path

import yaml

VERSION = "0.1"
SHOW_TRANSLIT = True
TRANSLIT_LABEL = "Modern spelling"

_LEX: dict | None = None

LEAD_P = re.compile(r"^([(¿¡«“]+)")
TRAIL_P = re.compile(r"([,.;:!?)»”]+)$")
# the marks of a modern book: a dash or dots against the word, «—Voy... voy...»
LEAD_20 = re.compile(r"^([—(¿¡«“]+)")
TRAIL_20 = re.compile(r"([,.;:!?)»”—…]+)$")
CENTURY_20 = {"rioplata-1918", "granada-1931"}
STRONG = set("aeo")
WEAK = set("iu")
ACUTE = {"á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u"}
# unstressed words: articles, the common prepositions and conjunctions, object pronouns,
# possessives before a noun, the relatives que and the proclitic San
CLITICS = {"el", "la", "lo", "los", "las", "un", "a", "al", "de", "del", "en", "con", "por", "sin",
           "para", "pa", "que", "y", "e", "i", "o", "ni", "me", "te", "se", "nos", "os", "vos", "le",
           "les", "mi", "tu", "su", "sus", "mis", "tus", "san", "sant"}


def lexicon() -> dict:
    global _LEX
    if _LEX is None:
        p = Path(__file__).parent / "data" / "es_lexicon.yaml"
        _LEX = {ud.normalize("NFC", k): v for k, v in (yaml.safe_load(p.read_text(encoding="utf-8")) or {}).items()}
    return _LEX


def key(word: str) -> str:
    return ud.normalize("NFC", word).lower()


# ---------------------------------------------------------------- spelling -> segments
def _segments(word: str, scheme: str) -> list[list]:
    """Spelling -> list of [phoneme, kind, written_accent]; kind is 'V' (vowel) or 'C'."""
    w = ud.normalize("NFC", word.lower())
    old = scheme == "c1492"
    out: list[list] = []
    i = 0
    n = len(w)

    def at(k):
        return w[k] if 0 <= k < n else ""

    def vowel_letter(ch):
        return bool(ch) and ch in "aeiouáéíóúü"

    while i < n:
        c, nx = w[i], at(i + 1)
        if c in ACUTE:
            out.append([ACUTE[c], "V", True]); i += 1; continue
        if c in "aeiou":
            out.append([c, "V", False]); i += 1; continue
        if c == "ü":
            out.append(["u", "V", False]); i += 1; continue
        if c == "y":
            # y before a vowel is a consonant; otherwise the vowel i (rey, muy, y)
            if vowel_letter(nx):
                out.append(["ʝ", "C", False])
            else:
                out.append(["i", "V", False])
            i += 1; continue
        if c == "c":
            if nx == "h":
                out.append(["tʃ", "C", False]); i += 2; continue
            if nx in "eéiíy" and nx:
                out.append(["ts" if old else "θ", "C", False]); i += 1; continue
            out.append(["k", "C", False]); i += 1; continue
        if c == "ç":
            out.append(["ts", "C", False]); i += 1; continue
        if c == "z":
            out.append(["dz" if old else "θ", "C", False]); i += 1; continue
        if c == "q":
            # qu before e, i: k (u silent); before a, o: kw (quando, qual in the old spelling)
            if nx == "u" and at(i + 2) in ("e", "i", "é", "í"):
                out.append(["k", "C", False]); i += 2; continue
            out.append(["k", "C", False]); i += 1; continue
        if c == "g":
            if nx == "u" and at(i + 2) in ("e", "i", "é", "í"):
                out.append(["g", "C", False]); i += 2; continue
            if nx in ("e", "i", "é", "í"):
                out.append(["ʒ" if old else "x", "C", False]); i += 1; continue
            out.append(["g", "C", False]); i += 1; continue
        if c == "j":
            out.append(["ʒ" if old else "x", "C", False]); i += 1; continue
        if c == "x":
            if old:
                out.append(["ʃ", "C", False])
            else:
                out.append(["k", "C", False]); out.append(["s", "C", False])
            i += 1; continue
        if c == "h":
            if old:
                out.append(["h", "C", False])
            i += 1; continue
        if c == "l" and nx == "l":
            out.append(["ʎ" if old else "ʝ", "C", False]); i += 2; continue
        if c == "r":
            if nx == "r":
                out.append(["r", "C", False]); i += 2; continue
            prev = at(i - 1)
            out.append(["r" if i == 0 or prev in ("l", "n", "s") else "ɾ", "C", False]); i += 1; continue
        if c == "s":
            if old:
                if nx == "s":
                    out.append(["s", "C", False]); i += 2; continue
                voiced = vowel_letter(at(i - 1)) and vowel_letter(nx)
                out.append(["z" if voiced else "s", "C", False]); i += 1; continue
            out.append(["s", "C", False]); i += 1; continue
        if c == "v":
            out.append(["β" if old else "b", "C", False]); i += 1; continue
        if c == "ñ":
            out.append(["ɲ", "C", False]); i += 1; continue
        if c in "bdfklmnptw":
            out.append([c, "C", False]); i += 1; continue
        if c in "-’'":
            i += 1; continue
        out.append([c, "C", False]); i += 1
    return out


ONSETS = {"pɾ", "bɾ", "tɾ", "dɾ", "kɾ", "gɾ", "fɾ", "βɾ", "pl", "bl", "kl", "gl", "fl", "βl"}


def _syllabify(segs: list[list]) -> tuple[list[list[str]], int | None]:
    """Glides, nuclei, consonant division. Returns syllables (lists of phonemes) and the index of
    the syllable holding a written accent, if any."""
    # glides: an unaccented weak vowel next to another vowel; of two weak vowels the first glides
    k = len(segs)
    for j, (p, kind, acc) in enumerate(segs):
        if kind != "V" or acc or p not in WEAK:
            continue
        prev = segs[j - 1] if j > 0 else None
        nxt = segs[j + 1] if j + 1 < k else None
        nv = nxt and nxt[1] == "V"
        pv = prev and prev[1] == "V" and prev[0] != "_"
        if nv and (nxt[0] in STRONG or (nxt[0] in WEAK)):
            segs[j] = [{"i": "j", "u": "w"}[p], "G", False]
        elif pv and (prev[0] in STRONG):
            segs[j] = [{"i": "j", "u": "w"}[p], "G", False]
    # nuclei: each vowel; a strong vowel after another strong vowel starts a new syllable
    nuclei = [j for j, s in enumerate(segs) if s[1] == "V"]
    if not nuclei:
        return [[s[0] for s in segs]], None
    bounds = []          # start index of each syllable
    for a, b in zip(nuclei, nuclei[1:]):
        between = list(range(a + 1, b))
        cons = [j for j in between if segs[j][1] == "C"]
        if not cons:
            # hiatus (two vowels) or vowel-glide-vowel: the glide opens the next syllable
            gl = [j for j in between if segs[j][1] == "G"]
            bounds.append(gl[0] if gl else b)
            continue
        # a glide right after the first vowel closes its syllable (aunque, reina); one right
        # before the second opens it (tierra). The consonants divide before the last one, or
        # before an obstruent + liquid onset (pobladas, contradicho)
        if len(cons) == 1:
            start = cons[0]
        else:
            last2 = segs[cons[-2]][0] + segs[cons[-1]][0]
            start = cons[-2] if (last2 in ONSETS and cons[-1] == cons[-2] + 1) else cons[-1]
        bounds.append(start)
    sylls, idx = [], 0
    for bnd in bounds + [len(segs)]:
        sylls.append(list(range(idx, bnd)))
        idx = bnd
    acc_syll = None
    for si, sy in enumerate(sylls):
        if any(segs[j][2] for j in sy):
            acc_syll = si
    return [[segs[j][0] for j in sy] for sy in sylls], acc_syll


def _stress(word: str, sylls: list, acc: int | None, weak: bool | None = None) -> int | None:
    if weak:
        return None
    if acc is not None:
        return acc
    w = key(word).strip("-’'")
    if w in CLITICS and weak is None:
        return None
    if len(sylls) == 1:
        return 0
    last = w[-1:]
    return len(sylls) - 2 if last in "aeiouns" else len(sylls) - 1


def _century_20(sylls: list[list[str]], scheme: str, nxt: str | None) -> list[list[str]]:
    """The syllables of the modern reading, in the sounds of a 20th-century scheme. nxt: what follows the word."""
    granada = scheme == "granada-1931"
    change = {"θ": "s", "x": "h"} if granada else {"θ": "s", "ʝ": "ʒ"}
    out = [[change.get(p, p) for p in sy] for sy in sylls]
    vowel = set("aeiou")
    for si, sy in enumerate(out):
        nuc = max((j for j, p in enumerate(sy) if p in vowel), default=-1)
        last = si == len(out) - 1
        for j in range(nuc + 1, len(sy)):
            if sy[j] != "s" or (sy[j - 1] not in vowel and sy[j - 1] not in "jw"):
                continue                                    # only an s after the vowel of its own syllable
            if last:
                sy[j] = "h" if j + 1 < len(sy) or (nxt != "v" if granada else nxt == "c") else "s"
            else:
                sy[j] = "" if out[si + 1][0] == "s" and not granada else "h"
    return [[p for p in sy if p] for sy in out]


def word_ipa(word: str, scheme: str, weak: bool | None = None, nxt: str | None = None) -> tuple[str, int]:
    segs = _segments(word, scheme)
    sylls, acc = _syllabify(segs)
    st = _stress(word, sylls, acc, weak)
    two = None
    if scheme in CENTURY_20:
        if re.search(r"\wmente$", key(word)):               # an adverb in -mente keeps the stress of its adjective
            stem = key(word)[:-5]
            two = st if acc is not None else _stress(stem, sylls[:-2], None)
            st = len(sylls) - 2
        sylls = _century_20(sylls, scheme, nxt)
    parts = []
    for si, sy in enumerate(sylls):
        s = "".join(sy)
        if si == st or (two is not None and si == two):
            parts.append("ˈ" + s)
        else:
            parts.append(("." if parts else "") + s)
    ipa = "".join(parts)
    return ipa, len(sylls)


# ---------------------------------------------------------------- IPA -> respelling
RESPELL = [("tʃ", "ch"), ("ts", "ts"), ("dz", "dz"), ("ʃ", "sh"), ("ʒ", "zh"), ("ʎ", "ly"),
           ("ɲ", "ny"), ("ʝ", "y"), ("β", "v"), ("θ", "th"), ("x", "kh"), ("ɾ", "r"), ("r", "rr"),
           ("j", "y"), ("w", "w"), ("a", "ah"), ("e", "eh"), ("i", "ee"), ("o", "oh"), ("u", "oo"),
           ("ɡ", "g")]


def _respell_syll(s: str) -> str:
    out, i = "", 0
    while i < len(s):
        if s[i] == "h" and (i + 1 == len(s) or s[i + 1] not in "aeioujw"):
            out += "ʰ"                                     # what is left of an s at the end of a syllable
            i += 1
            continue
        for a, b in RESPELL:
            if s.startswith(a, i):
                out += b
                i += len(a)
                break
        else:
            out += s[i]
            i += 1
    return out


def respell(ipa: str) -> str:
    words = []
    for w in ipa.split(" "):
        sylls = re.split(r"(?=ˈ)|\.", w)
        parts = []
        for sy in sylls:
            if not sy:
                continue
            if sy.startswith("ˈ"):
                parts.append(_respell_syll(sy[1:]).upper())
            else:
                parts.append(_respell_syll(sy))
        words.append("-".join(parts))
    return " ".join(words)


# ---------------------------------------------------------------- the 1490s spelling
def old_spelling(n: str) -> str | None:
    """The lexicon's 1490s spelling for a modern form (one or more words)."""
    v = lexicon().get(key(n))
    if isinstance(v, dict):
        v = v.get("c1492")
    return v


def sibilants(spelling: str) -> list[str]:
    """The sibilant letters of a spelling, read with their 1490s values: ts dz s z ʃ. Used to
    compare the print with the lexicon; j, g and i (which the print uses for j) are left out
    because the print's i does not tell vowel from consonant."""
    w = re.sub(r"[^a-zçñ]", "", ud.normalize("NFD", spelling.lower()).replace("̧", "ç"))
    w = ud.normalize("NFC", w)
    out, i = [], 0
    vow = set("aeiouy")
    while i < len(w):
        c = w[i]
        nx = w[i + 1] if i + 1 < len(w) else ""
        if c == "ç" or (c == "c" and nx in "eiy" and nx):
            out.append("ts")
        elif c == "z":
            out.append("dz")
        elif c == "x":
            out.append("ʃ")
        elif c == "s":
            if nx == "s":
                out.append("s"); i += 2; continue
            prev = w[i - 1] if i else ""
            out.append("z" if prev in vow and nx in vow and prev and nx else "s")
        i += 1
    return out


def phon_ipa(n: str, scheme: str, override: str | None = None, weak: bool | None = None,
             nxt: str | None = None) -> tuple[str, int]:
    if scheme == "c1492":
        sp = override or old_spelling(n)
        if not sp:
            return "?", 0
    else:
        sp = n
    ipas, total = [], 0
    for part in sp.split():
        ip, k = word_ipa(part, scheme, weak, nxt)
        ipas.append(ip)
        total += k
    return " ".join(ipas), total


# ---------------------------------------------------------------- hooks
def token_fields(surface: str, et: dict, group: dict) -> tuple[dict, list[tuple[str, str]]]:
    """Split punctuation off the printed word, check the lexicon, and compare the sibilant letters
    of the print with the 1490s spelling the lexicon gives (a sensor: a difference is either a
    printing habit, such as s for ss, or a lexicon error)."""
    fields: dict = {}
    fails: list[tuple[str, str]] = []
    word = surface
    modern_book = bool(et.get("next"))                     # a work of the 20th century: no 1490s form is asked for
    ml = (LEAD_20 if modern_book else LEAD_P).search(word)
    if ml:
        fields["lead"] = ml.group(1)
        word = word[ml.end():]
    mt = (TRAIL_20 if modern_book else TRAIL_P).search(word)
    if mt:
        fields["punct"] = mt.group(1)
        word = word[:mt.start()]
    if word != surface:
        fields["surface"] = word
    if modern_book:
        return fields, fails
    n = et.get("n")
    if not n:
        fails.append(("modern-spelling-missing", surface))
        return fields, fails
    old = et.get("o") or old_spelling(n)
    if not old and not (et.get("ipa") or {}).get("c1492"):
        fails.append(("lexicon-missing", n))
        return fields, fails
    if old:
        printed = word.replace("[", "").replace("]", "")
        if sibilants(printed) != sibilants(old.replace(" ", "")):
            fails.append(("print-sibilant-differs", f"{printed} / {old}"))
    return fields, fails


WANTS_TOKEN = True        # draft passes the edition token: its n, o and ipa override (pin 201)


def phonemize(word: str, scheme: str = "c1492", quantities=None, etok: dict | None = None, **_) -> dict:
    """`word` is the token's modern spelling (n)."""
    if etok is not None and etok.get("next") and not etok.get("n"):
        word = TRAIL_20.sub("", LEAD_20.sub("", word))     # the print's spelling is today's
        etok = {**etok, "n": word}
    ctx = {"n": etok.get("n"), "o": etok.get("o"), "ipa": etok.get("ipa") or {},
           "weak": etok.get("weak"), "next": etok.get("next")} if etok is not None else {}
    ctx = ctx if ctx.get("n") == word else {}
    ov = (ctx.get("ipa") or {}).get(scheme)
    if ov:
        ipa = ov
        syl = len([p for p in re.split(r"[.ˈ ]", ov) if p])
    else:
        ipa, syl = phon_ipa(word, scheme, ctx.get("o") if scheme == "c1492" else None,
                            ctx.get("weak"), ctx.get("next"))
    return {"ipa": ipa, "respell": respell(ipa) if ipa != "?" else "?", "syllables": syl}


def line_checks(text: str, etoks: list[dict], edition: dict) -> list[tuple[str, str]]:
    """Sensor: stress should fall on the same syllable (counted from the end of the word) in both
    schemes; the scheme assumes no stress shift since 1492, so a difference is a lexicon error."""
    out = []
    for t in etoks:
        n = t.get("n")
        if not n or t.get("ipa") or t.get("next"):
            continue
        a, _ = phon_ipa(n, "c1492", t.get("o"))
        b, _ = phon_ipa(n, "modern")
        if a == "?":
            continue

        def pos(ipa):
            res = []
            for w in ipa.split(" "):
                sy = [s for s in re.split(r"(?=ˈ)|\.", w) if s]
                res.append(next((len(sy) - k for k, s in enumerate(sy) if s.startswith("ˈ")), 0))
            return res
        pa, pb = pos(a), pos(b)
        if len(pa) != len(pb):
            # a contraction (della, desta) is one word in 1492 and two today: compare the last
            pa, pb = pa[-1:], pb[-1:]
        if pa != pb:
            out.append(("stress-differs-between-schemes", f"{t['t']} {a} / {b}"))
    return out


KEY = {
    "granada-1931": [
        ("", "An educated reader of the city of Granada about 1931; approximate. How much of the Andalusian sound such a reader kept in verse is a judgment. It is not the poet's own voice: no confirmed recording of it is known."),
        ("", "Hyphens divide syllables; CAPS mark the stressed syllable. Articles, prepositions, most conjunctions and the short pronouns are unstressed."),
        ("ah eh ee oh oo", "the five vowels, as in father, bet, machine, note, rule, but short and pure"),
        ("s", "s, z, and c before e or i (silencio, azul, corazón): all one sound, as in sun. Some educated people of Granada kept z apart, as in the second scheme"),
        ("ʰ", "s at the end of a syllable, before a consonant or a pause (los ríos, gritos): a light breath, a weak h. Before a vowel it stays s (los olivos)"),
        ("h", "j, and g before e or i (naranjos, gitana): the h of hat, softer than the Castilian sound"),
        ("y", "y before a vowel, and ll (lleva, llora): as in yes, with more friction"),
        ("ch", "ch (flecha): as in church"),
        ("ny", "ñ (puñal): the ny of canyon"),
        ("r rr", "r is a single tap of the tongue, as in American butter; rr, and r at the start of a word, is trilled"),
        ("", "h is silent; b and v are the same sound (softened between vowels, as are d and g; not shown)"),
    ],
    "rioplata-1918": [
        ("", "The educated speech of Buenos Aires and Montevideo about 1918, after descriptions printed in 1921 and 1926. How often an educated reader let an s go before a consonant is uncertain."),
        ("", "Hyphens divide syllables; CAPS mark the stressed syllable. Articles, prepositions, most conjunctions and the short pronouns are unstressed."),
        ("ah eh ee oh oo", "the five vowels, as in father, bet, machine, note, rule, but short and pure"),
        ("zh", "y before a vowel, and ll (yo, silla, llevó): the s of measure. In Buenos Aires today many say sh instead; that is later"),
        ("s", "s, z, and c before e or i (cazador, ceniza, luz): all one sound, as in sun"),
        ("ʰ", "s before a consonant (estaba, los cueros): a light breath, a weak h"),
        ("kh", "j, and g before e or i (viaje, gigante): as ch in Scottish loch, but soft"),
        ("ch", "ch (mucho): as in church"),
        ("ny", "ñ (leña): the ny of canyon"),
        ("r rr", "r is a single tap of the tongue, as in American butter; rr, and r at the start of a word, is trilled"),
        ("", "h is silent; b and v are the same sound (softened between vowels, as are d and g; not shown)"),
    ],
    "c1492": [
        ("", "Castilian of about 1492, as Nebrija describes the letters; approximate. A Castilian reader of the printed letter is modeled, not Columbus's own Genoese and Portuguese-colored Spanish."),
        ("", "Hyphens divide syllables; CAPS mark the stressed syllable. Articles, most prepositions and object pronouns are unstressed."),
        ("ah eh ee oh oo", "the five vowels, as in father, bet, machine, note, rule, but short and pure"),
        ("ts", "ç, and c before e or i (concepción kohn-tsehp-TSYOHN, conmemoración koh-meh-moh-rah-TSYOHN): t and s together, as in cats"),
        ("dz", "z (plazer, altezas, hazen): d and z together, as in adze"),
        ("s z", "s and z with the tip of the tongue raised toward the gums (apical), a sound between s and sh, as in northern Spain today. Single s between vowels is voiced z (cosa, KOH-zah); ss is voiceless (assí)"),
        ("sh", "x (not in this passage), as in ship"),
        ("zh", "j, and g before e or i (gente, mugeres, Juana): the s of measure"),
        ("h", "aspirated, as in English hat, in words with h from Latin f (hallar, hermoso, hazer, hierro, hoja), which the print still writes with f (fallé, fermosas, fazen). Silent where the h comes from Latin h (hombres, haber)"),
        ("v", "v, and u used as a consonant (uandera, marauilla): made with both lips, not lip and teeth; distinct from b in most words in 1492, though the two were merging"),
        ("ly", "ll (llaman, della): the lli of million said as one sound"),
        ("ny", "ñ (señor): the ny of canyon"),
        ("y", "y before a vowel (yo, aya): as in yes, with more friction"),
        ("r rr", "r is a single tap of the tongue, as in American butter; rr, and r at the start of a word, is trilled"),
    ],
    "modern": [
        ("", "Standard Castilian of Spain today. Hyphens divide syllables; CAPS mark the stressed syllable. Broad transcription."),
        ("ah eh ee oh oo", "the five vowels, short and pure"),
        ("th", "c before e or i, and z: as in thin (distinción, the usage of central and northern Spain)"),
        ("kh", "j, and g before e or i: as ch in Scottish loch"),
        ("y", "y and ll (yeísmo, the usual modern pronunciation): as in yes, with more friction"),
        ("ny", "ñ: the ny of canyon"),
        ("r rr", "r is a single tap; rr, and r at the start of a word, is trilled"),
        ("", "h is silent; b and v are the same sound (softened between vowels, not shown)"),
    ],
}
SCHEME_LABELS = {"c1492": "Castilian about 1492: Nebrija's day (approximate)",
                 "rioplata-1918": "The River Plate about 1918: educated speech of Buenos Aires and Montevideo",
                 "granada-1931": "Granada about 1931: an educated reader of the city (approximate)",
                 "modern": "Modern Castilian"}
