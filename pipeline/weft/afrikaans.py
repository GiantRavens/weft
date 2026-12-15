"""Afrikaans (af): standard spelling -> syllables and stress -> sound.

Afrikaans descends from the colloquial Dutch of Holland carried to the Cape from 1652, mixed there
with the speech of settlers from Zeeland, Brabant and Germany and of the Khoekhoe and enslaved
people who learned it, and it diverged from Dutch over the eighteenth century. Its spelling was
fixed by the Afrikaanse Woordelys en Spelreëls (first edition 1917) and is close to the sound, so
the sound of each word is computed from its standard spelling, given in the token's n field where
the print spells differently (Marais's wijd of 1905 for wyd; the pre-1917 ij).

Edition token fields (texts/<work>/edition.yaml)
-----------------------------------------------
t      the word as printed, punctuation attached (skraal.)
n      the standard spelling of the same word form (Afrikaanse Woordelys en Spelreëls); the page
       shows it as "Standard spelling"; the sound is computed from it. A clitic group is written
       apart ('n meisie stays 'n meisie)
ipa    {scheme: ipa} override for this occurrence

Scheme
------
standard  Standard Afrikaans as the handbooks describe it: T. H. le Roux and P. de V. Pienaar,
          Afrikaanse fonetiek (1927); M. de Villiers and F. A. Ponelis, Afrikaanse klankleer
          (1987); D. Wissing, Afrikaans phonology (Taalportaal). The pronunciation of 1905, when
          Marais wrote Winternag, is not separately recoverable from these: the first description
          (le Roux and Pienaar) is a generation later, and it records the speech of educated
          Transvaal and Free State speakers, which is what the scheme models. Features:
          - y and ei are one sound [əi]; ui is [œy]; ou is [œu]
          - ee and oo and e and o in a stressed open syllable are the gliding [iə] and [uə]; before r
            (meer, oor, deur) they are the plain long [eː], [oː] and [øː]
          - aa, and a in an open syllable, is the back [ɑː]; short a is [a]
          - short i (dit, is, in) is the central [ə]; ie is [i]; oe is [u]; eu is [øə]
          - ê and ô are the long open [ɛː] and [ɔː]
          - g is voiceless [x]; after r or l before a vowel, inside a root, it is the voiced [ɣ]
            (berge, burger), not across a prefix or compound boundary (vergeet, weergalm)
          - v is [f]; w is [v] except after a consonant in the same onset (kwaad, swaar, twee,
            dwaal), where it is [w]
          - tj and dj are the palatal stop [c], and an n before them is [ɲ] (windjie)
          - sj is [ʃ]; final obstruents are voiceless; r is a tongue-tip trill
          Not modeled: the Western Cape uvular r (the bry), the raised and rounded variants of a
          and e in the north, the lengthening of vowels before r, and the loss of final t after a
          consonant in casual speech (nag for nacht is already the spelling).

Stress falls on the first syllable of the root; the prefixes be-, ge-, ver-, ont-, her- and er- are
unstressed; a polysyllable the rule would stress wrongly takes an entry in
pipeline/weft/data/af_lexicon.yaml (keyed by n), and every polysyllable without one is reported as
syllables-by-rule, as the Dutch module does. An entry may mark a secondary stress with ˌ on the
second element of a compound (ˈeen.ˌsa.me, ˈweer.ˌgalm): that syllable keeps its full vowel, and the
boundary before it stops the root-internal rules (the voicing of g, the w after a consonant).
"""
from __future__ import annotations

import re
import unicodedata as ud
from pathlib import Path

import yaml

VERSION = "0.2"
SHOW_TRANSLIT = True
TRANSLIT_LABEL = "Standard spelling"

LEAD_P = re.compile(r"^([(\[„“‘\"]+)")
TRAIL_P = re.compile(r"((?:[,;:!?)\]”’\"—–]|(?<![0-9])\.)+)$")     # a point before a bracket (binnen.]) and an attached dash (Jan,—) come off whole

SCHEMES = ("standard",)
UNSTRESSED = {"die", "'n", "en", "te", "se", "in", "van", "met", "by", "om", "op", "tot", "as", "of", "dat",
              "wat", "ek", "jy", "hy", "sy", "ons", "my", "jou", "is", "het", "nie", "so", "soos", "aan",
              "uit", "vir", "na", "oor", "ook", "al", "maar", "want", "dan", "elk", "elk'"}
PREFIXES = ("be", "ge", "ver", "ont", "her", "er")
FIXED = {"'n": "ə", "n": "ə", "die": "di", "se": "sə", "te": "tə", "ge": "xə", "ek": "ɛk", "is": "əs", "in": "ən", "dit": "dət",
         "o": "oː", "so": "sɔː",       # the interjection O [oː]; the adverb so with the long open o (the glide [suə] is also heard)
         "'t": "t", "'k": "k", "d'": "d", "t'": "t"}     # the elided function words of older verse ('t, 'k, d'geheim)

_LEX: dict | None = None


def lexicon() -> dict:
    global _LEX
    if _LEX is None:
        p = Path(__file__).parent / "data" / "af_lexicon.yaml"
        _LEX = {ud.normalize("NFC", k): v for k, v in (yaml.safe_load(p.read_text(encoding="utf-8")) or {}).items()} if p.exists() else {}
    return _LEX


def key(word: str) -> str:
    return ud.normalize("NFC", word.replace("’", "'")).lower()


# ---------------------------------------------------------------- spelling -> syllables
VOWEL_G = ["ieu", "eeu", "aai", "ooi", "oei", "aa", "ee", "oo", "uu", "ie", "oe", "eu", "ei", "ui", "ou", "ai", "oi",
           "a", "e", "i", "o", "u", "y", "ê", "ô", "ë", "ï", "é", "è", "û", "î"]
CONS_G = ["sch", "tjie", "djie", "tj", "dj", "sj", "ch", "gh", "ng", "th", "dt", "qu", "b", "c", "d", "f", "g", "h", "j", "k",
          "l", "m", "n", "p", "q", "r", "s", "t", "v", "w", "x", "z", "'"]
ONSETS = {"bl", "br", "dr", "dw", "fl", "fr", "gl", "gr", "kl", "kn", "kr", "kw", "pl", "pr", "sl", "sm", "sn", "sw",
          "tr", "tw", "vl", "vr", "wr", "skr", "spr", "str", "sk", "sp", "st", "sj", "tj", "dj"}


def graphemes(s: str) -> list[tuple[str, str]]:
    out, i = [], 0
    while i < len(s):
        for g in VOWEL_G:
            if s.startswith(g, i):
                out.append((g, "V")); i += len(g); break
        else:
            for g in CONS_G:
                if s.startswith(g, i):
                    if g in ("tjie", "djie"):           # the diminutive: tj + ie
                        out.append((g[:2], "C")); out.append(("ie", "V")); i += 4; break
                    out.append((g, "C")); i += len(g); break
            else:
                if s[i] != "-":                        # a hyphen divides elements; it is not a sound
                    out.append((s[i], "C"))
                i += 1
    return out


def syllabify_rule(word: str) -> list[str]:
    if "-" in word.strip("-"):                 # a hyphenated compound (dof-sware): each element divides on its own
        return [syl for part in word.strip("-").split("-") if part for syl in syllabify_rule(part)]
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
    return sylls


def stress_rule(sylls: list[str], word: str) -> int | None:
    if len(sylls) == 1:
        return None if word in UNSTRESSED else 0
    if sylls[0] in PREFIXES and len(sylls) > 1:
        return 1
    return 0


def lex_entry(word: str) -> tuple[list[str], int | None, dict, bool]:
    e = lexicon().get(key(word))
    over = {}
    if isinstance(e, dict):
        over = {k: v for k, v in e.items() if k in SCHEMES}
        e = e.get("syl")
    if isinstance(e, str):
        sylls = e.replace("-", ".ˌ").split(".")         # a hyphen in the entry divides elements (ˈdof-swa.re)
        st = next((k for k, s in enumerate(sylls) if s.startswith("ˈ")), None)
        sec = {k for k, s in enumerate(sylls) if s.startswith("ˌ")}
        return [s.lstrip("ˈˌ") for s in sylls], st, over, True, sec
    sylls = syllabify_rule(key(word))
    return sylls, stress_rule(sylls, key(word)), over, False, set()


# ---------------------------------------------------------------- syllable -> IPA
FIXED_V = {"aa": "ɑː", "ee": "iə", "oo": "uə", "uu": "y", "ie": "i", "oe": "u", "eu": "øə", "ei": "əi", "ui": "œy",
           "ou": "œu", "ai": "ai", "oi": "oi", "aai": "ɑːi", "ooi": "oːi", "oei": "ui", "eeu": "iu", "ieu": "iu",
           "ê": "ɛː", "ô": "ɔː", "û": "œː", "î": "əː", "ë": "ə", "ï": "i", "é": "iə", "è": "ɛ", "y": "əi"}


def nucleus(v: str, stressed: bool, open_: bool, poly: bool, before_r: bool = False) -> str:
    if before_r and v in ("ee", "oo", "eu"):
        return {"ee": "eː", "oo": "oː", "eu": "øː"}[v]       # meer, oor, deur: plain long vowels before r
    if v in FIXED_V:
        return FIXED_V[v]
    if v == "a":
        return ("ɑː" if stressed or not poly else "a") if open_ else "a"      # majesteit, fondament: a short a before the stress
    if v == "e":
        if not stressed and poly:
            return "ə"
        return ("eː" if before_r else "iə") if open_ else "ɛ"
    if v == "i":
        return ("i" if stressed or not poly else "ə") if open_ else "ə"       # koddige, vinnige: the -ig- syllable is [ə]
    if v == "o":
        return (("oː" if before_r else "uə") if stressed or not poly else "o") if open_ else "ɔ"      # the glide only under stress (bome); kolossaal, monument keep a plain o
    if v == "u":
        return "y" if open_ else "œ"
    return v


def consonant(c: str, coda: bool, prev: str, nxt: str, initial: bool) -> str:
    if c == "c":
        c = "s" if nxt[:1] in ("e", "i", "y") else "k"
    if c == "g":
        if coda:
            return "x"
        return "ɣ" if prev in ("r", "l") and not initial else "x"
    if c == "w":
        return "w" if (initial is False and prev) else "v"     # kwaad, swaar, twee, dwaal: [w] after a consonant in the same onset
    m = {"sch": "sk", "sj": "ʃ", "tj": "c", "dj": "c", "ch": "x", "gh": "ɡ", "ng": "ŋ", "th": "t", "dt": "t", "qu": "kw",
         "v": "f", "x": "ks", "j": "j", "h": "h", "'": "", "z": "z", "q": "k", "y": "j"}
    out = m.get(c, c)
    if coda:
        out = {"b": "p", "d": "t", "v": "f", "z": "s"}.get(out, out)
    return out


def syllable_ipa(syl: str, stressed: bool, poly: bool, initial: bool, prev_coda: str, next_r: bool = False) -> str:
    gs = graphemes(syl)
    vi = next((k for k, (_, t) in enumerate(gs) if t == "V"), None)
    if vi is None:
        return "".join(consonant(g, True, "", "", False) for g, _ in gs)
    onset, v, coda = gs[:vi], gs[vi][0], gs[vi + 1:]
    out = ""
    for k, (g, _) in enumerate(onset):
        # the consonant before this one for the w rule: only within the same onset (kwaad, swaar); a w that
        # begins a morpheme after an s-final syllable (oos.wind) is the ordinary [v]. The g rule (voiced
        # after r or l) looks across the syllable boundary inside a root (ber.ge); word_ipa passes an empty
        # prev_coda at a prefix or compound boundary (ver.geet, weer.galm)
        prev = onset[k - 1][0] if k else ("" if g == "w" else prev_coda)
        nxt = onset[k + 1][0] if k + 1 < len(onset) else v
        c = consonant(g, False, prev, nxt, initial and k == 0)
        if c == "c" and out.endswith("n"):
            out = out[:-1] + "ɲ"
        out += c
    before_r = (coda[0][0] == "r") if coda else next_r
    out += nucleus(v, stressed, not coda, poly, before_r)
    for k, (g, _) in enumerate(coda):
        nx = coda[k + 1][0] if k + 1 < len(coda) else ""
        if g == "n" and nx in ("k", "g"):
            out += "ŋ"; continue
        out += consonant(g, True, "", nx, False)
    return out


def word_ipa(word: str) -> tuple[str, int, bool]:
    k = key(word)
    if k in FIXED:
        return FIXED[k], 1, True
    sylls, st, over, known, sec = lex_entry(word)
    if over.get("standard"):
        ipa = over["standard"]
        return ipa, len(ipa.split(".")), True
    parts = []
    for i, s in enumerate(sylls):
        nxt = sylls[i + 1] if i + 1 < len(sylls) else ""
        # a compound element, a root after a prefix, or a medial prefix after a stem (al.ge.meen); a final -ge is the
        # root's own syllable (ber.ge, din.ge)
        boundary = i in sec or (i > 0 and (sylls[i - 1] in PREFIXES or (s in PREFIXES and i + 1 < len(sylls))))
        prev_coda = "" if boundary or not i else sylls[i - 1][-1:]
        full = i == st or i in sec                                     # primary or secondary stress keeps the full vowel
        ip = syllable_ipa(s, full, len(sylls) > 1, i == 0, prev_coda, nxt.startswith("r"))
        if nxt and s[-1:] == nxt[:1] and s[-1:] not in "aeiouy":
            ip = ip[:-1] if not ip.endswith("ŋ") else ip      # a doubled consonant is one sound
        # a syllable-final n before the palatal of the next syllable (windjie): the n is palatal too;
        # before k or g across the boundary (winkende, dinge) it is the velar nasal
        if nxt and nxt.startswith(("tj", "dj")) and ip.endswith("n"):
            ip = ip[:-1] + "ɲ"
        elif nxt and nxt[:1] in ("k", "g") and not (nxt == "ge" and i + 2 < len(sylls)) and ip.endswith("n"):
            # not across the ge- prefix (on.ge.sien, aan.ge.sweef); a final -ge after n is the root's ng (din.ge, lan.ge)
            ip = ip[:-1] + "ŋ"
        parts.append(("ˈ" if i == st and len(sylls) > 1 else "") + ip)
    return ".".join(parts), len(sylls), known


# ---------------------------------------------------------------- IPA -> respelling
RESPELL = [("ɑːi", "aay"), ("oːi", "ohy"), ("oː", "oh"), ("iə", "ee-uh"), ("uə", "oo-uh"), ("øə", "öö-uh"), ("əi", "uhy"), ("œy", "öy"),
           ("œu", "ow"), ("ui", "ooy"), ("iu", "eew"), ("ai", "ai"), ("oi", "oy"), ("ɑː", "aa"), ("ɛː", "eh"), ("ɔː", "aw"),
           ("œː", "öö"), ("əː", "uhh"), ("a", "ah"), ("ɛ", "e"), ("ə", "uh"), ("i", "ee"), ("ɔ", "o"), ("u", "oo"), ("y", "ü"),
           ("œ", "ö"), ("x", "kh"), ("ɣ", "gh"), ("ʃ", "sh"), ("c", "ty"), ("ɲ", "ny"), ("ŋ", "ng"), ("ɡ", "g"), ("j", "y")]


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
    n = et.get("n")
    if not n:
        fails.append(("standard-spelling-missing", surface))
    else:
        for w in n.split():
            sylls, _, _, known, _ = lex_entry(w)
            if len(sylls) > 1 and not known and not et.get("ipa"):
                fails.append(("syllables-by-rule", w))
    return fields, fails


WANTS_TOKEN = True        # draft passes the edition token: its n and ipa override


def phonemize(word: str, scheme: str = "standard", quantities=None, etok: dict | None = None, **_) -> dict:
    ov = (etok.get("ipa") or {}).get(scheme) if etok and etok.get("n") == word else None
    if ov:
        return {"ipa": ov, "respell": respell(ov), "syllables": len(re.split(r"[. ]", ov))}
    parts, n = [], 0
    for w in word.split():
        ipa, k, _ = word_ipa(w)
        parts.append(ipa); n += k
    ipa = " ".join(parts)
    return {"ipa": ipa, "respell": respell(ipa), "syllables": n}


KEY = {
    "standard": [
        ("", "Standard Afrikaans as the handbooks describe it (le Roux and Pienaar, 1927; de Villiers and Ponelis, 1987), each word said alone."),
        ("CAPS", "the stressed syllable; hyphens divide syllables. Small words (die, 'n, en, van) are unstressed"),
        ("uh", "the reduced vowel (ə): unstressed e, the short i of dit and is, and the article 'n"),
        ("uhy", "y and ei, one sound: uh gliding to ee"),
        ("öy", "ui: a rounded open e gliding to a rounded ee"),
        ("ow", "ou: a rounded open o gliding to oo"),
        ("ee-uh", "ee, and e in a stressed open syllable (lewe): ee gliding to uh; before r (meer) a plain long ay"),
        ("oo-uh", "oo, and o in a stressed open syllable (bome): oo gliding to uh; before r (oor) a plain long oh"),
        ("öö-uh", "eu: a rounded ay gliding to uh"),
        ("aa", "aa, and a in an open syllable: a long back a, as in father"),
        ("ah", "short a, as in father but short"),
        ("eh aw", "ê and ô: long open e and o (sê, môre)"),
        ("ee oo ü ö", "ie as in see; oe as in boot; uu and u in an open syllable: ee with rounded lips; short u: a short rounded vowel"),
        ("kh", "g and ch: the ch of Scottish loch; final g too"),
        ("gh", "g after r or l before a vowel (berge): the same sound voiced"),
        ("ty ny", "tj and dj (the diminutive -tjie): a t made at the palate; n before it is made there too"),
        ("f v w", "v is f; w is a soft v, and w after a consonant (kwaad, swaar, twee) is the English w"),
        ("r", "a trilled r with the tip of the tongue"),
    ],
}
SCHEME_LABELS = {"standard": "Standard Afrikaans (the handbooks of 1927 and later)"}
