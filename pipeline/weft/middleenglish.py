"""Middle English sound layer (weft.middleenglish): Chaucer's London English, about 1390, and Norfolk English of 1477.

Scope. Thirteen works use the first scheme so far: the General Prologue, the Knight's Tale, the Miller's, the Reeve's and the Cook's
Prologues and Tales, the Wife of Bath's Prologue and Tale,
the Pardoner's Prologue and Tale, the Nun's Priest's Prologue and Tale, the Franklin's Prologue and Tale, the Merchant's Prologue, Tale and Epilogue, the Clerk's Prologue and Tale, the Friar's Prologue and Tale, and the Summoner's Prologue and Tale of the Canterbury Tales, in Skeat's text. That scheme, `london-1390`, is the pronunciation scholars reconstruct for educated London
speech in Chaucer's last years, before the Great Vowel Shift. It is approximate. What it assumes:

- Long vowels keep their older, continental values: the i of ryde is [iː] (as in machine), the ou
  of hous is [uː] (as in goose), the a of name is [aː], and the two long e's and two long o's are
  kept apart (close [eː] in swete, open [ɛː] in heeth; close [oː] in rote, open [ɔː] in goon).
  Which long e or o a word has is not shown by the spelling; the lexicon decides each word from
  its Old English or French source and from Chaucer's rhymes. This is the least certain part.
- Consonants are all sounded: the k of knight, the w of write, the l of folk, the gh of night
  ([ç] after a front vowel, [x] after a back one), r wherever written.
- Words from French keep French stress where the verse wants it (licóur, vertú, natúre); the
  lexicon records the stress used in the line the word first appears in. Some of these words could
  be stressed either way, and the verse sometimes wants the other one.
- Final -e. An unstressed final -e is a spoken syllable [ə], except that it is dropped before a
  word that begins with a vowel or with a weak h (he, his, him, hem, hir, hath, have, how and the
  like, and French words in h-). At the end of a line it is sounded. This is the usual working
  rule, after Skeat; it is a rule of thumb, and where the count of the line shows that Chaucer did
  not follow it the edition marks the word (see `e` below).
- Each word is otherwise phonemized alone. The running-together of words (th'encrees, many a as two
  syllables) is shown only in the meter count.

The lexicon (pipeline/weft/data/enm_lexicon.yaml) maps each spelling, lower case, to its sound in
IPA: syllables separated by `.`, the stressed syllable of a longer word opened with `ˈ`, and a
final -e that the rule above may drop written `(ə)` after the consonant it follows, as in
`ˈsoːt(ə)`: sounded, that is soː.tə, and dropped, soːt. A final -e that is always
sounded is written plain `ə`; one that is never sounded is left out. A word missing from the
lexicon is read letter by letter with short vowels and reported as pron-not-in-lexicon.

The second scheme, `norfolk-1477`, is for the letters of Margery Brews and those around them
(paston-margery-brews). It is a short list of changes made to the same lexicon, not a second lexicon:
the spellings of those letters are entered in the notation above, with the sound the word had for
Chaucer (they end `# 1477`), and `later` carries each one forward some eighty years. The rules and
their grounds, most of them from H. C. Wyld, A History of Modern Colloquial English (1920), who read
the letters of Margery's mother-in-law, Margaret Paston, also of Norfolk:

- Final -e is never sounded (lost from ordinary speech by Chaucer's time; these letters add it and
  leave it off without a rule: welefar beside welefare, wold beside wolde).
- Close long e is [iː] and close long o is [uː], as today: Margaret writes agryed, symed, wypyng, and
  must, Munday (Wyld p. 67).
- Old long i is a glide [ei] and old long u a glide [ou]. For i Wyld has Margaret's abeyd 'bide'
  (p. 223). For u the spellings are few (abaught, faunde in the Paston Letters, which he takes from
  Zachrisson, p. 230) and he is careful with them, but he argues that u must have begun to move once
  long o took its place, and that some speakers may already have had [au] (p. 231). [ou] is the
  earlier stage, and the least certain rule here.
- gh is silent before t, and -ight has the vowel of ryde: Margaret writes wright 'write', kawt
  'caught' (p. 305).
- Long a has moved forward to [æː], the first stage Wyld gives (pp. 194-195, with teke 'take' and
  feder 'father' from the Paston Letters). He thinks it had gone further by 1477; other accounts put
  the change later, so the first stage is a middle course.
- Open long e and o and the diphthongs stay as they were.
- A doubled consonant is taken to show a short vowel (grette), as Wyld takes it (p. 67), and the spelled
  vowel of mech, kit and tryst is kept.
- The endings -yd, -yth, -ys are said with i where they are so spelled. wh keeps its breath where the
  scribe writes wh.

Edition token fields:
  m   the number of syllables the word counts for in this line, where that differs from the word said
      alone: 1 on many in "many a" (the y glides into the next vowel), 0 on the in "the offring"
  weak   true on a line's last word when that word is the weak syllable after the rhyme's stress
      (noon is, rhyming with nones)
  extra  true on the first word of a line that runs over the measure as Chaucer wrote it, so the
      count is reported and not flagged
  n   the word to pronounce, where the printed token is an abbreviation or a numeral; or the sound
      itself between slashes (n: "/ˈrɔːt(ə)/"), for a spelling that is two words (rote the root,
      rote the fiddle) of which the lexicon holds the commoner
  e   "+" keeps an optional final -e that the rule would drop; "-" drops one the rule would keep
  m   the token's metrical syllables, a number, where the verse slurs a word (evere as two,
      many a as two) in a way the sound row does not show

Verse meter (`line_metre`, when the edition says `metre: {name: pentameter}`): the syllables of the
line with the final -e rule applied. Chaucer's line has ten, or eleven when it ends on an unstressed
syllable; a line of nine that lacks its first unstressed syllable ("headless") is his too. A line
outside nine to eleven is reported as metre-syllable-count.
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import yaml

VERSION = "0.1"
WANTS_TOKEN = True                     # phonemize reads the next word of the line (final -e)

LEXICON_PATH = Path(__file__).parent / "data" / "enm_lexicon.yaml"
_LEX: dict | None = None


def lexicon() -> dict:
    global _LEX
    if _LEX is None:
        _LEX = yaml.safe_load(LEXICON_PATH.read_text(encoding="utf-8")) or {} if LEXICON_PATH.exists() else {}
    return _LEX


PUNCT_TRAIL = re.compile(r"([,.;:!?)\"'’”—]+)$")
PUNCT_LEAD = re.compile(r"^([(\"'‘“]+)")
OPT = "(ə)"
VOWEL_LETTERS = set("aeiouyë")
# h is weak (and a final -e before it is dropped) in the unstressed pronouns and forms of have, in
# how and here, and in French words whose h was silent
WEAK_H = {"he", "his", "him", "hem", "hir", "hire", "hirs", "hise", "hit", "hath", "han", "have", "hadde",
          "had", "haddest", "hast", "how", "heer", "here", "her",
          "honour", "honoure", "honoured", "honest", "honeste", "humble", "humblesse", "habit", "heritage",
          "host", "hoste", "hostelrye", "hostiler", "hostileer", "houre", "hour", "humour", "harlot", "haunt",
          "herberwe", "habergeoun", "haberdassher", "hardily"}

# IPA units, longest first, and how each is respelled
UNITS = [("ei", "ey"), ("ou", "oh"), ("æː", "ae"),     # norfolk-1477 only
         ("tʃ", "ch"), ("dʒ", "j"), ("aː", "aa"), ("ɛː", "eh"), ("eː", "ay"), ("iː", "ee"), ("ɔː", "aw"),
         ("oː", "oh"), ("uː", "oo"), ("ai", "ai"), ("au", "ow"), ("ɔu", "ou"), ("ɛu", "eu"), ("iu", "ew"),
         ("ɔi", "oy"), ("ui", "ooy"),
         ("a", "a"), ("ɛ", "e"), ("i", "i"), ("ɔ", "o"), ("u", "u"), ("ə", "uh"),
         ("p", "p"), ("b", "b"), ("t", "t"), ("d", "d"), ("k", "k"), ("g", "g"), ("ɡ", "g"), ("f", "f"), ("v", "v"),
         ("θ", "th"), ("ð", "dh"), ("s", "s"), ("z", "z"), ("ʃ", "sh"), ("ʒ", "zh"), ("h", "h"), ("x", "kh"), ("ç", "kh"),
         ("m", "m"), ("n", "n"), ("ŋ", "ng"), ("l", "l"), ("r", "r"), ("w", "w"), ("ʍ", "hw"), ("j", "y")]
VOWEL_UNITS = {u for u, _ in UNITS[:3] + UNITS[5:25]}
_UNIT_RE = re.compile("|".join(re.escape(u) for u, _ in UNITS))
_RESP = dict(UNITS)


def key(word: str) -> str:
    """Lexicon key: lower case, typographic apostrophe as ', punctuation at the edges removed."""
    w = word.replace("’", "'").replace("‘", "'").lower()
    w = PUNCT_LEAD.sub("", PUNCT_TRAIL.sub("", w))
    return unicodedata.normalize("NFC", w)


def entry_problems(ipa: str) -> list[str]:
    """What is wrong with a lexicon value, as a list of reasons; empty when it is well formed."""
    out = []
    body = ipa[:-len(OPT)] if ipa.endswith(OPT) else ipa
    if OPT in body or "(" in body or ")" in body:
        out.append("(ə) only at the end")
    syls = body.split(".")
    if ipa.endswith(OPT) and len(syls) and not syls[-1]:
        out.append("no consonant before (ə)")
    stresses = body.count("ˈ")
    for s in syls:
        core = s.replace("ˈ", "")
        if _UNIT_RE.sub("", core):
            out.append(f"unknown symbol in {s!r}: {_UNIT_RE.sub('', core)!r}")
        if "ˈ" in s and not s.startswith("ˈ"):
            out.append(f"stress mark inside {s!r}")
        if sum(1 for u in _UNIT_RE.findall(core) if u in VOWEL_UNITS) != 1:
            out.append(f"syllable {s!r} needs exactly one vowel")
    n = len(syls) + (1 if ipa.endswith(OPT) else 0)
    if stresses > 1 or (stresses == 0 and n > 1):
        out.append("a word of two or more syllables needs one stress mark")
    return out


def _fallback(k: str) -> str:
    """No lexicon entry: the letters read with short vowels, one syllable per vowel group."""
    m = {"a": "a", "e": "ɛ", "ë": "ɛ", "i": "i", "y": "i", "o": "ɔ", "u": "u", "c": "k", "q": "k", "x": "ks"}
    out, prev_v = "", False
    for ch in k:
        if not ch.isalpha():
            continue
        p = m.get(ch, ch if ch in "pbtdkgfvszhmnlrwj" else "")
        is_v = ch in VOWEL_LETTERS
        if is_v and prev_v:
            continue
        if is_v and out and not prev_v and any(u in VOWEL_UNITS for u in _UNIT_RE.findall(out.split(".")[-1])):
            head, tail = out[:-1], out[-1]
            out = head + "." + tail
        out += p
        prev_v = is_v
    return out


def _next_token(etok, group):
    """The edition token after `etok` in its line, or None at the line's end (or when not found)."""
    for ln in (group or {}).get("lines") or []:
        if isinstance(ln, dict):
            toks = ln.get("tokens") or []
            for j, t in enumerate(toks):
                if t is etok:
                    return toks[j + 1] if j + 1 < len(toks) else None
    return None


def e_sounded(etok: dict | None, nxt: dict | None) -> bool:
    """Whether an optional final -e is spoken: the edition's mark, else the rule (dropped before a
    vowel or weak h, kept otherwise and at the line's end)."""
    if etok and etok.get("e") in ("+", "-"):
        return etok["e"] == "+"
    if nxt is None:
        return True
    k = key(nxt.get("n") or nxt.get("t") or "")
    if not k:
        return True
    if k in WEAK_H:
        return False
    if k[0] in VOWEL_LETTERS and not (k[0] == "y" and len(k) > 1 and k[1] in VOWEL_LETTERS and not k.startswith("y-")):
        return False                    # y before a vowel is the consonant (ye, yeer, yonge); y-ronne has the vowel
    return True


def resolve(word: str, etok: dict | None = None, nxt: dict | None = None, table: dict | None = None) -> tuple[list[str], bool]:
    """(syllables in IPA, stress marks kept; known). The optional final -e is settled here."""
    table = lexicon() if table is None else table
    if len(word) > 2 and word.startswith("/") and word.endswith("/"):
        k, known, ipa = word, True, word[1:-1]        # an edition `n` written as /IPA/: a homograph the lexicon cannot hold twice
    else:
        k = key(word)
        known = k in table
        ipa = str(table[k]) if known else _fallback(k)
    if ipa.endswith(OPT):
        body = ipa[:-len(OPT)]
        syls = body.split(".")
        if e_sounded(etok, nxt):
            # the consonants before -e open its syllable: sote = soː.tə
            last = syls[-1]
            units = _UNIT_RE.findall(last.replace("ˈ", ""))
            nuc = max((j for j, u in enumerate(units) if u in VOWEL_UNITS), default=None)
            if nuc is None:
                syls[-1] = last + "ə"
            else:
                coda = units[nuc + 1:]
                keep, move = (coda[:-1], coda[-1:]) if coda else ([], [])
                if len(coda) >= 2 and coda[-1] in ("r", "l", "w", "j") and coda[-2] in ("p", "b", "t", "d", "k", "g", "f"):
                    keep, move = coda[:-2], coda[-2:]          # tendre = tɛn.drə
                syls[-1] = ("ˈ" if last.startswith("ˈ") else "") + "".join(units[:nuc + 1] + keep)
                syls.append("".join(move) + "ə")
        if len(syls) > 1 and not any(s.startswith("ˈ") for s in syls):
            syls[0] = "ˈ" + syls[0]
        return syls, known
    return ipa.split("."), known


# the sounds of london-1390 that norfolk-1477 changes, all at once (so that e does not end where i began)
_LATER = {"eː": "iː", "oː": "uː", "iː": "ei", "uː": "ou", "aː": "æː"}


def later(syls: list[str]) -> list[str]:
    """The word as the scheme norfolk-1477 has it, from its syllables in london-1390 (see the top of the file)."""
    s = ".".join(syls)
    s = re.sub(r"iç(\.?)t", r"iː\1t", s)                    # right, almighty: the vowel of ryde
    s = re.sub(r"[xç](\.?)t", r"\1t", s)                    # thought, taught: gh is lost
    return "".join(_LATER.get(u, u) for u in re.findall(_UNIT_RE.pattern + r"|[.ˈ]", s)).split(".")


def _respell(syls: list[str]) -> str:
    out = []
    for s in syls:
        r = "".join(_RESP.get(u, u) for u in _UNIT_RE.findall(s.replace("ˈ", "")))
        out.append(r.upper() if s.startswith("ˈ") and len(syls) > 1 else r)
    return "-".join(out)


def phonemize(word: str, scheme: str = "london-1390", quantities=None, etok: dict | None = None,
              group: dict | None = None, **_) -> dict:
    nxt = _next_token(etok, group) if etok is not None else None
    if etok is None:
        nxt = {"t": "x"}                # a word on its own (the sound key, a test): the -e is sounded
    if scheme == "norfolk-1477":
        syls, known = resolve(word, {"e": "-"}, nxt)       # a final -e is never sounded
        syls = later(syls)
    else:
        syls, known = resolve(word, etok, nxt)
    syls = [s for s in syls if s]
    if not syls:
        return {"ipa": "", "respell": "", "syllables": 0}
    if len(syls) == 1:
        syls = [syls[0].replace("ˈ", "")]
    return {"ipa": ".".join(syls), "respell": _respell(syls), "syllables": len(syls), "known": known}


# ---------------------------------------------------------------- language hooks
def token_fields(surface: str, et: dict, group: dict):
    """The edition keeps punctuation in `t` so each line reproduces its source; here it moves to
    `punct` (and `lead`), and the lexicon sensor runs."""
    fields, fails = {}, []
    core = surface
    mt = PUNCT_TRAIL.search(core)
    if mt and mt.start() > 0:
        fields["punct"] = mt.group(1)
        core = core[:mt.start()]
    ml = PUNCT_LEAD.search(core)
    if ml and ml.end() < len(core):
        fields["lead"] = ml.group(1)
        core = core[ml.end():]
    if core != surface:
        fields["surface"] = core
    n = et.get("n") or ""
    k = key(n or core)
    if len(n) > 2 and n.startswith("/") and n.endswith("/"):
        if (bad := entry_problems(n[1:-1])):
            fails.append(("pron-entry-malformed", f"{core}: {bad[0]}"))
    elif k not in lexicon():
        fails.append(("pron-not-in-lexicon", core))
    elif (bad := entry_problems(str(lexicon()[k]))):
        fails.append(("pron-entry-malformed", f"{core}: {bad[0]}"))
    return fields, fails


def scan(etoks: list[dict]) -> tuple[int, bool]:
    """(syllables in the line, whether it ends on an unstressed syllable)."""
    count, feminine = 0, False
    for j, et in enumerate(etoks):
        nxt = etoks[j + 1] if j + 1 < len(etoks) else None
        syls, _ = resolve(et.get("n") or et["t"], et, nxt)
        syls = [s for s in syls if s]
        n = int(et["m"]) if et.get("m") is not None else len(syls)
        count += n
        if nxt is None and syls:
            # the extra syllable at the line end is a weak one: a schwa, or the syllable right after
            # the stress (mery, berye). The last syllable of thriftily or omnia takes the beat instead.
            feminine = len(syls) > 1 and not syls[-1].startswith("ˈ") and ("ə" in syls[-1] or syls[-2].startswith("ˈ"))
            feminine = feminine or bool(et.get("weak"))     # a rhyme on two words: nones / noon is
    return count, feminine


def line_metre(etoks: list[dict], edition: dict):
    spec = edition.get("metre") or {}
    if spec.get("name") != "pentameter":
        return None, []
    count, feminine = scan(etoks)
    base = count - (1 if feminine else 0)
    fails = []
    known = any(et.get("extra") for et in etoks)      # a line the edition declares irregular as Chaucer wrote it
    if base not in (9, 10) and not known:
        fails.append(("metre-syllable-count", f"{count} syllables" + (", the last unstressed" if feminine else "")))
    s = f"{count} syllables"
    if feminine:
        s += " · ends on an unstressed syllable"
    if base == 9:
        s += " · headless (no opening unstressed syllable)"
    if known and base > 10:
        s += " · " + ("one syllable" if base == 11 else f"{base - 10} syllables") + " over the measure"
    return s, fails


KEY = {
    "london-1390": [
        ("", "London English as Chaucer and his first hearers likely spoke it, about 1390, before the "
             "long vowels shifted. Reconstructed from the spelling, the rhymes, the sources of each word "
             "and later sound changes. Approximate: which long e or o a word has is a judgment."),
        ("CAPS", "the stressed syllable"),
        ("a / aa", "short a, as in German Mann / the same sound held long, as in father (name = NAA-muh)"),
        ("e / eh", "short e, as in pet / the same sound held long (heeth = hehth)"),
        ("ay", "long close e, as in they without the glide (swete = SWAY-tuh)"),
        ("i / ee", "short i, as in pit / long i, as in machine (ryde = REE-duh)"),
        ("o / aw", "short o, as in British pot / the same sound held long, as in law (goon = gawn)"),
        ("oh", "long close o, as in go without the glide (rote = ROH-tuh)"),
        ("u / oo", "short u, as in put / long u, as in goose (hous = hoos)"),
        ("uh", "the weak vowel of an unstressed syllable, as in sofa; a final -e is this sound when it "
               "is spoken, and it is dropped before a vowel or a weak h"),
        ("ai, ow, oy", "the diphthongs of aisle, cow and boy (day = dai, cause = KOW-zuh)"),
        ("ou, eu, ew", "aw gliding to oo (soule) / e gliding to oo (fewe) / as in few (newe, vertu)"),
        ("kh", "gh: the ch of German ich after a front vowel (knight = knikht), of Bach after a back one"),
        ("hw", "wh, with the breath first"),
        ("th / dh", "as in thin / as in this"),
        ("k, g, w, l, r", "always sounded: knight, gnawe, write, folk, and r wherever it is written"),
        ("ng", "as in sing; before g or k the g or k follows"),
    ],
    "norfolk-1477": [
        ("", "How a gentry household in Norfolk may have spoken in 1477, some eighty years after Chaucer, when the long "
             "vowels had begun to move and had not finished. Worked out from Chaucer's sounds and from the spellings of "
             "Norfolk letters, above all Margaret Paston's. Approximate: the oh of down is the least certain sound."),
        ("CAPS", "the stressed syllable"),
        ("a / ae", "short a, as in German Mann / the a of bad, held long (lady = LAE-di)"),
        ("e / eh", "short e, as in pet / the same sound held long (please = plehz)"),
        ("ee", "as in machine: me, ye and kepe already have the vowel they have today"),
        ("i / ey", "short i, as in pit / a glide, as in they: my, lyfe, tyme (tyme = teym)"),
        ("o / aw", "short o, as in British pot / the same sound held long, as in law (more = mawr)"),
        ("u / oo", "short u, as in put / long u, as in goose (good and moder have this vowel)"),
        ("oh", "a glide, as in go (down = dohn, you = yoh)"),
        ("uh", "the weak vowel of an unstressed syllable, as in sofa; a final -e is not spoken"),
        ("ai, ow", "the diphthongs of aisle and cow (day = dai, cause = kowz)"),
        ("ou, ew", "aw gliding to oo (knowe) / as in few (trewe)"),
        ("gh", "silent before t (ryght = reyt, nyght = neyt)"),
        ("hw", "wh, with the breath first (whech = hwech)"),
        ("th / dh", "as in thin / as in this"),
        ("k, w, l, r", "sounded: knowe, wroth, halfe, and r wherever it is written"),
        ("ng", "as in sing; before g or k the g or k follows"),
    ],
}
SCHEME_LABELS = {"london-1390": "London English of about 1390 (approximate)",
                 "norfolk-1477": "Norfolk English of about 1477 (approximate)"}
