"""Old French and Franco-Italian prose: printed spelling -> normalized spelling -> sound.

Built for the Cipangu chapter of Marco Polo's book in the Franco-Italian F text (Paris, BnF fr. 1116,
as printed by the Société de Géographie, 1824). The language of that text is French written by
Italians: its grammar and most of its words are French, its spelling and some of its words are
Italian (qe for que, voz for vos, jens for genz, da for de, cum and con for 'with', coverto). Each
token therefore carries two spellings: t, the word as printed, and n, the same word in the spelling
of central French about 1300 (que, vos, genz), typed by hand. n normalizes letters only, never the
grammar; Italian words with no French counterpart keep their printed form.

Schemes
-------
fr1300   French of about 1300, read in the Paris norm; approximate. This is the language the book is
         written in, and the sound a French-trained reader would have given it. It is not the sound
         of the dictation itself: Marco Polo was Venetian and Rustichello Pisan, and how far their
         reading of this French differed from Paris speech is not recorded. The second scheme
         models that difference.
         Evidence: the standard histories of French sound change (for example Kristoffer Nyrop,
         Grammaire historique de la langue française, vol. 1, 1899; Mildred K. Pope, From Latin to
         Modern French, 1934), which rest on rhymes, spellings and the later grammarians. The scheme
         takes these positions:
         - stress on the last syllable that is not a final e (ə); CAPS in the respelling.
         - the final e (ə) is sounded, and elided before a vowel.
         - s before a consonant is silent, the vowel before it long (isle ˈiː.lə, nostre). Its loss
           is placed in the 12th and 13th centuries; the spelling kept the s for centuries after.
         - a written final consonant is sounded before a pause and before a vowel (final s then as
           z), and dropped before a consonant (s, t, p). The handbooks place the start of this
           pattern in later Old French; its extent by 1300 is the weakest point of the scheme.
         - oi is [wɛ] (the stage between [oj] and later [ɛ] or [wa]); ai and ei are [ɛ]; au and al
           before a consonant are [aw] (still a diphthong); ou is [u]; eu and ue are [ø]; u is [y].
         - ch is [tʃ] and j, g before e or i are [dʒ]. These affricates were simplifying to [ʃ] and
           [ʒ] in Paris during the 13th century; the scheme keeps them, the conservative choice. The
           dental affricate of c before e or i and of z had already become [s].
         - vowels before n or m are nasal, and the n or m is still sounded after them (grant
           ɡrãnt); i and u before n are not yet nasal.
         - r is trilled with the tongue tip.
it1300   The same text read by an Italian reader about 1300, letter by letter with Tuscan values; a
         hypothesis, offered because the book was written down by Italians and copied and read in
         Italy. Rules: every written letter is sounded, final consonants and final e included; c and
         g before e or i are [tʃ] and [dʒ], ch and gh are [k] and [ɡ], q and qu before e or i are
         [k], qu before a or o [kw], gn and ngn [ɲ], j [dʒ], z [ts] (initial z [dz]), s between
         vowels [z], h silent, y [i], ou [u]; vowels are oral, with no nasal vowels; doubled
         consonants are long. Stress stays on the French syllable (the last, or the one before a
         final e, es or the verb ending ent), because Franco-Italian verse follows the French
         syllable count and rhyme on the final stressed syllable. The evidence is the spelling of
         Franco-Italian manuscripts, which writes Italian letter values into French words; no
         grammarian of the period describes such a reading.
fr1400   Paris about 1400, for verse; approximate. Built for Christine de Pizan. It reads the printed
         word itself (no n), from pipeline/weft/data/fro1400_lexicon.yaml. The rules, each with the
         section of Kr. Nyrop, Grammaire historique de la langue française, vol. 1 (3rd ed., 1914),
         that states it, or the page of L. E. Kastner, A History of French Versification (1903):
         - ch is [ʃ] and j, g before e or i are [ʒ]: the affricates of fr1300 lost their first part in
           the 13th century (Nyrop 402, 425).
         - oi is [wɛ], from the end of the 13th century (158); ai is [ɛ], but [e] at the end of a verb,
           ay, sçay, changeray (200); eu and ue are one sound (178), written [ø] here, open or close.
         - au, and al before a consonant, are given as [aw]. Nyrop (241) puts the change to [o] between
           the 13th century and 1500, so 1400 stands in the middle: the least certain vowel here. eau
           is given as [jaw], the Paris form he records in a remark to 239.
         - s before a consonant is silent (462, "tous les dialectes" by the 13th century); the vowel is
           given long (est, a light word, is kept short). The rhyme of terrestre with estre and maistre in the ballade agrees.
         - an and en are one nasal vowel (215); on, ain, ein and ien are nasal, and so is a vowel before
           a doubled m or n and the stressed vowel of plaine, aime (211, 222); in and un are given as
           oral, because their nasal vowels cannot be dated so early (213, 227). The n or m after a nasal
           vowel is still given; its loss is not dated here.
         - a final consonant is sounded at a pause and before a vowel (s then as z), and s, t, p, k and f
           are silent before a consonant (315, with the grammarians of the early 16th century). The t of
           et is never sounded (Kastner 121). Final r is always given.
         - iee after a palatal is [jeə], not the [e.ə] it was becoming (193), because the ballade keeps
           laissiée, siée and esgarée, demourée as two rhymes.
         - the final e is a syllable, also after a vowel (vie, 273); inside a line it is dropped before a
           vowel, even across a comma (282). The short words ne, que, je, se, ce written in full may keep
           it (Kastner 6); a token that drops it says so with `elide`.
         line_metre counts each line and tests its rhyme by these sounds (see below). A written s or x
         in learned words (Christine, tristement, exil, sexe) is given as heard, which is a guess.

Edition token fields (texts/<work>/edition.yaml)
-----------------------------------------------
t      the word as printed, with punctuation attached (ysle,); the punctuation is split off
n      the normalized central-French spelling; the key into pipeline/weft/data/fro_lexicon.yaml
glue   no space follows (the elided d’ l’ qu’ s’)
ipa    {scheme: ipa} override for this occurrence
elide  true: a one-syllable word written in full (ne) that loses its e before a vowel here (fr1400)

Verse (fr1400): a section may carry `metre: {syllables: 10, caesura: 4, rhyme: "ababbcC ...",
endings: {a: -estre}, loose: {<line>: {count: 9, why: ...}}}`. The rhyme letters run over the lines of
the section, a capital marking the refrain; `rhyme: couplets` pairs the lines. line_metre counts the
syllables as the sounds give them, looks for the break after the caesura syllable, and compares rhymes
by sound. What does not fit is a failure unless the line is declared under `loose`, with its reason (`count`, or `rhyme`
with the words to show in place of the rhyme). Where every stanza takes new rhymes, `stanza: 8` keeps the letters to
the stanza, and `endings` is a list, one for each stanza.

The edition may also carry `ocr_verify`: the printed source exists openly only as a scan with an
uncorrected OCR text, so `line_checks` checks each line against that OCR text after applying a
declared list of corrections, each one a reading of the scan (see the edition file).
"""
from __future__ import annotations

import re
import unicodedata as ud
from pathlib import Path

import yaml

VERSION = "0.1"
SHOW_TRANSLIT = True
TRANSLIT_LABEL = "Central French spelling"

_LEX: dict | None = None
_LEX14: dict | None = None
_OCR: dict = {}

LEAD_P = re.compile(r"^([(\[«“]+)")
TRAIL_P = re.compile(r"([,.;:!?)\]»”]+)$")
VOWELS = set("aeiouyɑɛɔøœəɥ")


def lexicon() -> dict:
    global _LEX
    if _LEX is None:
        p = Path(__file__).parent / "data" / "fro_lexicon.yaml"
        _LEX = {ud.normalize("NFC", k): v for k, v in (yaml.safe_load(p.read_text(encoding="utf-8")) or {}).items()}
    return _LEX


def key(word: str) -> str:
    return ud.normalize("NFC", word.replace("'", "’"))


def entry(word: str) -> dict | None:
    lx = lexicon()
    k = key(word)
    return lx.get(k) or lx.get(k.lower())


def lexicon1400() -> dict:
    global _LEX14
    if _LEX14 is None:
        p = Path(__file__).parent / "data" / "fro1400_lexicon.yaml"
        _LEX14 = {ud.normalize("NFC", k): v for k, v in (yaml.safe_load(p.read_text(encoding="utf-8")) or {}).items()}
    return _LEX14


def base1400(printed: str) -> str | None:
    """The sound of a printed word alone, about 1400: brackets and case set aside."""
    return lexicon1400().get(key(_strip(printed)[0]).strip("[]").lower())


def base_ipa(word: str, scheme: str = "fr1300") -> str | None:
    e = entry(word)
    return e.get(scheme) if e else None


def _first(ipa: str | None) -> str:
    s = ud.normalize("NFD", (ipa or "").lstrip("ˈ"))
    return s[:1]


def begins_with_vowel(ipa: str | None) -> bool:
    return _first(ipa) in VOWELS


# ---------------------------------------------------------------- IPA -> respelling
NASAL = {"a": "ahⁿ", "ɛ": "ehⁿ", "e": "ehⁿ", "o": "ohⁿ", "ɔ": "ohⁿ"}
LONG = {"a": "aa", "e": "ayy", "ɛ": "ehh", "i": "eee", "o": "ohh", "ɔ": "ohh", "y": "üü", "u": "ooo"}
MULTI = [("tʃ", "ch"), ("dʒ", "j"), ("ts", "ts"), ("dz", "dz"), ("aw", "ow"), ("ɛj", "ay"), ("ej", "ay"),
         ("oj", "oy"), ("aj", "ai"), ("ɛw", "ehw"), ("ew", "ehw")]
PLAIN = {"a": "a", "e": "ay", "ɛ": "eh", "i": "ee", "o": "oh", "ɔ": "o", "u": "oo", "y": "ü", "ø": "ö",
         "ə": "uh", "ʃ": "sh", "ʒ": "zh", "ɲ": "ny", "ʎ": "ly", "j": "y", "w": "w", "ɥ": "ü", "ɡ": "g",
         "r": "r", "‿": "‿"}


def _respell_syl(s: str) -> str:
    out, i = [], 0
    while i < len(s):
        nxt = s[i + 1] if i + 1 < len(s) else ""
        if nxt == "̃":
            out.append(NASAL.get(s[i], s[i]))
            i += 2
            continue
        if nxt == "ː":
            out.append(LONG.get(s[i], s[i] * 2))
            i += 2
            continue
        hit = next(((a, b) for a, b in MULTI if s.startswith(a, i)), None)
        if hit:
            out.append(hit[1])
            i += len(hit[0])
            continue
        out.append(PLAIN.get(s[i], s[i]))
        i += 1
    return "".join(out)


def respell(ipa: str) -> str:
    """Syllables joined by hyphens; the stressed syllable (ˈ) in capitals."""
    s = ud.normalize("NFD", ipa)
    parts = []
    for syl in s.split("."):
        stressed = syl.startswith("ˈ")
        r = _respell_syl(syl.lstrip("ˈ"))
        parts.append(r.upper() if stressed else r)
    return ud.normalize("NFC", "-".join(parts))


# ---------------------------------------------------------------- Italian reading of the spelling
_IV = {"a": "a", "à": "a", "á": "a", "e": "e", "é": "e", "è": "e", "ê": "e", "i": "i", "ï": "i", "í": "i",
       "o": "o", "ó": "o", "ò": "o", "u": "u", "ú": "u", "y": "i"}
FRONTL = set("eéèêiïíy")
IT_FINAL_STRESS = {"avent"}          # Franco-Italian avent = French avint, a preterite stressed on the end


def _it_phones(w: str) -> list[list]:
    """Letters -> [phone, kind, flags]; kind 'V' vowel, 'C' consonant."""
    out: list[list] = []
    i = 0
    while i < len(w):
        c = w[i]
        nx = w[i + 1] if i + 1 < len(w) else ""
        prev_v = bool(out) and out[-1][1] == "V"
        if w.startswith("ngn", i):
            out.append(["ɲ", "C", ""]); i += 3; continue
        if w.startswith("gn", i):
            out.append(["ɲ", "C", ""]); i += 2; continue
        if w.startswith("ch", i):
            out.append(["k", "C", ""]); i += 2; continue
        if w.startswith("gh", i):
            out.append(["ɡ", "C", ""]); i += 2; continue
        if w.startswith("qu", i):
            after = w[i + 2] if i + 2 < len(w) else ""
            out.append(["k", "C", ""])
            if after and after not in FRONTL:
                out.append(["w", "C", "glide"])
            i += 2; continue
        if c in "cg":
            if nx in FRONTL:
                out.append(["tʃ" if c == "c" else "dʒ", "C", "pal"])
                # Italian spelling: i after a palatal c or g and before a vowel only marks the palatal
                if nx == "i" and i + 2 < len(w) and w[i + 2] in _IV:
                    i += 1
            else:
                out.append(["k" if c == "c" else "ɡ", "C", ""])
            i += 1; continue
        if c == "ç":
            out.append(["ts", "C", ""]); i += 1; continue
        if c == "q":
            out.append(["k", "C", ""]); i += 1; continue
        if c == "j":
            out.append(["dʒ", "C", ""]); i += 1; continue
        if c == "h":
            i += 1; continue
        if c == "x":
            out.append(["k", "C", ""]); out.append(["s", "C", ""]); i += 1; continue
        if c == "z":
            out.append(["dz" if i == 0 else "ts", "C", ""]); i += 1; continue
        if c == "s":
            if prev_v and nx in _IV and nx != "s":
                out.append(["z", "C", ""])
            else:
                out.append(["s", "C", ""])
            i += 1; continue
        if c == "i" and prev_v and (w.startswith("gn", i + 1) or w.startswith("ngn", i + 1)):
            i += 1; continue                     # ei before gn spells the palatal n (seingnor)
        if w.startswith("ou", i):
            out.append(["u", "V", ""]); i += 2; continue
        if c in _IV:
            flags = ("hiatus" if c == "ï" else "") + (" acute" if c == "é" else "")
            out.append([_IV[c], "V", flags]); i += 1; continue
        if c.isalpha():
            out.append([c if c != "g" else "ɡ", "C", ""])
        i += 1
    return out


def _it_glides(ph: list[list]) -> list[list]:
    """i or u before a vowel becomes a glide (onset); i or u after a vowel closes the syllable."""
    out = [p[:] for p in ph]
    n = len(out)
    for k, p in enumerate(out):
        if p[1] != "V" or "hiatus" in p[2]:
            continue
        nxt = out[k + 1] if k + 1 < n else None
        prv = out[k - 1] if k > 0 else None
        if p[0] in "iu" and nxt and nxt[1] == "V" and "hiatus" not in nxt[2]:
            rest = "".join(q[0] for q in out[k + 1:])
            # final -ie, -ies after a consonant (envie, seignorie): two syllables, unless the e is
            # accented (sachiés)
            final_hiatus = (p[0] == "i" and rest in ("e", "es") and "acute" not in nxt[2]
                            and prv is not None and prv[1] == "C")
            if not final_hiatus:
                p[0], p[1], p[2] = ("j" if p[0] == "i" else "w"), "C", "glide"
                continue
        if p[0] in "iu" and prv and prv[1] == "V" and prv[0] not in "iu" and "hiatus" not in p[2]:
            p[0], p[1], p[2] = ("j" if p[0] == "i" else "w"), "OFF", "glide"
    return out


def it_ipa(printed: str) -> str:
    w = ud.normalize("NFC", printed).lower().replace("’", "").replace("'", "")
    ph = _it_glides(_it_phones(w))
    # syllables: each vowel is a nucleus; an offglide stays with its vowel; consonants between
    # nuclei: one goes to the next syllable, stop or f plus r or l go together, otherwise split
    nuclei = [k for k, p in enumerate(ph) if p[1] == "V"]
    if not nuclei:
        return "".join(p[0] for p in ph)
    bounds = []
    for a, b in zip(nuclei, nuclei[1:]):
        k = a + 1
        while k < b and ph[k][1] == "OFF":
            k += 1
        cons = list(range(k, b))
        if not cons:
            bounds.append(b)
        elif len(cons) == 1:
            bounds.append(cons[0])
        else:
            # a consonant plus a glide (kj, dj) and a stop or f plus r or l begin the next syllable
            together = (ph[cons[-1]][2] == "glide"
                        or (ph[cons[-1]][0] in "rl" and ph[cons[-2]][0] in "pbtdkɡfv"))
            bounds.append(cons[-2] if together else cons[-1])
    syls, start = [], 0
    for b in bounds + [len(ph)]:
        seg = ph[start:b]
        closed = bool(seg) and seg[-1][1] in ("C", "OFF") and seg[-1][2] != "glide"
        # Tuscan e is open in a closed syllable, close in an open one
        syls.append("".join(("ɛ" if closed and q[0] == "e" and q[1] == "V" else q[0]) for q in seg))
        start = b
    nsyl = len(syls)
    if nsyl == 1:
        return syls[0]
    last_v = ph[nuclei[-1]]
    tail = "".join(p[0] for p in ph[nuclei[-1]:])
    stress = nsyl - 1
    if w in IT_FINAL_STRESS or "acute" in last_v[2]:
        stress = nsyl - 1
    elif tail in ("e", "es", "o") or (tail == "ent" and nsyl >= 2):
        stress = nsyl - 2
    syls[stress] = "ˈ" + syls[stress]
    return ".".join(syls)


# ---------------------------------------------------------------- context
def _flat(group: dict) -> list[dict]:
    return [t for ln in group.get("lines", []) if not isinstance(ln, str) for t in ln["tokens"]]


def _strip(word: str) -> tuple[str, str | None, str | None]:
    lead = trail = None
    ml = LEAD_P.search(word)
    if ml:
        lead, word = ml.group(1), word[ml.end():]
    mt = TRAIL_P.search(word)
    if mt:
        trail, word = mt.group(1), word[:mt.start()]
    return word, lead, trail


def token_fields(surface: str, et: dict, group: dict) -> tuple[dict, list[tuple[str, str]]]:
    """Split punctuation off the printed word, check the lexicon, and hold the token's context
    (next word, pause, printed form) for phonemize, which draft calls next for this token."""
    fields: dict = {}
    fails: list[tuple[str, str]] = []
    word, lead, trail = _strip(surface)
    if lead:
        fields["lead"] = lead
    if trail:
        fields["punct"] = trail
    if word != surface:
        fields["surface"] = word
    n = et.get("n")
    if not n:
        # a word without n is read as printed, about 1400 (fr1400); a printed gap (…) has no sound
        if base1400(surface) is None and not et.get("ipa") and word != "…":
            fails.append(("normalized-spelling-missing", surface))
    elif entry(n) is None and not et.get("ipa"):
        fails.append(("lexicon-missing", n))
    return fields, fails


def context(surface: str, et: dict, group: dict) -> dict:
    """The token's context for its sound (next word, pause, printed form), from the edition token and its
    group, which draft passes to phonemize (pin 201: no module-global hand-off)."""
    word, lead, trail = _strip(surface)
    toks = _flat(group)
    k = next((i for i, t in enumerate(toks) if t is et), None)
    nxt = toks[k + 1] if k is not None and k + 1 < len(toks) else None
    pause = bool(trail) or nxt is None or bool(nxt and LEAD_P.search(nxt["t"]))
    return {"n": et.get("n"), "next": (nxt or {}).get("n"), "pause": pause, "printed": word,
            "ipa": et.get("ipa") or {}, "glue": bool(et.get("glue"))}


def in_context(word: str, scheme: str, ctx: dict | None = None) -> str:
    ctx = ctx if ctx and ctx.get("n") == word else {}
    over = (ctx.get("ipa") or {}).get(scheme)
    if over:
        return over
    if scheme == "it1300":
        return it_ipa(ctx.get("printed") or word)
    ipa = base_ipa(word, scheme)
    if ipa is None:
        return "?"
    if not ctx or ctx.get("pause") or ctx.get("glue"):
        return ipa
    nxt = base_ipa(ctx.get("next") or "", scheme)
    if nxt is None:
        return ipa
    if begins_with_vowel(nxt):
        if ipa.endswith("ə") and "." in ipa:
            head, last = ipa[:-1].rsplit(".", 1)
            return head + last + "‿"
        if ipa.endswith("ə"):
            return ipa[:-1] + "‿"
        if ipa.endswith("s"):
            return ipa[:-1] + "z‿"
        if not ipa[-1] in VOWELS and ipa[-1] not in "̃ː":
            return ipa + "‿"
        return ipa
    # before a consonant: a final s, t or p falls silent
    if ipa[-1] in "stp" and len(ipa) > 1:
        return ipa[:-1]
    return ipa


def _line_of(group: dict, etok: dict) -> list[dict]:
    return next((ln["tokens"] for ln in group.get("lines", []) if not isinstance(ln, str)
                 and any(t is etok for t in ln["tokens"])), [etok])


def line1400(toks: list[dict]) -> list[str]:
    """The sounds of one line of verse about 1400, word by word, each beside the next. The end of the line
    is a pause; so is a punctuation mark, for consonants, though not for a final e before a vowel."""
    base = [(t.get("ipa") or {}).get("fr1400") or base1400(t["t"]) for t in toks]
    out = []
    for i, (t, ipa) in enumerate(zip(toks, base)):
        if ipa is None:
            out.append("…" if _strip(t["t"])[0] == "…" else "?")
            continue
        nxt = base[i + 1] if i + 1 < len(toks) else None
        if t.get("glue") and not any(c in VOWELS for c in ipa):         # l’, qu’, s’: part of the next word
            out.append(ipa)
            continue
        vowel = nxt is not None and (begins_with_vowel(nxt) or nxt.startswith("j"))
        if vowel and ipa.endswith("ə") and ("." in ipa or t.get("elide")):
            out.append("".join(ipa[:-1].rsplit(".", 1)) + "‿")
        elif nxt is None or _strip(t["t"])[2] or LEAD_P.search(toks[i + 1]["t"]):
            out.append(ipa)
        elif vowel:
            last = ud.normalize("NFD", ipa)[-1]
            out.append(ipa if last in VOWELS or last in "̃ː" else
                       ipa[:-1] + {"s": "z", "f": "v"}.get(ipa[-1], ipa[-1]) + "‿")
        else:
            out.append(ipa[:-1] if ipa[-1] in "stpkf" and len(ipa) > 1 else ipa)
    return out


def syllables(ipa: str) -> int:
    if ipa in ("?", ""):
        return 0
    parts = [p for p in ipa.replace("‿", "").split(".")
             if any(ch in VOWELS for ch in ud.normalize("NFD", p))]
    return len(parts)


WANTS_TOKEN = True        # draft passes the edition token, its group and its printed surface (pin 201)


def phonemize(word: str, scheme: str = "fr1300", quantities=None, etok: dict | None = None, group: dict | None = None,
              surface: str | None = None, **_) -> dict:
    """`word` is the token's normalized spelling (n); the Italian reading uses the printed form, and so does
    the reading of about 1400, which goes by the whole line."""
    if scheme == "fr1400":
        toks = _line_of(group or {}, etok) if etok is not None else [{"t": surface or word}]
        k = next((i for i, t in enumerate(toks) if t is etok), 0)
        ipa = line1400(toks)[k]
        return {"ipa": ipa, "respell": respell(ipa) if ipa not in "?…" else ipa, "syllables": syllables(ipa)}
    ctx = context(surface if surface is not None else word, etok, group or {}) if etok is not None else None
    ipa = in_context(word, scheme, ctx)
    return {"ipa": ipa, "respell": respell(ipa) if ipa != "?" else "?", "syllables": syllables(ipa)}


# ---------------------------------------------------------------- verse (fr1400)
def _rime(ipa: str) -> str:
    """From the stressed vowel to the end, with a glide j before it (-iée is not -ée): the rhyme, by sound."""
    s = ud.normalize("NFD", ipa.replace("‿", ""))
    s = s[s.index("ˈ") + 1:] if "ˈ" in s else s
    k = next((i for i, c in enumerate(s) if c in VOWELS and c not in "ɥ"), 0)
    k -= s[:k].endswith("j")
    return s[k:].replace(".", "")


def scan1400(etoks: list[dict]) -> tuple[int, set[int], str]:
    """(syllables without a final weak one, the counts at which a word ends, the rhyme by sound)."""
    said = line1400(etoks)
    count, ends = 0, set()
    for t, ipa in zip(etoks, said):
        count += syllables(ipa)
        if not t.get("glue"):
            ends.add(count)
    last = said[-1]
    if "." in last and "ə" in last.rsplit(".", 1)[1]:
        count -= 1
    return count, ends, _rime(last)


def line_metre(etoks: list[dict], edition: dict):
    sec = next((g for g in edition.get("sections") or [] if g.get("metre")
                and any(not isinstance(ln, str) and ln["tokens"] is etoks for ln in g["lines"])), None)
    if sec is None:
        return None, []
    spec, first = sec["metre"], int(sec.get("first") or 1)
    lines = [ln["tokens"] for ln in sec["lines"]]
    i = next(k for k, toks in enumerate(lines) if toks is etoks)
    loose = (spec.get("loose") or {}).get(first + i) or {}
    count, ends, rime = scan1400(etoks)
    want, fails = spec["syllables"], []
    if count != loose.get("count", want):
        fails.append(("verse-syllable-count", f"{count}, not {want}"))
    out = f"{count} syllables" + (f" (the others have {want})" if count != want else "")
    cut = spec.get("caesura")
    if cut and count == want:
        if cut in ends:
            out += f", {cut} + {want - cut}"
        elif not loose.get("caesura"):
            fails.append(("verse-no-caesura", f"no word ends on syllable {cut}"))
    if spec.get("rhyme") == "couplets":
        j = i + 1 if i % 2 == 0 else i - 1
        out += f" · rhymes with line {first + j}"
        pairs = [(j, True)]
    else:
        letters = spec["rhyme"].replace(" ", "")
        if len(letters) != len(lines):
            fails.append(("verse-rhyme-scheme-length", f"{len(letters)} letters, {len(lines)} lines"))
        me = letters[i]
        size = spec.get("stanza") or len(letters)     # a poem that takes new rhymes in every stanza names its length
        ends_as = spec.get("endings") or {}
        ends_as = (ends_as[i // size] if isinstance(ends_as, list) else ends_as).get(me.lower())
        out += (" · refrain" if me.isupper() else "") + (
            f" · {loose['rhyme']}" if loose.get("rhyme") else f" · rhyme {me.lower()}" + (f" ({ends_as})" if ends_as else ""))
        pairs = [(j, letters[j].lower() == me.lower()) for j in range(min(len(lines), len(letters)))
                 if j != i and j // size == i // size]
        if me.isupper():
            strip = lambda toks: [key(_strip(t["t"])[0]).lower() for t in toks]
            if any(strip(lines[j]) != strip(etoks) for j in range(len(letters)) if letters[j] == me):
                fails.append(("verse-refrain-differs", " ".join(strip(etoks))))
    for j, same in pairs:
        other = scan1400(lines[j])[2]
        if (other == rime) != same and not loose.get("rhyme") and not ((spec.get("loose") or {}).get(first + j) or {}).get("rhyme"):
            fails.append(("verse-rhyme", f"-{rime} with line {first + j} -{other}"))
            break
    return out, fails


# added to the page data only where a line has a meter, so a prose work does not name it
VERSE_LAYER = {"src": f"weft.oldfrench {VERSION}: syllables and rhyme counted from the sounds of about 1400"}


# ---------------------------------------------------------------- sensors
def _norm_text(s: str) -> str:
    s = ud.normalize("NFC", s).replace("’", "'")
    s = " ".join(s.split())
    return re.sub(r"\s+([,.;:?!])", r"\1", s)


def _ocr_region(spec: dict) -> tuple[str | None, list[str]]:
    """The OCR text between the start and end markers, with line-end hyphens joined, page headers
    stripped and the declared corrections applied (whole words). Returns the text and any
    correction that matched nothing (a sensor: the OCR changed, or the correction is wrong)."""
    path = Path(__file__).resolve().parents[2] / spec["file"]
    if str(path) in _OCR:
        return _OCR[str(path)]
    if not path.exists():
        _OCR[str(path)] = (None, [])
        return _OCR[str(path)]
    raw = ud.normalize("NFC", path.read_text(encoding="utf-8"))
    a = raw.find(spec["start"])
    b = raw.find(spec["end"], a + 1) if a >= 0 else -1
    reg = raw[a:b] if a >= 0 and b > a else ""
    for pat in spec.get("strip") or []:
        reg = re.sub(pat, "\n", reg)
    reg = re.sub(r"-\s*\n\s*", "", reg)
    reg = _norm_text(reg)
    unused = []
    for c in spec.get("corrections") or []:
        pat = r"(?<![\w'])" + re.escape(_norm_text(c["ocr"])) + r"(?![\w])"
        reg, k = re.subn(pat, _norm_text(c["print"]).replace("\\", "\\\\"), reg)
        if k == 0:
            unused.append(c["ocr"])
    _OCR[str(path)] = (reg, unused)
    return _OCR[str(path)]


_REPORTED: set = set()


def line_checks(text: str, etoks: list[dict], edition: dict) -> list[tuple[str, str]]:
    """Sensors: elisions are glued; and, where the edition declares ocr_verify, the line appears
    verbatim in the corrected OCR text of its printed source."""
    out = []
    for t in etoks:
        el = t["t"].rstrip("]").endswith(("’", "'"))
        if el and not t.get("glue"):
            out.append(("elision-not-glued", t["t"]))
        if t.get("glue") and not el and not any(b is t and a["t"].startswith("-") for b, a in zip(etoks, etoks[1:])):
            out.append(("glue-without-elision", t["t"]))
    spec = edition.get("ocr_verify")
    if spec:
        reg, unused = _ocr_region(spec)
        if reg is None:
            if "missing" not in _REPORTED:
                _REPORTED.add("missing")
                out.append(("ocr-source-missing", spec["file"]))
        else:
            for u in unused:
                if u not in _REPORTED:
                    _REPORTED.add(u)
                    out.append(("ocr-correction-unused", u))
            if _norm_text(text) not in reg:
                out.append(("edition-not-in-source", _norm_text(text)[:40]))
    return out


KEY = {
    "fr1400": [
        ("", "Paris about 1400, as the verse may have been read aloud; approximate. Rebuilt from the history of French sounds and checked against the count of syllables and the rhymes."),
        ("", "Hyphens divide syllables; CAPS mark the stressed syllable of a word of two or more syllables, the last one that is not a final uh."),
        ("uh", "the final e (ə): a light syllable of its own, dropped before a vowel. At the end of a line it is sounded and not counted"),
        ("‿", "linked to the next word: a final consonant sounded before a vowel (s then as z), or a final uh dropped before one"),
        ("", "a final s, t, p, c or f is silent before a word beginning with a consonant, and sounded at a pause and at the end of a line"),
        ("ahⁿn ohⁿn ehⁿn", "nasal vowels (an and en alike), with the n or m still sounded after them; in and un are not yet nasal"),
        ("weh", "oi, as in moy (mweh) and voise (VWEH-zuh)"),
        ("ow", "au: a diphthong, as in cow (autre). It was on its way to oh, and may already have been there"),
        ("sh zh", "ch as in ship; j and soft g as in measure"),
        ("ü", "French u: say ee with rounded lips (suy, süee)"),
        ("ö", "eu and ue (cuer, dueil): say ay with rounded lips"),
        ("aa ehh ooo", "long vowels, left where an s before a consonant fell silent (estre, EHH-truh)"),
        ("ly ny", "the palatal l of vueil and the palatal n of compaignon"),
        ("r", "a trilled r with the tip of the tongue"),
    ],
    "fr1300": [
        ("", "French of about 1300 in the Paris norm, as a French-trained reader would have said this text; approximate. The book was dictated and written down by Italians, whose own reading is modeled in the second scheme."),
        ("", "Hyphens divide syllables; CAPS mark the stressed syllable of a word of two or more syllables, the last one that is not a final uh."),
        ("uh", "the final e (ə), still sounded; dropped before a vowel"),
        ("‿", "linked to the next word: a final consonant sounded before a vowel (s then as z), or a final uh dropped before one"),
        ("", "a final s, t or p is silent before a word beginning with a consonant, and sounded at a pause"),
        ("ahⁿn ohⁿn ehⁿn", "nasal vowels, with the n or m still sounded after them"),
        ("weh", "oi, as in voirement (vweh-ruh-MAHⁿNT) and avoit"),
        ("ow", "au and al before a consonant: a diphthong, as in cow (autre, chevaus)"),
        ("ch j", "the affricates of church and judge: ch in chastiaus, j and g in je, genz"),
        ("ü", "French u: say ee with rounded lips"),
        ("ö", "eu and ue (deus, truevent): say ay with rounded lips"),
        ("aa ayy ehh eee ohh", "long vowels, left where an s before a consonant fell silent (isle, EEE-luh; nostre)"),
        ("ly ny", "the palatal l of merveille and the palatal n of seignor"),
        ("r", "a trilled r with the tip of the tongue"),
    ],
    "it1300": [
        ("", "The printed spelling read by an Italian reader about 1300, every letter with its Tuscan value; a hypothesis, approximate. Stress stays on the French syllable."),
        ("", "Hyphens divide syllables; CAPS mark the stressed syllable."),
        ("", "every written letter is sounded: final consonants, final e (as ay), and doubled consonants as long ones; there are no nasal vowels"),
        ("ch j", "c and g before e or i (Cypungu, CHEE-; jens, JENS); j is always j"),
        ("k", "ch and q (ch'à, qe): as in Italian che"),
        ("ts dz", "z: ts inside and at the end of a word (voz, VOTS), dz at the start (Zaiton)"),
        ("ny", "gn and ngn (seingnor), as in canyon"),
        ("ay ee oh oo", "the vowels e, i, o, u; y is ee; ou is oo"),
    ],
}
SCHEME_LABELS = {"fr1400": "Paris about 1400 (approximate)",
                 "fr1300": "French about 1300 (approximate)",
                 "it1300": "Read by an Italian about 1300 (hypothesis)"}
