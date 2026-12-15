"""Middle Dutch (dum) and Old Dutch (odt): the medieval spelling -> syllables and stress -> sound.

Unlike the early modern Dutch module, which sounds each word from its modern spelling, this module
sounds the word from the medieval spelling itself, normalized where the manuscript's letters are
ambiguous. Middle Dutch spelling is close to the sound of its own day (the scribes had no fixed
standard and wrote what they heard), while the modern spelling of the same word records seven
centuries of later change, so the modern form is shown as a gloss row and never sounded.

Edition token fields (texts/<work>/edition.yaml)
-----------------------------------------------
t      the word as the edition prints it, punctuation attached (Reinaerde.)
s      the spelling the sound is read from, where it differs from t: the manuscript's u for v (uos:
       vos), i for j (iaer: jaer), a length the scribe did not write (Old Dutch: hagunnan, with a
       macron on a long vowel, nū), a separated clitic (datter: dat er). Default: t without its
       punctuation
n      the modern Dutch spelling of the same word form, shown on the page as "Modern Dutch"; a
       word with no modern descendant gives the nearest modern word (hinase: het en zij)
syl    syllables with the stress marked, where the rule is wrong (ˈwil.lem, ge.ˈbo.ren); otherwise
       the lexicon (pipeline/weft/data/dum_lexicon.yaml, keyed by s) or the rule decide
ipa    {scheme: ipa} override for this occurrence

Schemes
-------
mnl1260   Middle Dutch of Flanders about 1260, approximate: the Comburg and Dyck manuscripts of Van
          den vos Reynaerde are a century younger than the poem, and the sound is reconstructed from
          their spelling, from rhyme, and from the historical grammars (M. Schönfeld, Historische
          grammatica van het Nederlands, revised by A. van Loey, 1959; A. van Loey, Middelnederlandse
          spraakkunst II, Klankleer, 1976; J. Franck, Mittelniederländische Grammatik, 1910).
          Features modeled:
          - the old long i (ij, y, i in open syllables) is still a long [iː], not yet a diphthong;
            the old long u (uu, u in open syllables) is [yː]; ie is [iə] and oe is [uə], the
            diphthongal values the grammars give the Flemish of the period; ou is [ɔu] (from ol
            before d and t, and in vrouwe); ei is [ɛi]; eu and ue are [øː]
          - a short vowel in an open syllable has been lengthened: vader [vaː.dər], and e and o in
            open syllables are the close long [eː] and [oː]
          - sc and sch at the start of a word are [sk] (scone, scande); the change to [sx] is later.
            After a vowel, sch has already become [s] (malsch, bosch, dietsche, as the modern mals, bos,
            Diets show); van Loey dates the simplification of the medial and final cluster early
          - g and gh are the voiced fricative [ɣ]; ch is [x]; h is sounded; w is bilabial [w]
          - s before a vowel is voiced [z] at the start of a word (soe, sal), between vowels (dese,
            grijsen) and after a prefix (versamet), as the later spelling with z confirms; final
            obstruents are voiceless (goet, lant)
          - h is sounded where it is etymological; the unetymological h the Flemish scribes write
            (hu for u, and hic, hinase in the Old Dutch lines) marks the loss of h in their own speech,
            and the edition gives such a word a reading form s without the h
          - final -e is a full syllable [ə], and -en keeps its n
          - r is a tongue-tip trill
          Not modeled: the Flemish lowering of i and u before r and l, the difference between sharp-
          long and soft-long e and o, the quality of unstressed vowels other than e.
odt1100   Old Dutch (Old Low Franconian) about 1100, for the probatio pennae Hebban olla vogala,
          approximate. The sound follows the Old Dutch of the Wachtendonck Psalms as described by
          Quak and van der Horst (Inleiding Oudnederlands, 2002) and Schönfeld and van Loey (1959):
          th is still [θ], h is sounded before a vowel, u is the back [u], a is [a], unstressed vowels
          are not yet reduced to [ə] (olla, nestas keep their a), and vowel length comes from the
          edition's macrons (nū, wē). Where the two lines show West Flemish or Kentish features (olla
          for alla, hic with an unetymological h), the letters are read as written.
classroom "As Middle Dutch is read aloud in Dutch classrooms today (not a reconstruction)": the
          modern Dutch letter values applied to the medieval spelling. ij and y as [ɛi], ie as [i],
          oe as [u], u in an open syllable as [y], ou as [ʌu], sc as [sk], g as [ɣ], the n of -en kept
          as reading aloud keeps it.

Stress falls on the first syllable of the root; the prefixes be-, ge-, ghe-, ver-, ont-, her- and
(Old Dutch) ha-, un- are unstressed. A word the rule divides wrongly takes a lexicon entry or a syl
field, and every polysyllable with neither is reported as syllables-by-rule.
"""
from __future__ import annotations

import re
import unicodedata as ud
from pathlib import Path

import yaml

VERSION = "0.2"
SHOW_TRANSLIT = True
TRANSLIT_LABEL = "Modern Dutch"

LEAD_P = re.compile(r"^([(\[„“‘\"]+)")
TRAIL_P = re.compile(r"((?:[,;:!?)\]”’\"]|(?<![0-9])\.)+)$")      # a point followed by a closing quote (onghewroken.’) comes off whole

SCHEMES = ("mnl1260", "odt1100", "classroom")
UNSTRESSED = {"die", "dat", "de", "een", "en", "ende", "te", "in", "van", "met", "bi", "om", "op", "tot",
              "als", "of", "men", "al", "si", "hi", "ic", "hic", "wi", "we", "ghi", "gi", "so", "soe",
              "doe", "do", "daer", "haer", "hare", "sijn", "sine", "mi", "di", "du", "thu", "nu", "nū",
              "wat", "wie", "waer", "dan", "want", "maer", "mer", "ne", "en", "noch", "oec", "ooc"}
PREFIXES = ("ghe", "ge", "be", "ver", "ont", "her")      # the Old Dutch ha- and un- (hagunnan, unbīdan) are in the lexicon, not here: ha- begins too many Middle Dutch roots (haghe, hare)

_LEX: dict | None = None


def lexicon() -> dict:
    global _LEX
    if _LEX is None:
        p = Path(__file__).parent / "data" / "dum_lexicon.yaml"
        _LEX = {ud.normalize("NFC", k): v for k, v in (yaml.safe_load(p.read_text(encoding="utf-8")) or {}).items()} if p.exists() else {}
    return _LEX


def key(word: str) -> str:
    return ud.normalize("NFC", word.replace("’", "'")).lower()


# ---------------------------------------------------------------- spelling -> syllables
LONG_MARK = {"ā": "a", "ē": "e", "ī": "i", "ō": "o", "ū": "u", "ȳ": "y"}
VOWEL_G = ["aei", "oei", "ieu", "eeu", "aai", "ooi", "oey", "ae", "aa", "ee", "oo", "uu", "ie", "oe", "ue", "eu",
           "ei", "ey", "ij", "ui", "uy", "ou", "au", "ai", "ay", "oi", "oy", "ii", "a", "e", "i", "o", "u", "y",
           "ā", "ē", "ī", "ō", "ū", "ȳ"]
CONS_G = ["sch", "gh", "ch", "ck", "ng", "th", "ph", "qu", "dt", "sc", "b", "c", "d", "f", "g", "h", "j", "k",
          "l", "m", "n", "p", "r", "s", "t", "v", "w", "x", "z", "'"]
ONSETS = {"bl", "br", "dr", "dw", "fl", "fr", "gl", "gr", "ghl", "ghr", "cl", "cr", "kl", "kn", "kr", "pl", "pr",
          "sl", "sm", "sn", "sw", "tr", "tw", "vl", "vr", "wr", "sp", "st", "sc", "scr", "spr", "str", "schr", "thr"}


def graphemes(s: str) -> list[tuple[str, str]]:
    out, i = [], 0
    while i < len(s):
        for g in VOWEL_G:
            if s.startswith(g, i):
                out.append((g, "V")); i += len(g); break
        else:
            for g in CONS_G:
                if s.startswith(g, i) and not (g == "ng" and s[i + 2:i + 3] == "h"):   # n + gh (dinghen, onghemaket)
                    out.append((g, "C")); i += len(g); break
            else:
                out.append((s[i], "C")); i += 1
    return out


def syllabify_rule(word: str) -> list[str]:
    gs = graphemes(word)
    vidx = [k for k, (_, t) in enumerate(gs) if t == "V"]
    if len(vidx) < 2:
        return [word]
    cuts = []
    for a, b in zip(vidx, vidx[1:]):
        cl = [g for g, _ in gs[a + 1:b]]
        if not cl:
            cuts.append(b); continue
        take = 0 if cl[-1] == "ng" else 1
        for n in range(len(cl), 1, -1):
            if "".join(cl[-n:]) in ONSETS:
                take = n; break
        cuts.append(b - take)
    sylls, start = [], 0
    for c in cuts:
        sylls.append("".join(g for g, _ in gs[start:c])); start = c
    sylls.append("".join(g for g, _ in gs[start:]))
    # ck is a doubled k (dicken, Madocke): it closes the syllable before it, so the vowel stays short
    out = []
    for i, s in enumerate(sylls):
        if i and s.startswith("ck") and out:
            out[-1] += "c"; s = s[1:]
        out.append(s)
    return out


def stress_rule(sylls: list[str], word: str) -> int | None:
    if len(sylls) == 1:
        return None if word in UNSTRESSED else 0
    for p in PREFIXES:
        if sylls[0] == p and len(sylls) > 1:
            return 1
    return 0


def lex_entry(word: str, etok: dict | None = None) -> tuple[list[str], int | None, dict, bool]:
    """(syllables, stressed index or None, per-scheme IPA overrides, from lexicon or syl field)."""
    e = (etok or {}).get("syl") or lexicon().get(key(word))
    over = {}
    if isinstance(e, dict):
        over = {k: v for k, v in e.items() if k in SCHEMES}
        e = e.get("syl")
    if isinstance(e, str):
        sylls = e.split(".")
        st = next((k for k, s in enumerate(sylls) if s.startswith("ˈ")), None)
        return [s.lstrip("ˈ") for s in sylls], st, over, True
    sylls = syllabify_rule(key(word))
    return sylls, stress_rule(sylls, key(word)), over, False


# ---------------------------------------------------------------- syllable -> IPA
def nucleus(v: str, scheme: str, stressed: bool, open_: bool, last: bool, poly: bool) -> str:
    long_mark = v in LONG_MARK
    if long_mark:
        v = LONG_MARK[v]
    if scheme == "odt1100":
        base = {"a": "a", "e": "ɛ", "i": "ɪ", "o": "ɔ", "u": "u", "y": "i", "ie": "iə", "ei": "ɛi", "ou": "ɔu",
                "uo": "uə", "au": "au", "ae": "aː", "aa": "aː", "ee": "eː", "oo": "oː", "uu": "uː", "ii": "iː"}
        out = base.get(v, v)
        if long_mark:
            out = {"a": "aː", "ɛ": "eː", "ɪ": "iː", "ɔ": "oː", "u": "uː", "i": "iː"}.get(out, out + "ː")
        return out
    mnl = scheme == "mnl1260"
    fixed = {"aa": "aː", "ae": "aː", "ee": "eː", "oo": "oː", "uu": "yː" if mnl else "y",
             "ie": "iə" if mnl else "i", "oe": "uə" if mnl else "u", "ue": "øː", "eu": "øː",
             "ei": "ɛi", "ey": "ɛi", "ij": "iː" if mnl else "ɛi", "ii": "iː", "ui": "yː" if mnl else "œy",
             "uy": "yː" if mnl else "œy", "ou": "ɔu" if mnl else "ʌu", "au": "ɔu" if mnl else "ʌu",
             "ai": "aːi", "ay": "aːi", "oi": "oːi", "oy": "oːi", "aai": "aːi", "ooi": "oːi", "oei": "uːi", "oey": "uːi", "ieu": "iu", "eeu": "eːu", "aei": "aːi"}
    if v in fixed:
        return fixed[v]
    if v == "y":
        return "iː" if mnl else "ɛi"
    if not stressed and v == "e":
        return "ə"                      # unstressed e, open or closed (Reinaerde, maecten, the clitics te and ne); other vowels keep their quality
    if v == "a":
        return "aː" if open_ else "a" if mnl else "ɑ"
    if v == "e":
        return "eː" if open_ else "ɛ"
    if v == "i":
        return ("iː" if mnl else "i") if open_ else "ɪ"
    if v == "o":
        return "oː" if open_ else "ɔ"
    if v == "u":
        return ("yː" if mnl else "y") if open_ else "ʏ"
    return v


FRONT = ("e", "i", "y", "ie", "ee", "ei", "ey", "eu", "ue", "ij", "ē", "ī")
VOWEL_LETTERS = "aeiouyāēīōūæë"


def consonant(c: str, scheme: str, coda: bool, nxt: str, initial: bool, voice_s: bool = False) -> str:
    """initial: the first sound of the word. voice_s: the position voices an s (word-initial, after a vowel,
    after a prefix) when a vowel or w follows."""
    if c == "c":
        c = "s" if nxt.startswith(FRONT) else "k"
    if c == "s" and scheme == "mnl1260" and (initial or voice_s) and not coda and nxt and nxt[0] in VOWEL_LETTERS + "w":
        return "z"
    if c == "sch" and not initial:
        return "s" if coda or scheme == "mnl1260" else "sx"       # malsch, bosch, dietsche: the cluster has simplified
    m = {"sch": "sk" if scheme == "mnl1260" else "sx", "sc": "sk", "ch": "x", "ng": "ŋ", "gh": "ɣ", "ck": "k", "th": "θ" if scheme == "odt1100" else "t",
         "ph": "f", "qu": "kw", "dt": "t", "g": "x" if coda else "ɣ", "w": "ʋ" if scheme == "classroom" else "w",
         "x": "ks", "j": "j", "h": "h", "'": "", "v": "v", "z": "z", "y": "j"}
    out = m.get(c, c)
    if coda:
        out = {"b": "p", "d": "t", "v": "f", "z": "s", "ɣ": "x"}.get(out, out)
    return out


def syllable_ipa(syl: str, scheme: str, stressed: bool, last: bool, poly: bool, initial: bool, voice_s: bool = False) -> str:
    gs = graphemes(syl)
    vi = next((k for k, (_, t) in enumerate(gs) if t == "V"), None)
    if vi is None:
        return "".join(consonant(g, scheme, True, "", initial) for g, _ in gs)
    onset, v, coda = gs[:vi], gs[vi][0], gs[vi + 1:]
    out = "".join(consonant(g, scheme, False, (onset[k + 1][0] if k + 1 < len(onset) else v), initial and k == 0,
                            voice_s and k == 0)
                  for k, (g, _) in enumerate(onset))
    out += nucleus(v, scheme, stressed, not coda, last, poly)
    for k, (g, _) in enumerate(coda):
        nx = coda[k + 1][0] if k + 1 < len(coda) else ""
        if g == "n" and nx in ("k", "c", "g", "gh", "ch", "ck", "x"):
            out += "ŋ"; continue
        out += consonant(g, scheme, True, nx, False)
    return out


def word_ipa(word: str, scheme: str, etok: dict | None = None) -> tuple[str, int, bool]:
    sylls, st, over, known = lex_entry(word, etok)
    if over.get(scheme):
        ipa = over[scheme]
        return ipa, len(ipa.split(".")), True
    parts = []
    for i, s in enumerate(sylls):
        nxt = sylls[i + 1] if i + 1 < len(sylls) else ""
        prev = sylls[i - 1] if i else ""
        voice_s = bool(prev) and (prev[-1:] in VOWEL_LETTERS or prev in PREFIXES)     # dese, versamet
        ip = syllable_ipa(s, scheme, i == st, i == len(sylls) - 1, len(sylls) > 1, i == 0, voice_s)
        if nxt and (s[-1:] == nxt[:1] or (s.endswith("c") and nxt.startswith("k"))) and s[-1:] not in "aeiouy":
            ip = ip[:-1] if not ip.endswith("ŋ") else ip      # a doubled consonant (also ck) is one sound
        elif nxt and nxt.startswith(("gh", "g", "k", "c")) and nxt not in ("ghe", "ge") and ip.endswith("n"):
            ip = ip[:-1] + "ŋ"                                # n before a velar across the boundary (dinghen, coninghe)
        parts.append(("ˈ" if i == st and len(sylls) > 1 else "") + ip)
    return ".".join(parts), len(sylls), known


# ---------------------------------------------------------------- IPA -> respelling
RESPELL = [("aːi", "aay"), ("oːi", "ohy"), ("uːi", "ooy"), ("eːu", "ayw"), ("iə", "ee-uh"), ("uə", "oo-uh"), ("ɛi", "ei"),
           ("œy", "öy"), ("ɔu", "ow"), ("ʌu", "ow"), ("iu", "eew"), ("au", "ow"), ("aː", "aa"), ("eː", "ay"), ("oː", "oh"),
           ("øː", "öö"), ("iː", "ee"), ("yː", "üü"), ("uː", "oo"), ("sx", "skh"), ("ɑ", "ah"), ("ɛ", "e"), ("ə", "uh"),
           ("ɪ", "i"), ("i", "ee"), ("ɔ", "o"), ("o", "oh"), ("u", "oo"), ("y", "ü"), ("ʏ", "ö"), ("x", "kh"), ("ɣ", "gh"),
           ("ŋ", "ng"), ("ʋ", "w"), ("θ", "th"), ("j", "y")]


def respell_syl(s: str) -> str:
    out, i = "", 0
    while i < len(s):
        for a, b in RESPELL:
            if s.startswith(a, i):
                out += b; i += len(a); break
        else:
            out += s[i]; i += 1
    return out


def respell(ipa: str) -> str:
    words = []
    for w in ipa.split(" "):
        sy = [(respell_syl(s.lstrip("ˈ")).upper() if s.startswith("ˈ") else respell_syl(s)) for s in w.split(".")]
        words.append("-".join(sy))
    return " ".join(words)


# ---------------------------------------------------------------- language hooks
def _bare(surface: str) -> str:
    w = surface
    ml = LEAD_P.search(w)
    if ml:
        w = w[ml.end():]
    mt = TRAIL_P.search(w)
    if mt:
        w = w[:mt.start()]
    return w


def reading_form(surface: str, et: dict) -> str:
    return et.get("s") or _bare(surface)


def token_fields(surface: str, et: dict, group: dict) -> tuple[dict, list[tuple[str, str]]]:
    fields: dict = {}
    fails: list[tuple[str, str]] = []
    word = surface
    ml = LEAD_P.search(word)
    if ml:
        fields["lead"] = ml.group(1); word = word[ml.end():]
    mt = TRAIL_P.search(word)
    if mt:
        fields["punct"] = mt.group(1); word = word[:mt.start()]
    if word != surface:
        fields["surface"] = word
    if not et.get("n"):
        fails.append(("modern-dutch-missing", surface))
    for w in reading_form(surface, et).split():
        sylls, _, _, known = lex_entry(w, et)
        if len(sylls) > 1 and not known and not et.get("ipa"):
            fails.append(("syllables-by-rule", w))
    return fields, fails


WANTS_TOKEN = True        # draft passes the edition token and the printed surface; the sound is read from s or t, never n


def phonemize(word: str, scheme: str = "mnl1260", quantities=None, etok: dict | None = None, surface: str | None = None, **_) -> dict:
    ov = (etok.get("ipa") or {}).get(scheme) if etok else None
    if ov:
        return {"ipa": ov, "respell": respell(ov), "syllables": len(re.split(r"[. ]", ov))}
    form = reading_form(surface or word, etok or {}) if (etok is not None or surface) else word
    parts, n = [], 0
    for w in form.split():
        ipa, k, _ = word_ipa(w, scheme, etok)
        parts.append(ipa); n += k
    ipa = " ".join(parts)
    return {"ipa": ipa, "respell": respell(ipa), "syllables": n}


KEY = {
    "mnl1260": [
        ("", "Middle Dutch of Flanders about 1260, approximate: reconstructed from the manuscripts' spelling, the rhymes, and the historical grammars (van Loey)."),
        ("CAPS", "the stressed syllable; hyphens divide syllables. Small words (die, dat, ende, van) are unstressed"),
        ("uh", "the reduced vowel of unstressed syllables (ə); final -e is always a syllable"),
        ("ee", "ij, y and i in an open syllable: a long ee as in see, not yet the modern ij"),
        ("üü", "uu and u in an open syllable: a long ü (say ee with rounded lips), not yet the modern ui"),
        ("ee-uh", "ie: ee gliding to uh"),
        ("oo-uh", "oe: oo gliding to uh"),
        ("ow", "ou (oude, vrouwe): o as in hot gliding to oo"),
        ("ei", "ei and ey: e as in bet gliding to ee"),
        ("aa ay oh öö", "long vowels, also for a, e and o in an open syllable (vader, leven, boven)"),
        ("ah e i o ö", "short vowels in closed syllables"),
        ("sk", "sc and sch at the start of a word (scone, scande): s followed by k; after a vowel, sch is a plain s (malsch, dietsche)"),
        ("gh", "g and gh: a voiced fricative made at the back of the mouth, as in Spanish lago"),
        ("kh", "ch and final g: the ch of Scottish loch"),
        ("z", "s before a vowel at the start of a word (soe, sal) and between vowels (dese), voiced"),
        ("w", "w made with both lips, as in English"),
        ("r", "a trilled r with the tip of the tongue"),
    ],
    "odt1100": [
        ("", "Old Dutch about 1100, approximate: the sound values of the Wachtendonck Psalms applied to the two lines, with length from the edition's macrons."),
        ("CAPS", "the stressed syllable; hyphens divide syllables"),
        ("ah e i o oo", "short vowels: a as in father but short, e as in bet, i as in bit, o as in hot, u as in put; unstressed vowels keep their quality"),
        ("aa ay ee oh oo", "long vowels, where the edition marks them"),
        ("th", "th as in thin"),
        ("gh", "g: a voiced fricative made at the back of the mouth"),
        ("h", "h sounded before a vowel, as in English"),
        ("w", "w made with both lips, as in English"),
        ("r", "a trilled r with the tip of the tongue"),
    ],
    "classroom": [
        ("", "Middle or Old Dutch as read aloud in Dutch classrooms today: modern letter values applied to the medieval spelling. Not a reconstruction."),
        ("CAPS", "the stressed syllable; hyphens divide syllables"),
        ("uh", "the reduced vowel of unstressed syllables (ə); final -e is a syllable and the n of -en is kept, as reading aloud keeps it"),
        ("ei", "ij, y and ei: e as in bet gliding to ee"),
        ("ee", "ie: as in see"),
        ("oo", "oe: as in boot"),
        ("ü üü", "u in an open syllable and uu: say ee with rounded lips"),
        ("öy", "ui: a rounded open e gliding to a rounded ee"),
        ("ow", "ou: a vowel near the u of cut gliding to oo"),
        ("sk", "sc: s followed by k"),
        ("gh", "g and gh: a fricative at the back of the mouth"),
        ("kh", "ch: the ch of Scottish loch"),
        ("w", "w made with the lower lip against the upper teeth"),
    ],
}
SCHEME_LABELS = {"mnl1260": "Middle Dutch of Flanders about 1260: Willem's day (approximate)",
                 "odt1100": "Old Dutch about 1100 (approximate)",
                 "classroom": "As read in Dutch classrooms today (not a reconstruction)"}
