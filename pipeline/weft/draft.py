"""weft draft: manifest + sources -> gen/<book>.yaml (source, lemma, morph, sound layers).

The generated file is pure data. The run's telemetry (counts, failure classes, predicted vs
actual) goes to gen/<book>.run.yaml so the data diff stays clean between runs.
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

import yaml

from . import __version__, afrikaans, akkadian, ashokan, cherokee, chinese, coptic, dutch, egyptian, elvish, esperanto, french, german, greek, hebrew, italian, japanese, latin, middledutch, middleenglish, mongolian, norse, oldeastslavic, oldenglish, oldfrench, oldirish, persian, portuguese, runic, sanskrit, spanish, sumerian, swahili, tamil, treebank, welsh

TEI = "{http://www.tei-c.org/ns/1.0}"
INDECLINABLE = set("dcgriebz")   # b: GLAUx coordinating conjunction
PHON = {"grc": greek, "ell": greek, "lat": latin, "non": norse, "ang": oldenglish, "hbo": hebrew, "arc": hebrew, "lzh": chinese, "runic": runic, "ja": japanese, "san": sanskrit,
        "akk": akkadian, "fa": persian, "ta": tamil, "it": italian, "fr": french,
        "es": spanish, "nl": dutch, "fro": oldfrench, "de": german, "egy": egyptian, "sux": sumerian, "orv": oldeastslavic, "xng": mongolian, "cop": coptic, "sw": swahili, "chr": cherokee,
        "qya": elvish, "sjn": elvish, "eo": esperanto, "sga": oldirish, "wlm": welsh,      # Quenya and Sindarin share one module; private works only
        "pt": portuguese, "dum": middledutch, "odt": middledutch,   # Middle and Old Dutch share one module
        "af": afrikaans, "enm": middleenglish, "pra": ashokan}
NORMALIZE = {"heyne-to-macron": oldenglish.heyne_to_macron}
LEAD = re.compile(r"^([(\[“«‹⟨\"]+|†(?=\w)|[-–—]+\u00a0)")      # †: the obelus an editor prints against a corrupt word
TRAIL = re.compile(r"((?:(?<=[^\s†])†|[,.·;:!?)\]”»›⟩\"\u0387\u037e]|\u00a0[-–—]+|(?<=[,.;:!?])[-–—]{2,}|\u00a0\(\?\))+)$")   # "eorðan.--": the edition's dash after a stop


def split_greek_words(raw: list[str]) -> list[str]:
    """Split the words a Greek edition prints against each other. A stop printed with no space after it
    (φύσιν·μὴ, ἀλόγων;—λογικῶν.—τίνων) still ends a word, and so does a dash printed between two words
    with no space (σώματος—τῷ, Republic 518d). A dash printed against a word (εἶναι—, —ταῦτα) is set
    apart as a word of its own, so the drafter joins it to the word before as punctuation, as it does a
    free-standing dash; the stop stays on its word."""
    raw = [x for t in raw for x in re.sub(r"(?<=[^\W\d_][·;,.])(—?)(?=[^\W\d_ʼʽ])", r"\1 ", t).split()]
    raw = [x for t in raw for x in re.sub(r"(?<=[^\W\d_])([—–])(?=[^\W\d_])", r"\1 ", t).split()]
    out = []
    for t in raw:
        m = re.fullmatch(r"([—–]*)(.*?)([—–]*)", t)
        if not m.group(2):
            out.append(t)
            continue
        out += [x for x in m.groups() if x]
    return out


def load_manifest(work_dir: Path) -> dict:
    return yaml.safe_load((work_dir / "manifest.yaml").read_text())


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def edition_lines(xml_path: Path, book: int, first: int, last: int, spec: dict | None = None, probs: list | None = None) -> dict[int, str]:
    """One book of a poem in Perseus TEI: line number -> text. The manifest's edition record (`spec`) may ask for
    what the bare text leaves out or gets wrong:

    quotes: true       print a speech in quotation marks. The file tags it (<q>) and leaves the marks out; a <q
                       rend="merge"> goes on with the speech before it, on the next line or after "he said".
                       An inner speech takes single marks.
    dashes: apart      set every dash off with a space on both sides, so that a dash between two words parts them
    show_deleted: true print a line the editor holds not to be the poet's (<del>) in square brackets, and a run
                       of such lines in one pair
    corrections        [{at, file, print, page}]: the words `file` of line `at` are printed `print` on that page;
                       one that does not stand exactly once in its line is reported in `probs`

    A <note> inside a line is left out, and of a <choice> the printed spelling (<orig>) is taken."""
    spec = spec or {}
    root = ET.parse(xml_path).getroot()
    for div in root.iter(f"{TEI}div"):
        if (div.get("subtype") or "").lower() == "book" and div.get("n") == str(book):
            for note in [x for l in div.iter(f"{TEI}l") for x in l.iter(f"{TEI}note")]:    # the file's remark to its reader is not the poem's text
                note.text, note[:] = None, []
            for ch in div.iter(f"{TEI}choice"):              # one word in two spellings: the printed one, not the regularized
                if ch.find(f"{TEI}orig") is not None:
                    for x in ch.findall(f"{TEI}reg"):
                        x.text = None
            if spec.get("quotes"):
                inside = {id(y) for x in div.iter(f"{TEI}q") for y in x.iter(f"{TEI}q") if y is not x}
                for level, (left, right) in ((False, "“”"), (True, "‘’")):
                    qs = [x for x in div.iter(f"{TEI}q") if (id(x) in inside) == level]
                    for k, x in enumerate(qs):
                        if x.get("rend") != "merge":
                            x.text = left + (x.text or "").lstrip()
                        if k + 1 == len(qs) or qs[k + 1].get("rend") != "merge":
                            end = list(x)[-1] if len(x) else None
                            if end is None:
                                x.text = (x.text or "").rstrip() + right
                            else:
                                end.tail = (end.tail or "").rstrip() + right
            if spec.get("show_deleted"):
                bare = lambda x: "".join("".join(x.itertext()).split()).strip("“”‘’")        # a deletion may stand inside the tag of a speech
                ls = [(l, list(l.iter(f"{TEI}del"))) for l in div.iter(f"{TEI}l")]
                whole = [len(ds) == 1 and bare(l) == bare(ds[0]) for l, ds in ls]
                for k, (l, ds) in enumerate(ls):
                    for d in ds:
                        if not (whole[k] and k and whole[k - 1]):              # a passage of several lines has one pair of brackets
                            d.text = "[" + (d.text or "")
                        if not (whole[k] and k + 1 < len(ls) and whole[k + 1]):
                            d.tail = "]" + (d.tail or "")
            out = {}
            for l in div.iter(f"{TEI}l"):
                n = int(l.get("n"))
                if first <= n <= last:
                    out[n] = " ".join("".join(l.itertext()).split())
            if spec.get("dashes") == "apart":
                out = {n: " ".join(t.replace("—", " — ").split()) for n, t in out.items()}
            for fix in spec.get("corrections") or []:
                b, n = (int(x) for x in str(fix["at"]).split("."))
                if b != book or not first <= n <= last:
                    continue
                if out.get(n, "").count(fix["file"]) != 1:
                    if probs is not None:
                        probs.append(f"{b}.{n} {fix['file']}")
                    continue
                out[n] = out[n].replace(fix["file"], fix["print"])
            return out
    raise SystemExit(f"book {book} not found in {xml_path}")


def drama_lines(xml_path: Path, spec: dict) -> tuple[list[tuple[str, str]], dict[str, dict], list[str]]:
    """A play in Perseus TEI (`edition.format: tei-drama`): every <l> of the edition, in order, under its
    printed line number, which may carry a letter (591b, the second half of a verse divided between two
    speakers; 394a, a lyric line the editor numbers so). Returns the lines as (number, text), and for each
    number its part of the play, its speaker where a speech begins, and how it is delivered, plus the
    problems found.

    The parts are the manifest's (`edition.parts`: id, title, first line), since the file's own divisions
    mark only spoken and sung stretches. The speaker is the <speaker> of the enclosing <sp>, in English
    from `edition.speakers`. Delivery is read from the enclosing divisions: `lyric` inside a strophe,
    antistrophe, epode or kommos (a sung passage, though a second voice may speak within it), `chanted`
    inside anapaests, otherwise `spoken`; in a lyric division `other_voice` marks a line of a speaker who
    is not the one that opens the division. A line the editor
    brackets as not the poet's (<del>) is printed in square brackets, as the book prints it, and a
    marked loss (<gap>) is left as the file has it, without a sign. A transcriber's <note> inside a line
    is not part of the verse and is left out.

    Where the file's divisions are wrong or too coarse (spoken verse inside a division of anapaests, a
    spoken verse of the singer inside a song), `edition.delivery` states the delivery of a run of lines:
    {first, last, as}, where last may be left out for a single line. Where the transcription departs from the
    printed page it was made from, `edition.corrections` states it: {at, file, print, page}. The words `file`
    must stand once in the line `at`, and `print` takes their place.

    Where the file runs two printed lines together under one number (a cry that stands on a line of its own, or
    the first part of a divided verse), `edition.splits` parts them again: {at, before, as, next}. The words
    from `before` on become the line `as`; `next` is the number the file's own line `as` then takes (the second
    speaker's part, 674a).

    `edition.metres` names the measure of a run of spoken lines that is not the work's own: {first, last, as:
    tetrameter}, or says `none` of a spoken line that keeps to no measure as it is printed, which then has no
    pattern. `edition.speaker_once` names a speaker only where the voice changes, for a file that repeats the
    name at each stanza or card where the page does not. `edition.show_supplied` prints an editor's supplement
    (<add>) in the angle brackets of the page. A line that is only a marked loss is printed as an ellipsis. A word the
    edition divides between two lines of a song (ἀν- / τίπορον) is given whole on the line where it begins."""
    root = ET.parse(xml_path).getroot()
    body = root.find(f".//{TEI}body")
    starts = {str(p["first"]): p for p in spec.get("parts") or []}
    names = spec.get("speakers") or {}
    lines, meta, probs = [], {}, []
    part = None
    sung = {"strophe", "antistrophe", "epode", "kommos"}
    fixes: dict = {}
    for fix in spec.get("corrections") or []:
        fixes.setdefault(str(fix["at"]), []).append(fix)
    splits = {str(d["at"]): d for d in spec.get("splits") or []}
    renumber = {str(d["as"]): str(d["next"]) for d in splits.values() if d.get("next")}
    supplied, once, last_voice = bool(spec.get("show_supplied")), bool(spec.get("speaker_once")), None
    stated = [{"first": str(d["first"]), "last": str(d.get("last", d["first"])), "as": d["as"]} for d in spec.get("delivery") or []]

    def verse_text(el) -> str:
        """The verse without its notes; a note set between two words with no space still parts them."""
        out = el.text or ""
        for ch in el:
            if ch.tag == f"{TEI}note":
                tail = ch.tail or ""
                out += (" " if out[-1:].isalpha() and tail[:1].isalpha() else "") + tail
            else:
                out += verse_text(ch) + (ch.tail or "")
        return out

    def walk(el, delivery, speaker, song=None):
        nonlocal part, last_voice
        for c in el:
            tag = c.tag.replace(TEI, "")
            if tag == "div":
                sub = (c.get("subtype") or "").lower()
                walk(c, "lyric" if sub in sung else "chanted" if sub == "anapests" else delivery, None,
                     {"voice": None} if sub in sung else None if sub == "anapests" else song)
            elif tag == "sp":
                sp = c.find(f"{TEI}speaker")
                who = " ".join("".join(sp.itertext()).split()) if sp is not None else ""
                if who not in names:
                    probs.append(f"speaker-unnamed:{who}")
                if song is not None and song["voice"] is None:
                    song["voice"] = who
                walk(c, delivery, [names.get(who, who), who, who], song)
            elif tag == "l":
                n = c.get("n")
                if n in renumber and n in meta:
                    n = renumber[n]
                if not n or n in meta:
                    probs.append(f"line-number-missing-or-repeated:{n}")
                    continue
                for d in c.iter(f"{TEI}del"):
                    d.text, d.tail = "[" + (d.text or ""), "]" + (d.tail or "")
                for a in c.iter(f"{TEI}add") if supplied else ():
                    a.text, a.tail = "⟨" + (a.text or ""), "⟩" + (a.tail or "")
                text = " ".join(verse_text(c).split())
                if not text and c.find(f".//{TEI}gap") is not None:
                    text = "…"
                for fix in fixes.pop(n, []):
                    if text.count(fix["file"]) != 1:
                        probs.append(f"edition-correction-not-found:{n} {fix['file']}")
                    text = text.replace(fix["file"], fix["print"])
                if n in starts:
                    part = starts.pop(n)
                if part is None:
                    probs.append(f"line-before-first-part:{n}")
                    continue
                rec = {"stanza": str(part["id"]), "stanza_title": part["title"], "delivery": delivery,
                       "bracketed": c.find(f".//{TEI}del") is not None and "[" in text, "gap": c.find(f".//{TEI}gap") is not None}
                if song is not None and speaker and speaker[2] != song["voice"]:
                    rec["other_voice"] = True
                if speaker and speaker[0]:
                    if not (once and speaker[1] == last_voice):
                        rec["speaker"], rec["speaker_printed"] = speaker[:2]
                    last_voice = speaker[1]
                    speaker[0] = None            # named once, on the first line of the speech
                if lines and re.search(r"[^\W\d_]-$", lines[-1][1]) and " " in text:
                    head, text = text.split(" ", 1)
                    lines[-1] = (lines[-1][0], lines[-1][1][:-1] + head)
                cut = splits.pop(n, None)
                if cut and text.count(" " + cut["before"]) != 1:
                    probs.append(f"edition-split-not-found:{n} {cut['before']}")
                    cut = None
                if cut:
                    at = text.index(" " + cut["before"])
                    text, tail = text[:at], text[at + 1:]
                lines.append((n, text))
                meta[n] = rec
                if cut:
                    lines.append((str(cut["as"]), tail))
                    meta[str(cut["as"])] = {k: v for k, v in rec.items() if k not in ("speaker", "speaker_printed")}
    walk(body, "spoken", None)
    for n in starts:
        probs.append(f"part-start-not-a-line:{n}")
    for n in splits:
        probs.append(f"edition-split-not-a-line:{n}")
    for n in fixes:
        probs.append(f"edition-correction-not-a-line:{n}")
    order = [n for n, _ in lines]
    for d in stated:
        if d["first"] not in meta or d["last"] not in meta or d["as"] not in ("spoken", "chanted", "lyric"):
            probs.append(f"delivery-not-a-run-of-lines:{d['first']}-{d['last']} {d['as']}")
            continue
        for n in order[order.index(d["first"]):order.index(d["last"]) + 1]:
            meta[n]["delivery"] = d["as"]
            meta[n].pop("other_voice", None)
    for d in spec.get("metres") or []:
        a, b = str(d["first"]), str(d.get("last", d["first"]))
        if a not in meta or b not in meta or d["as"] not in ("tetrameter", "none"):
            probs.append(f"metre-not-a-run-of-lines:{a}-{b} {d['as']}")
            continue
        for n in order[order.index(a):order.index(b) + 1]:
            meta[n]["measure"] = d["as"]
    return lines, meta, probs


PROSE_LINE = 70        # a verse line of the Eddic editions is under 50 characters; a prose link runs past 70


def _verse_block(block: list[str]) -> bool:
    """A block after a blank line inside a stanza is the stanza's second half (a helming, as in Lokasenna
    23 and 33) unless it is a speaker label ("Loki kvað:"), a prose line leading into speech ("Hann tók
    við horni ok drakk af:"), a separator line or prose."""
    if block[-1].endswith(":"):
        return False
    return all(len(l) <= PROSE_LINE and re.search(r"\w", l) for l in block)


def with_line_marks(quantities: dict, marks: dict[str, str | None]) -> dict:
    """The work's quantity table with one line's vowel lengths from the lexicon beside it, for its scan. A form
    that stands twice in the line with two lengths (marks None) is left as the table has it."""
    return {**quantities, **{k: v for k, v in marks.items() if v}}


def line_measure(metre, n: int) -> str | None:
    """The measure of line n (from 1) of a section, from the edition's `metre`: a list gives one name per line
    (null for a line with no meter row); `elegiac` is hexameter and pentameter by turns; `sapphic` is three
    Sapphic lines and an adonic; any other name holds for every line."""
    if isinstance(metre, list):
        return metre[n - 1] if n - 1 < len(metre) else None
    if metre == "elegiac":
        return "hexameter" if n % 2 else "pentameter"
    if metre == "sapphic":
        return "adonic" if n % 4 == 0 else "sapphic"
    return metre


def scan_marked(scan, quantities: dict, marks: dict[str, str | None]):
    """-> (the scan, a contradiction or None). `scan` takes a quantity table and returns a tuple whose first item is
    the meter. The lexicon's lengths take part, but the meter wins: a line that fits without them and not with
    them keeps its first scan, and the lengths are returned for the vowel-length-against-metre sensor."""
    first = scan(quantities)
    if not any(marks.values()):
        return first, None
    second = scan(with_line_marks(quantities, marks))
    if first[0] and not second[0]:
        return first, " ".join(v for v in marks.values() if v)
    return second, None


def lexica_marks_missing() -> bool:
    from . import lexica
    return lexica.lsj_long_marks() is None


def stanza_blocks(path: Path) -> tuple[dict[int, list[str]], list[str]]:
    """Plain-text poems laid out as a number line ("76.") followed by the stanza's lines, which may be
    split by a blank line. Returns the stanzas and the text that belongs to none (speaker labels, prose
    links, separators), so a caller can report it rather than lose it silently."""
    out: dict[int, list[str]] = {}
    loose: list[str] = []
    cur = None
    blocks: list[list[str]] = [[]]
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = " ".join(raw.split())
        if line:
            blocks[-1].append(line)
        elif blocks[-1]:
            blocks.append([])
    for block in blocks:
        cont = cur is not None and bool(out[cur]) and _verse_block(block)
        for line in block:
            if re.fullmatch(r"\d+\.", line):
                cur, cont = int(line[:-1]), True
                out[cur] = []
            elif cont:
                out[cur].append(line)       # type: ignore[index]
            else:
                loose.append(line)
        if not cont:
            cur = None
    return out, loose


def stanza_lines(path: Path, stanzas: list[int]) -> dict[int, list[str]]:
    """The stanzas asked for (see stanza_blocks)."""
    return {k: v for k, v in stanza_blocks(path)[0].items() if k in stanzas}


def stanza_speakers(path: Path) -> dict[int, str]:
    """Dialogue poems name the speaker above a stanza ("Óðinn kvað:"). A line ending in a colon that stands
    right before a stanza number is that stanza's speaker; it is not a line of the stanza."""
    out: dict[int, str] = {}
    pending = None
    alone = True            # the previous line was blank (or this is the start): a speaker line stands by itself
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = " ".join(raw.split())
        if re.fullmatch(r"\d+\.", line):
            if pending:
                out[int(line[:-1])] = pending
            pending = None
        elif alone and line.endswith(":") and not line.startswith(('"', "\u201c")) and len(line.split()) <= 6:
            pending = line[:-1]
        elif line:
            pending = None      # a stanza's own last line may end in a colon; it is not a speaker
        alone = not line
    return out


def heading_case(t: str) -> str:
    """An edition's heading in capitals, in title case: "BEÓWULF'S FUNERAL PYRE." -> "Beówulf's Funeral Pyre.",
    "THE WATER-DRAKE.--BEÓWULF PREPARES" -> "The Water-Drake.--Beówulf Prepares". Short words stay lower case
    unless they open the heading or a sentence in it."""
    small = {"a", "an", "and", "at", "by", "for", "in", "of", "on", "or", "the", "to", "with"}
    out, start = [], True
    for w in re.split(r"(\s+|--)", t.lower()):
        if not w or w.isspace() or w == "--":
            out.append(w)
            start = start or w == "--"
            continue
        if start or w.strip(".,:;") not in small:
            w = "-".join(x[:1].upper() + x[1:] for x in w.split("-"))
        out.append(w)
        start = w.endswith((".", ":"))
    return "".join(out)


def verse_lines(path: Path, start_after: str, first: int, last: int, end_before: str | None = None,
                headings: bool = False) -> tuple[dict[int, str], dict[int, tuple[str, str]], list[str]]:
    """A plain-text poem after a heading, one verse per line, margin line numbers optional.
    Lines are counted from the heading; wide gaps (the caesura) are kept. With ``headings``, a line in
    capitals (an editor's section heading such as "II. THE HALL HEROT.", which may run onto a second line)
    is not a verse: it opens a section, and every verse after it carries that section's number and title.
    Reading stops at ``end_before``. Returns the verses, each verse's (section, title), and the places where
    a printed margin number disagrees with the count (an edition's misprint, or a verse the count missed)."""
    lines = path.read_text(encoding="utf-8").splitlines()
    i = next(k for k, l in enumerate(lines) if l.strip() == start_after)
    caps = lambda t: t == t.upper() and re.search(r"[A-Z]{3}", t) and not re.match(r"\d", t)
    out: dict[int, str] = {}
    sect: dict[int, tuple[str, str]] = {}
    problems: list[str] = []
    cur, title, prev_head = ("", ""), "", False
    if headings and caps(start_after):
        num, _, rest = start_after.partition(". ")
        cur = (num, rest.strip())
        prev_head = True
    n = 0
    for raw in lines[i + 1:]:
        t = raw.strip()
        if not t:
            continue
        if end_before and t == end_before:
            break
        if headings and caps(t):
            num, _, rest = t.partition(". ")
            if re.fullmatch(r"[IVXLC]+", num):
                cur, prev_head = (num, rest.strip()), True
            elif prev_head:                       # the heading runs onto a second line
                cur = (cur[0], f"{cur[1]} {t}".strip())
            continue
        prev_head = False
        n += 1
        m = re.match(r"^\s*(\d+)\s+", raw)
        if m and int(m.group(1)) != n:
            problems.append(f"margin-number-mismatch:{n} printed {m.group(1)}")
        out[n] = re.sub(r"^\s*\d+\s+", "", raw.rstrip()).strip()
        sect[n] = cur
        if n >= last:
            break
    keep = lambda d: {k: v for k, v in d.items() if first <= k <= last}
    return keep(out), keep(sect), problems


def mathml_tree(tex: str) -> dict:
    """TeX -> MathML -> a plain tree {t: tag, a: {attr: value}, c: [children]} the page builds into
    elements with createElementNS; no markup string reaches the page."""
    import xml.etree.ElementTree as ET
    import latex2mathml.converter as l2m
    root = ET.fromstring(l2m.convert(tex))

    def node(el):
        tag = el.tag.split("}")[-1]
        rec: dict = {"t": tag}
        attrs = {k.split("}")[-1]: v for k, v in el.attrib.items() if not k.startswith("xmlns")}
        if attrs:
            rec["a"] = attrs
        kids: list = []
        if el.text and el.text.strip():
            kids.append(el.text.strip())
        for ch in el:
            kids.append(node(ch))
            if ch.tail and ch.tail.strip():
                kids.append(ch.tail.strip())
        if kids:
            rec["c"] = kids
        return rec
    rec = node(root)
    rec.setdefault("a", {})["display"] = "block"
    return rec


def _curated_token_fields(work_dir: Path, fields: tuple[str, ...]) -> tuple[dict[str, dict], list[str]]:
    """Token id -> the given fields as the curated overlays set them, in file order, later winning (as
    `weft build` merges them), and the names of any overlay files that do not parse. Read only; draft
    never writes curated/."""
    out: dict[str, dict] = {}
    bad: list[str] = []
    cdir = work_dir / "curated"
    for f in sorted(cdir.glob("*.yaml")) if cdir.is_dir() else []:
        if f.name == "about.yaml":
            continue
        try:
            sets = yaml.safe_load(f.read_text(encoding="utf-8")) or []
        except yaml.YAMLError:
            bad.append(f.name)
            continue
        for cs in sets if isinstance(sets, list) else []:
            for k, v in (cs.get("set") or {}).items() if isinstance(cs, dict) else []:
                if isinstance(v, dict) and any(x in v for x in fields):
                    out.setdefault(k, {}).update({x: v[x] for x in fields if x in v})
    return out, bad


def equation_record(eq: dict, phon, schemes: list[str], quantities) -> dict:
    """The page record of a displayed equation: its TeX, the MathML tree, the spoken words (say) with
    their sound in each scheme, and the English reading (gloss)."""
    rec = {"tex": eq["tex"], "mathml": mathml_tree(eq["tex"]), "say": eq.get("say", ""), "gloss": eq.get("gloss", "")}
    if eq.get("say"):
        snd = {}
        for scheme in schemes:
            parts = []
            for w in eq["say"].split():
                if hasattr(phon, "token_fields"):
                    phon.token_fields(w, {"n": w}, {})
                parts.append(phon.phonemize(w, scheme, quantities).get("respell") or "")
            snd[scheme] = {"respell": " ".join(parts)}
        rec["sound"] = snd
    return rec


def insert_verses(units: list, work_dir: Path, spec: dict, book, fail, first: int, last: int) -> tuple[list, set, dict]:
    """Verses a treebank edition leaves out (IcePaHC omits the verses of the sagas), set into the prose
    from a Weft file: {verify_in: <source>, verses: [{after: <sentence>, lines: [...]}]}. Each line is
    checked verbatim against the source (whitespace normalized) and becomes a line with the id
    <sentence>v<k>, after that sentence; its lemma, morphology and gloss are hand-annotated in curated/.
    A line may be {text, say}: say gives, word for word, the normalized form the sound is read from,
    where the print's spelling would mislead it (the 1853 sèr for sér). Verses after a sentence outside
    first..last belong to a part not being drafted and are skipped."""
    vf = yaml.safe_load((work_dir / spec["file"]).read_text())
    src = (work_dir / vf["verify_in"]).read_text()
    if src.lstrip().startswith('{"'):          # a MediaWiki API envelope (heimskringla.no): the wikitext inside
        src = json.loads(src)["parse"]["wikitext"]["*"]
    src = html.unescape(src)                  # wikitext keeps some letters as entities (bl&#339;ddi for blœddi)
    for pat in vf.get("verify_strip") or []:
        src = re.sub(pat, "", src)
    src = " ".join(src.split())
    out, ids, say = list(units), set(), {}
    for v in vf["verses"]:
        if not first <= v["after"] <= last:
            continue
        at = next((i for i, u in enumerate(out) if u[1] == v["after"]), None)
        if at is None:
            fail("verse-anchor-missing", f"{book}.{v['after']}")
            continue
        new = []
        for k, ln in enumerate(v["lines"], start=1):
            if isinstance(ln, dict):
                if len(ln["say"].split()) != len(ln["text"].split()):
                    fail("verse-say-count", f"{book}.{v['after']}v{k}")
                say[f"{v['after']}v{k}"] = ln["say"].split()
                ln = ln["text"]
            if " ".join(ln.split()) not in src:
                fail("verse-not-in-source", f"{book}.{v['after']}v{k} {ln}")
            nid = f"{v['after']}v{k}"
            ids.add(nid)
            new.append((book, nid, ln))
        out[at + 1:at + 1] = new
    return out, ids, say


def _first(g: dict) -> int:
    """The number of a section's first line: 1, or the section's `first` where the lines carry the
    numbers of a larger whole (the Miller's Tale opens at line 3187 of Fragment A)."""
    return int(g.get("first") or 1)


def run(work_dir: Path, book: int | None = None, first: int | None = None, last: int | None = None) -> dict:
    m = load_manifest(work_dir)
    pilot = m.get("pilot", {})
    ed_fmt = m["edition"].get("format", "tei")
    verse_ids: set = set()       # lines set into a treebank edition by hand (insert_verses)
    verse_say: dict = {}         # their normalized spoken forms, word for word, where given
    more: list = []          # further chapters to draft after this one (pilot.also), set below
    line_marks_ed: dict = {}  # (section, line) -> speaker and ref, from a weft-edition line
    speakers: dict = {}      # stanza -> speaker, for dialogue poems in stanza-text
    if ed_fmt in ("stanza-text", "weft-edition", "tei-drama"):
        book = first = last = None
    elif ed_fmt == "conllu" and m["edition"].get("sent_prefix"):
        book = None
        first = first or pilot["first"]
        last = last or pilot["last"]
    elif ed_fmt in ("conllu", "morphgnt", "oshb"):
        more = [] if book else pilot.get("also", [])     # further chapters, e.g. Genesis 2:1-3
        book = book or pilot["chapter"]
        first = first or pilot["first"]
        last = last or pilot["last"]
    elif ed_fmt == "verse-text":
        book = None
        first = first or pilot["first"]
        last = last or pilot["last"]
    else:
        # a poem in books (the Iliad): the pilot names the first book built, `also` each further one
        # ({book, first, last}); `weft draft <work>` drafts them all, `--book N` one of them
        if book and book != pilot["book"] and not (first and last):
            named = next((x for x in pilot.get("also", []) if x["book"] == book), None)
            if named:
                first, last = first or named["first"], last or named["last"]
        more = [] if book else pilot.get("also", [])
        book = book or pilot["book"]
        first = first or pilot["first"]
        last = last or pilot["last"]
    repo = work_dir.parents[1]
    failures: Counter[str] = Counter()
    metre_flags: Counter[str] = Counter()   # licenses the hexameter scanner used
    metre_kinds: Counter[str] = Counter()   # sections with a declared measure: lines scanned, by measure
    qsrc: Counter[str] = Counter()          # Greek: where each token's vowel length came from (pin 17)
    verse_marks: dict = {}                  # a play: spoken verse -> its line_marks
    verse_scans: dict = {}                  # a play: spoken verse -> (its second half or None, the scan's flags)
    line_marks: dict[str, str | None] = {}  # Greek: one line's vowel lengths from the lexicon, form -> marked form
    phrase_links: Counter[str] = Counter()  # Greek: the links the connected-speech row made (pin 18)
    samples: dict[str, list[str]] = {}
    own_lengths: dict[str, str] = {}        # Latin, Greek: token id -> its vowel lengths, where a form alone does not settle them
    lat_overlay = None                      # Latin hexameter: lemma and morph from curated/, read once

    def fail(cls: str, sample: str):
        sample = sample.removeprefix("None.")      # a work with no books cites its lines by number alone
        failures[cls] += 1
        samples.setdefault(cls, [])
        if len(samples[cls]) < 5:
            samples[cls].append(sample)

    # provenance: sources must exist locally and match the hashes the manifest pinned
    for spec in [m["edition"]] + ([m["treebank"]] if m.get("treebank") else []) + ((m.get("treebank") or {}).get("parts") or []):
        if not spec.get("file"):
            continue
        p = work_dir / spec["file"]
        if not p.exists():
            raise SystemExit(f"weft: {spec['file']} is missing. Sources are not in git; "
                             f"run `weft acquire {m['work']}` to review licenses and download them.")
        if spec.get("sha256") and sha256(p) != spec["sha256"]:
            fail("source-hash-drift", spec["file"])

    # quantities: one table, or a list of tables merged in order (a work may add its own file beside
    # the shared one, so parallel work on different texts never edits the same table)
    qspec = m.get("quantities") or []
    quantities = {}
    for qp in ([qspec] if isinstance(qspec, str) else qspec):
        quantities.update(yaml.safe_load((repo / qp).read_text()) or {})
    # the kind of Greek, which decides between LSJ's "long in Homer, short in tragedy" and the like
    # (data/grc_quantities_lemma.yaml): told by the work's meter, or declared where the meter does not tell
    quantity_dialect = m.get("quantity_dialect") or {"hexameter": "epic", "trimeter": "tragic"}.get(m.get("metre"), "prose")
    quant_path = (repo / qspec) if isinstance(qspec, str) else None

    # units: (book-or-stanza, line number, text)
    if ed_fmt == "weft-edition":
        # Weft's own edition file: grouped units (inscriptions), tokens given explicitly
        edition = yaml.safe_load((work_dir / m["edition"]["file"]).read_text())
        edition.setdefault("work", m["work"])       # sensors find the work (and its manifest) from the edition
        glist = edition.get("inscriptions") or edition.get("sections")
        # a line {v: "..."} is a line of verse inside prose (a stanza in a saga): plain text, marked verse
        for g in glist:
            for i, ln in enumerate(g["lines"], start=_first(g)):
                if isinstance(ln, dict) and "v" in ln:
                    g["lines"][i - _first(g)] = ln["v"]
                    verse_ids.add((str(g["id"]), i))
                # {text, speaker, ref}: plain text that names who begins to speak here (a dialogue inside a
                # prose work) or the place in the standard citation (Stephanus 17b) that begins in the line
                elif isinstance(ln, dict) and "tokens" in ln and (ln.get("verse") or ln.get("ref")):
                    if ln.get("verse"):
                        verse_ids.add((str(g["id"]), i))  # {verse: true, tokens: [...]}: a verse given token by token
                    if ln.get("ref"):                     # {ref: "103-104", tokens: [...]}: its place in the manuscript
                        line_marks_ed[(str(g["id"]), i)] = {"ref": str(ln["ref"])}
                elif isinstance(ln, dict) and "text" in ln:
                    g["lines"][i - _first(g)] = ln["text"]
                    line_marks_ed[(str(g["id"]), i)] = {k: str(ln[k]) for k in ("speaker", "ref") if ln.get(k)}
        groups = {str(g["id"]): g for g in glist}
        # a line is either plain text (tokenized normally) or explicit tokens (runic inscriptions)
        # token lines join with the edition's joiner: a space for runes, nothing for Japanese
        joiner = edition.get("joiner", " ")

        def token_line(toks: list[dict], verify: bool = False) -> str:
            # glue: no space after this word (Devanagari writes a final consonant with the next
            # word's vowel); p: a danda, set off by a space as the source prints it
            out = ""
            for k, t in enumerate(toks):
                # src: the source's spelling of this token where the edition prints it otherwise (TeX for a
                # symbol, an OCR misreading); used for the verbatim check only, never for the line's text
                # lead: a mark printed before the word, such as an opening quotation mark
                out += (t.get("lead") or "") + ((t.get("src") if verify else None) or t["t"]) + (" " + t["p"] if t.get("p") else "")
                if k + 1 < len(toks) and not t.get("glue"):
                    out += joiner
            return out
        verify_text = {(str(g["id"]), i): token_line(ln["tokens"], verify=True)
                       for g in glist for i, ln in enumerate(g["lines"], start=_first(g)) if isinstance(ln, dict) and "tokens" in ln}
        # a line may be a displayed equation ({equation: {tex, say, gloss}}): its text, for the verbatim
        # check and the page, is its TeX, which the source carries inside <math> tags
        units = [(str(g["id"]), i, ln if isinstance(ln, str) else ln["equation"]["tex"] if "equation" in ln else token_line(ln["tokens"]))
                 for g in glist for i, ln in enumerate(g["lines"], start=_first(g))]
        # Weft's edition must reproduce its cited source verbatim, line by line; a section may
        # name its own source (verify_in), otherwise the edition-wide one applies
        cache: dict[str, str] = {}
        for gid, i, text in units:
            vpath = groups[gid].get("verify_in") or edition.get("verify_in")
            if not vpath:
                continue
            # a passage that runs across page files (a Wikisource Page: per printed page) names them as
            # a list; they are read in order and joined, so a line that crosses a page is still found
            if isinstance(vpath, list):
                vpath = "+".join(vpath)
            if vpath not in cache:
                raw_src = " ".join((work_dir / vp).read_text(encoding="utf-8") for vp in vpath.split("+"))
                # a word split across two Wikisource pages: {{tiret|recon|nois}} ends the first page and
                # {{tiret2|recon|nois}} begins the next; the word is read once, whole, where the second stands
                raw_src = re.sub(r"\{\{tiret\|[^|{}]*\|[^|{}]*\}\}", "", raw_src)
                raw_src = re.sub(r"\{\{tiret2\|([^|{}]*)\|([^|{}]*)\}\}", r"\1\2", raw_src)
                if edition.get("verify_strip"):       # verse labels printed inside the source lines
                    raw_src = re.sub(edition["verify_strip"], "", raw_src)
                raw_src = " ".join(raw_src.split())
                # declared OCR corrections, each a reading of the page image: {ocr, print, in (optional path)}.
                # Applied as whole words; a correction that matches nothing is itself reported.
                seen: set = set()
                for c in edition.get("verify_corrections") or []:
                    if c.get("in") and c["in"] not in vpath.split("+"):
                        continue
                    if (c["ocr"], c["print"]) in seen:      # the same join declared for two pages read together
                        continue
                    seen.add((c["ocr"], c["print"]))
                    pat = r"(?<![\w])" + re.escape(" ".join(str(c["ocr"]).split())) + r"(?![\w])"
                    raw_src, k = re.subn(pat, " ".join(str(c["print"]).split()).replace("\\", "\\\\"), raw_src)
                    if k == 0:
                        fail("ocr-correction-unused", str(c["ocr"]))
                cache[vpath] = raw_src
            # a declared letter the source's OCR cannot carry (Skene's dotted ẏ read as y) is folded on the
            # edition's side before the comparison: {printed: as-read}
            vt = verify_text.get((gid, i), text)
            for k_, v_ in (edition.get("verify_fold") or {}).items():
                vt = vt.replace(k_, v_)
            # a letter the OCR renders inconsistently (the Book of Taliesin's ỽ, read as O, C, 6, 0, d) may be
            # declared as a class of renderings: {printed: regex}. Every other letter must still match exactly
            wild = edition.get("verify_wildcard") or {}
            vt = " ".join(vt.split())
            if wild and any(c in vt for c in wild):
                found = re.search("".join(wild.get(c) or re.escape(c) for c in vt), cache[vpath]) is not None
            else:
                found = vt in cache[vpath]
            if not found:
                fail("edition-not-in-source", f"{gid}.{i}")
    elif ed_fmt == "stanza-text":
        st = stanza_lines(work_dir / m["edition"]["file"], pilot["stanzas"])
        speakers = stanza_speakers(work_dir / m["edition"]["file"])
        # sensor: text outside every stanza is expected when it is a speaker label, a separator or prose;
        # a short line of verse there is a stanza line the reader failed to keep
        for line in stanza_blocks(work_dir / m["edition"]["file"])[1]:
            if re.search(r"\w", line) and not line.endswith(":") and len(line) <= PROSE_LINE:
                fail("verse-outside-stanzas", line)
        units = [(k, i, t) for k in pilot["stanzas"] for i, t in enumerate(st.get(k, []), start=1)]
        for k in pilot["stanzas"]:
            if k not in st:
                fail("stanza-missing-in-edition", str(k))
    elif ed_fmt == "oshb":
        lexicon = treebank.load_strong_lexicon(work_dir / m["edition"]["lexicon"])
        verses = treebank.load_oshb(work_dir / m["edition"]["file"], m["edition"]["osis_book"], book, first, last, lexicon)
        units = [(book, n, " ".join(r["word"] + (r.get("punct") or "") for r in verses[n])) for n in range(first, last + 1) if n in verses]
        for n in range(first, last + 1):
            if n not in verses:
                fail("verse-missing-in-edition", f"{book}.{n}")
    elif ed_fmt == "morphgnt":
        verses = treebank.load_morphgnt(work_dir / m["edition"]["file"], book, first, last)
        units = [(book, n, " ".join(r["text"] for r in verses[n])) for n in range(first, last + 1) if n in verses]
        for n in range(first, last + 1):
            if n not in verses:
                fail("verse-missing-in-edition", f"{book}.{n}")
    elif ed_fmt == "conllu" and m["edition"].get("sent_prefix"):
        sents = treebank.load_conllu_prefix(work_dir / m["edition"]["file"], m["edition"]["sent_prefix"])
        units = [(None, n, sents[n]["text"]) for n in range(first, last + 1) if n in sents]
        for n in range(first, last + 1):
            if n not in sents:
                fail("line-missing-in-edition", str(n))
    elif ed_fmt == "conllu":
        sents = treebank.load_conllu_text(work_dir / m["edition"]["file"], m["edition"]["text_id"], first, last)
        units = [(book, n, sents[n]["text"]) for n in range(first, last + 1) if n in sents]
        for n in range(first, last + 1):
            if n not in sents:
                fail("sentence-missing-in-edition", f"{book}.{n}")
        if m["edition"].get("verses"):
            units, verse_ids, verse_say = insert_verses(units, work_dir, m["edition"]["verses"], book, fail, first, last)
    elif ed_fmt == "verse-text":
        ed, ed_sect, ed_probs = verse_lines(work_dir / m["edition"]["file"], m["edition"]["start_after"], first,
                                            last, m["edition"].get("end_before"), m["edition"].get("headings", False))
        for pr in ed_probs:
            cls, _, sample = pr.partition(":")
            fail(cls, sample)
        units = [(None, n, ed[n]) for n in range(first, last + 1) if n in ed]
    elif ed_fmt == "tei-drama":
        # a play: one unit per printed verse, under the number every edition cites it by
        d_lines, drama, d_probs = drama_lines(work_dir / m["edition"]["file"], m["edition"])
        for pr in d_probs:
            cls, _, sample = pr.partition(":")
            fail(cls, sample)
        units = [(None, n, t) for n, t in d_lines]
        if m.get("metre") == "trimeter":
            # the spoken verses are iambic trimeters and are scanned; chanted and sung verses carry no meter.
            # A verse divided between speakers (591 and 591b; 753, 753a, 753b and 753c) is scanned whole and the
            # pattern divided.
            # In a lyric passage a line of the second voice that scans without doubt is a spoken trimeter.
            # A cry outside the verse (ἰώ μοί μοι), under six syllables, has no meter and is counted, not failed.
            texts = dict(d_lines)
            measures = {n: rec.pop("measure") for n, rec in drama.items() if "measure" in rec}
            order = [n for n, _ in d_lines]
            done: set = set()
            for k, n in enumerate(order):
                rec = drama[n]
                inside = rec["delivery"] == "lyric" and rec.pop("other_voice", False)
                if n in done or not (rec["delivery"] == "spoken" or inside):
                    continue
                if measures.get(n) == "none":
                    metre_flags["metre-declared-none"] += 1
                    continue
                words = texts[n].split()
                mx, mflags, mstarts = greek.scan_trimeter(words, quantities, detail=True, measure=measures.get(n, "trimeter"))
                rest = []                         # the other parts of a divided verse
                for nb in order[k + 1:]:
                    if not re.fullmatch(rf"{re.escape(n)}[a-z]", nb) or drama[nb]["delivery"] != rec["delivery"]:
                        break
                    rest.append(nb)
                if mx is None and rest:
                    parts = [words] + [texts[nb].split() for nb in rest]
                    mx, mflags, mstarts = greek.scan_trimeter([w for p in parts for w in p], quantities, detail=True,
                                                              measure=measures.get(n, "trimeter"))
                    if mx:
                        for nb, half in zip([n] + rest, greek.split_verse(mx, mstarts, [len(p) for p in parts[:-1]])):
                            drama[nb]["metre"] = half
                            if nb != n:
                                drama[nb].pop("other_voice", None)
                                done.add(nb)
                            if inside:
                                drama[nb]["delivery"] = "spoken"
                        metre_flags["metre-divided-verse"] += 1
                elif mx and not (inside and any(c == "metre-ambiguous" for c, _ in mflags)):
                    rec["metre"] = mx
                    if inside:
                        rec["delivery"] = "spoken"
                if inside and not rec.get("metre"):
                    continue                      # a line of the song after all
                if mx is None and len(greek._scan_units(words, quantities, set())) < 6:
                    metre_flags["metre-outside-the-verse"] += 1
                    continue
                if rec.get("metre"):
                    # counted after the second scan (below the token loop), when the lemmas are known
                    verse_scans[n] = ([nb for nb in rest if nb in done], mflags)
                    continue
                for cls, sample in mflags:
                    if cls in ("metre-no-fit", "metre-ambiguous"):
                        fail(cls, f"{n} {sample}")
                    else:
                        metre_flags[cls] += 1
            for rec in drama.values():
                rec.pop("other_voice", None)
    else:
        ed_probs = []
        ed = edition_lines(work_dir / m["edition"]["file"], book, first, last, m["edition"], ed_probs)
        for sample in ed_probs:
            fail("edition-correction-not-found", sample)
        units = []
        for n in range(first, last + 1):
            if n not in ed:
                fail("line-missing-in-edition", f"{book}.{n}")
            else:
                units.append((book, n, ed[n]))
    lang = m["language"]
    phon = PHON[lang]
    if hasattr(phon, "set_language"):     # one module serving two languages (Quenya and Sindarin)
        phon.set_language(lang)
    tb_fmt = m["treebank"].get("format", "agdt-cite") if m.get("treebank") else "none"
    tb_path = work_dir / m["treebank"]["file"] if m.get("treebank", {}) and m["treebank"].get("file") else None
    if tb_fmt == "agdt-cite":
        tb = treebank.load_lines(tb_path, book, first, last)
    elif tb_fmt == "ldt-stream":
        if m["treebank"].get("parts"):
            stream, cursor = treebank.load_parts(work_dir, m["treebank"]["parts"], book, first, last), 0
        else:
            stream, cursor = treebank.load_stream(tb_path, book, first, last), 0
    elif tb_fmt == "agdt-stream":
        # the whole AGDT file as one run of words: the treebank's line citations follow another print's
        # line division in the songs, so the words are matched in order, not line by line
        stream, cursor = treebank.load_agdt_stream(tb_path), 0
    elif tb_fmt == "conllu-verse":
        verses = treebank.load_conllu_verse(tb_path, m["treebank"]["token_prefix"], m["treebank"].get("verse_key", "Verso"),
                                            m["treebank"].get("match"))
    elif tb_fmt == "glaux":
        stream, cursor = treebank.load_glaux(tb_path, [str(x) for x in m["treebank"]["subdocs"]],
                                              m["treebank"].get("sentences")), 0
    elif tb_fmt == "keyed":
        # a corpus keyed by word: each edition token carries the corpus's identifier for its word (in the
        # field the manifest names, treebank.key), and the language module reads the corpus file into
        # {identifier: {form, lemma, postag, ref, extra?, lemma_missing?}} (pin 70)
        keyed = phon.load_treebank(tb_path, m["treebank"])
        keyed_key = m["treebank"].get("key", "ref")
    elif tb_fmt == "conllu-citation":
        cit = m["treebank"]["citation"]
        stream, cursor = treebank.load_conllu_citation([tb_path], cit["text"], cit["chapter"]), 0
        need = sum(t.get("w", 1) for g in glist for ln in g["lines"] if not isinstance(ln, str) for t in ln["tokens"])
        if need != len(stream):
            fail("treebank-word-count", f"edition carries {need} treebank words, treebank has {len(stream)}")
    tb_diffs = {str(d["at"]): d for d in (m.get("treebank") or {}).get("differences") or []}
    tb_diffs_used: set = set()
    tb_extra = {str(d["before"]): d for d in (m.get("treebank") or {}).get("extra") or []}
    tb_extra_used: set = set()
    by_hand: set = set()         # tokens that take no treebank word by declaration
    uncovered = 0                # lines outside every part of a treebank in parts
    lemma_set = {k for k, v in _curated_token_fields(work_dir, ("lemma", "morph"))[0].items() if len(v) == 2} if (m.get("treebank") or {}).get("parts") else set()
    # a tag the treebank left empty is a gap only until curated/ fills it
    morph_set = set(_curated_token_fields(work_dir, ("morph",))[0]) if tb_fmt in ("agdt-stream", "ldt-stream") else set()
    # Greek vowel lengths go by the lemma and tag as corrected in curated/ (μέχρι ἄν is not ἐάν), else the treebank's
    grc_lemmas = {}
    if lang == "grc":
        grc_lemmas, unread = _curated_token_fields(work_dir, ("lemma", "morph"))
        for f in unread:
            fail("curated-unparseable", f)
    prefix = m["prefix"]
    lines = []
    ntok = 0
    norm = NORMALIZE.get(m["edition"].get("normalize") or "", None)
    extra = {}
    if m.get("stress_prefixes"):
        extra["prefixes"] = yaml.safe_load((repo / m["stress_prefixes"]).read_text()) or {}
    if m.get("psilosis"):
        extra["psilosis"] = True            # Ionic Greek: no h in the restored reading (weft.greek.phonemize)

    if m.get("readings"):
        # Chinese: one reading table for exactly the characters the passage uses
        chars = {c for _, _, t in units for c in t if not c.isspace()}
        rd = m["readings"]
        quantities = chinese.load_readings(work_dir / rd["table"], work_dir / rd["variants"], chars)

    def lid(book, n):
        return f"{prefix}.{book}.{n}" if book is not None else f"{prefix}.{n}"

    for book, n, text in units:
        verse_line = n in verse_ids or (book, n) in verse_ids
        # a wide gap inside a verse line is the caesura: remember where the second half starts
        halves = re.split(r"\s{3,}", text.strip())
        caesura_at = len(halves[0].split()) if len(halves) == 2 else None
        printed_text = text
        text = " ".join(text.split())
        token_edition = ed_fmt == "weft-edition" and not isinstance(groups[book]["lines"][n - _first(groups[book])], str)
        raw = [] if ((ed_fmt in ("conllu", "morphgnt", "oshb") and not verse_line) or token_edition) else text.split()
        # a dash standing alone (a parenthesis, or the dash after a refrain) is punctuation, not a
        # word: it joins the word before it, or the word after it at the start of a line
        if lang == "grc":
            raw = split_greek_words(raw)
        merged: list[str] = []
        cz_merged = None                    # the caesura, counted in tokens after the merge below
        for k, t in enumerate(raw):
            if caesura_at is not None and cz_merged is None and k >= caesura_at and lang != "grc":
                cz_merged = len(merged) if k == caesura_at or not merged else cz_merged
            if re.fullmatch(r"[-–—]+[,.;:!?]*|[·;,.:!?]+|\(\?\)[,.;:!?]*", t):   # (?) is an editor's query on the word before
                if merged:
                    merged[-1] += "\u00a0" + t
                elif k + 1 < len(raw):
                    raw[k + 1] = t + "\u00a0" + raw[k + 1]
                continue
            merged.append(t)
        raw = merged
        if cz_merged is not None:
            caesura_at = cz_merged
        surfaces, puncts, leads = [], [], []
        equation = None
        if token_edition:
            g = groups[book]
            equation = g["lines"][n - _first(g)].get("equation")
            etoks = g["lines"][n - _first(g)].get("tokens") or []
            surfaces = [t["t"] for t in etoks]
            puncts, leads = [t.get("p") for t in etoks], [t.get("lead") for t in etoks]
        if ed_fmt == "oshb":
            surfaces = [r["word"] for r in verses[n]]
            puncts = [r.get("punct") for r in verses[n]]
            leads = [None] * len(surfaces)
            conllu_pairs = [{k: r[k] for k in ("lemma", "postag", "ref", "lexgloss", "strong", "prefixes", "silluq", "qere", "qere_unread", "perpetuum") if r.get(k)}
                            for r in verses[n]]
        if ed_fmt == "morphgnt":
            surfaces = [r["word"] for r in verses[n]]
            puncts = [r["text"][len(r["word"]):] or None for r in verses[n]]
            leads = [None] * len(surfaces)
            conllu_pairs = [{"lemma": r["lemma"], "postag": r["postag"], "ref": r["ref"]} for r in verses[n]]
        if ed_fmt == "conllu" and not verse_line:
            surfaces, puncts, conllu_pairs, leads = treebank.conllu_tokens(sents[n]["rows"], sents[n]["sent_id"])
        inner_quotes = isinstance(m.get("edition"), dict) and bool(m["edition"].get("quotes"))
        for t in raw:
            ml = LEAD.search(t)
            lead = ml.group(1) if ml else ""
            t = LEAD.sub("", t)
            if lang == "ang" and len(t) > 1 and t[0] == "'":   # a quotation inside a speech; Wēn' (elision) keeps its mark
                lead, t = lead + "'", t[1:]
            leads.append(lead or None)
            if inner_quotes and t.startswith("‘"):             # an inner speech, marked by edition.quotes
                leads[-1], t = lead + "‘", t[1:]
            mq = re.search(r"[,.;:!?]+'[\"”]?$", t) if lang == "ang" else re.search(r"[,.;:!?]*’[,.;:!?”]*$", t) if inner_quotes else None
            if mq:                                  # the close of an inner quotation goes with the punctuation
                puncts.append(mq.group(0)); surfaces.append(t[:mq.start()]); continue
            mt = TRAIL.search(t)
            puncts.append(mt.group(1) if mt else None)
            surfaces.append(TRAIL.sub("", t).rstrip("\u00a0") or t)   # the space a merged stop left behind
        if verse_line:
            # a verse the treebank leaves out: lemma, morphology and gloss are hand-annotated in curated/
            pairs, fl = [None] * len(surfaces), []
        elif ed_fmt in ("conllu", "morphgnt", "oshb"):
            pairs, fl = conllu_pairs, []
        elif tb_fmt == "agdt-cite":
            pairs, fl = treebank.reconcile(surfaces, tb.get(f"{book}.{n}", []))
            nxt_key = f"{book}.{n + 1}" if isinstance(n, int) else None
            # treebank.incomplete in the manifest names lines of which the treebank has only some words: borrowing
            # there would shift every line after it (Iliad 18.604)
            whole = f"{book}.{n}" not in (m["treebank"].get("incomplete") or [])
            if whole and any(f.startswith("count-mismatch") for f in fl) and nxt_key in tb:
                # the treebank cites a few words to the next line (Iliad 1.154, 1.526): borrow them
                # when that makes this line's words match, and take them from the next line
                tries = []
                for k in range(1, min(8, len(tb[nxt_key])) + 1):
                    p2, f2 = treebank.reconcile(surfaces, tb.get(f"{book}.{n}", []) + tb[nxt_key][:k])
                    if not any(f.startswith("count-mismatch") for f in f2):
                        tries.append((len(f2), k, p2, f2))
                if tries:
                    _, k, pairs, fl = min(tries, key=lambda x: x[:2])     # fewest form mismatches, then fewest words
                    fl = fl + [f"tb-line-borrow:{k} word(s) from line {n + 1}"]
                    tb[nxt_key] = tb[nxt_key][k:]
        elif tb_fmt == "conllu-verse":
            # group the verse's treebank tokens under each edition word: the treebank splits elisions
            # the edition prints as one word (Tant'è = Tant' + è), so take tokens until the letters match
            tb_toks = verses.get(n, [])
            letters = lambda x: re.sub(r"[^\w]", "", "".join(ch for ch in unicodedata.normalize("NFD", x.lower()) if not unicodedata.combining(ch)))
            tag = lambda w: w["upos"] + ("" if w["feats"] in ("_", "") else "|" + w["feats"])
            pairs, fl, j = [], [], 0
            for s_ in surfaces:
                want, got, grp = letters(s_), "", []
                while j < len(tb_toks) and len(got) < len(want):
                    grp.append(tb_toks[j]); got += letters(tb_toks[j]["form"]); j += 1
                if not grp or got != want:
                    fl.append(f"tb-form-mismatch: line {n}: {s_} vs {' '.join(t['form'] for t in grp) or '(none)'}")
                if not grp:
                    pairs.append(None); continue
                words = [w for t in grp for w in t["words"]]
                pairs.append({"lemma": " + ".join(w["lemma"] for w in words),
                              "postag": " + ".join(tag(w) for w in words),
                              "ref": ", ".join(t["ref"] for t in grp)})
            if j != len(tb_toks):
                fl.append(f"tb-token-count: line {n}: {len(tb_toks) - j} treebank tokens left over")
        elif tb_fmt == "ldt-stream" and not treebank.stream_covers(stream, book, n):
            pairs, fl = [None] * len(surfaces), [f"no-treebank-line:{book}.{n}"]
            if m["treebank"].get("parts"):
                # the manifest says which lines each part holds, so a line outside them is no surprise: it is counted, and its
                # words need their lemma and tag from curated/ (a word without them is still a failure, below)
                fl = []
                uncovered += 1
                by_hand |= {f"{lid(book, n)}.{k + 1}" for k in range(len(surfaces))} & lemma_set
        elif tb_fmt == "ldt-stream":
            # treebank.differences, as below: where the treebank spells a word otherwise it is matched under that
            # spelling; with take: false the treebank's words there (one or more) are passed over
            diffs = {k: d for k in range(len(surfaces)) if (d := tb_diffs.get(f"{lid(book, n)}.{k + 1}"))}
            asked = [w for k, s in enumerate(surfaces) for w in ([s] if k not in diffs else diffs[k]["treebank"].split())]
            cursor, moved = treebank.resync_line(asked, stream, cursor)
            pairs, fl, stretch = [], ([moved] if moved else []), []
            for k in range(len(surfaces) + 1):
                d = diffs.get(k)
                if k < len(surfaces) and (d is None or d.get("take", True)):
                    stretch.append(d["treebank"] if d else surfaces[k])
                    if d:
                        tb_diffs_used.add(f"{lid(book, n)}.{k + 1}")
                    continue
                if stretch:
                    p, f, cursor = treebank.reconcile_stream(stretch, stream, cursor)
                    pairs += p; fl += f; stretch = []
                if d:
                    skip = d["treebank"].split()
                    if [r["form"] for r in stream[cursor:cursor + len(skip)]] == skip:
                        cursor += len(skip)
                        tb_diffs_used.add(f"{lid(book, n)}.{k + 1}")
                    by_hand.add(f"{lid(book, n)}.{k + 1}")
                    pairs.append(None)
        elif tb_fmt == "glaux":
            pairs, fl, cursor = treebank.reconcile_stream(surfaces, stream, cursor)
        elif tb_fmt == "agdt-stream":
            # a word the treebank's text prints otherwise is declared in the manifest (treebank.differences:
            # {at, treebank, take}); it is matched under the treebank's form, and with take: false (the
            # treebank has another word there, not another spelling) it keeps no parse and is annotated by hand
            asked = list(surfaces)
            # (`treebank: ""` says the treebank has no word there at all)
            absent = []
            for k in range(len(asked)):
                d = tb_diffs.get(f"{lid(book, n)}.{k + 1}")
                if d and not d["treebank"]:
                    absent.append(k)
                    tb_diffs_used.add(f"{lid(book, n)}.{k + 1}")
                    by_hand.add(f"{lid(book, n)}.{k + 1}")
                elif d:
                    asked[k] = d["treebank"]
            asked = [w for k, w in enumerate(asked) if k not in absent]
            # words the treebank has and the edition lacks (a line its file repeats) are declared by the line
            # they stand before (treebank.extra: {before, words}) and passed over
            ex = tb_extra.get(str(lid(book, n)))
            if ex:
                skip = ex["words"].split()
                if [treebank._letters(r["form"]) for r in stream[cursor:cursor + len(skip)]] == [treebank._letters(w) for w in skip]:
                    cursor += len(skip)
                    tb_extra_used.add(str(lid(book, n)))
            cursor, moved = treebank.resync_line(asked, stream, cursor)
            pairs, fl, cursor = treebank.reconcile_stream(asked, stream, cursor)
            fl = ([moved] if moved else []) + fl
            for k in absent:
                pairs.insert(k, None)
            for k in range(len(pairs)):
                d = tb_diffs.get(f"{lid(book, n)}.{k + 1}")
                if d and pairs[k] is not None:
                    tb_diffs_used.add(f"{lid(book, n)}.{k + 1}")
                    if not d.get("take", True):
                        pairs[k] = None
                        by_hand.add(f"{lid(book, n)}.{k + 1}")
        elif tb_fmt == "conllu-citation":
            pairs, fl = [], []
            for et in etoks:
                k = et.get("w", 1)
                rows, cursor = stream[cursor:cursor + k], cursor + k
                if len(rows) < k:
                    pairs.append(None); continue
                feats = lambda r: r["upos"] + ("" if r["feats"] in ("_", "") else "|" + r["feats"])
                pairs.append({"lemma": " + ".join(r["lemma"] for r in rows),
                              "postag": " + ".join(feats(r) for r in rows),
                              "ref": ", ".join(r["ref"] for r in rows)})
                # sensor: the treebank's word should be recognizably the printed one; sandhi changes
                # word ends, so compare the first three letters of the unaccented forms
                sn = lambda x: sanskrit.strip_accents(x).lstrip("'’").replace("ṃ", "m").replace("ḷ", "ḍ")
                said, tbw = sn(et["n"]), sn("".join(r["unsandhied"] for r in rows))
                k3 = max(1, min(3, len(said) - 1, len(tbw) - 1))   # word ends change in sandhi
                fused = k > 1 and (said[:1] == tbw[:1] or (said[:1] in "aāiīuūeo" and tbw[:1] in "aāiīuūeo"))
                if said[:k3] != tbw[:k3] and not fused and not (said.startswith("gne") and tbw.startswith("agne")):
                    fl.append(f"treebank-form-mismatch: {et['n']} vs {tbw}")
        elif tb_fmt == "keyed":
            # look each token up by its identifier; a token without a row is reported as no-treebank-word
            # below, a row whose form differs from the edition's as form-mismatch, a row without a lemma
            # as treebank-lemma-missing (the core names for what the Oracc and TLA modules once named)
            pairs, fl = [], []
            for et, s_ in zip(etoks, surfaces):
                row = keyed.get(et.get(keyed_key) or "")
                pairs.append(row)
                if row and row.get("form") != s_:
                    fl.append(f"form-mismatch:{row.get('ref')}: edition {s_}, treebank {row.get('form')}")
                if row and row.get("lemma_missing"):
                    fl.append(f"treebank-lemma-missing:{row.get('ref')} {s_}")
        else:
            pairs, fl = [None] * len(surfaces), []
        for f in fl:
            fail(f.split(":", 1)[0], f"{book}.{n} {f.split(':', 1)[1]}")
        toks = []
        line_marks = {}
        for i, (s, p, lead, w) in enumerate(zip(surfaces, puncts, leads, pairs), start=1):
            tok: dict = {"id": f"{lid(book, n)}.{i}", "surface": s}
            if norm:
                ns = norm(s)
                # a length correction from the table shows in the spelling too, not only the sound
                if lang == "ang" and quantities and ns.lower() in quantities:
                    fixed = quantities[ns.lower()]
                    ns = fixed[0].upper() + fixed[1:] if ns[:1].isupper() else fixed
                if ns != s:
                    tok["printed"] = s
                    tok["surface"] = s = ns
            if caesura_at is not None and i == caesura_at + 1:
                tok["caesura"] = True
            if token_edition and etoks[i - 1].get("caesura"):
                tok["caesura"] = True
            if token_edition:
                et = etoks[i - 1]
                if g.get("alphabet"):
                    runes, missing = runic.to_runes(s, g["alphabet"])
                    tok["script"] = runes
                    if missing:
                        fail("rune-missing", f"{book}.{n} {s} {missing}")
                if et.get("n"):
                    tok["norm"] = et["n"]
                if et.get("m"):
                    tok["metre_form"] = et["m"]
                # language hook: extra token fields (a generated script row, a reading) from the module
                tf_surface = s
                if hasattr(phon, "token_fields"):
                    fields, tfails = (phon.token_fields(s, et, g, tb_row=w) if tb_fmt == "keyed"
                                      else phon.token_fields(s, et, g))
                    tok.update(fields)
                    for cls, sample in tfails:
                        fail(cls, f"{book}.{n} {sample}")
            if verse_line and n in verse_say:
                w_say = verse_say[n][i - 1].strip(",.;:!?()")
                if w_say != s:
                    tok["norm"] = w_say
            if lead:
                tok["lead"] = lead
            if p:
                tok["punct"] = p
            if w:
                tok["lemma"] = w["lemma"]
                tok["morph"] = w["postag"]
                tok["tb"] = w.get("ref") or f"{w['sentence']}/{w['word']}"
                if w.get("extra"):
                    tok.update(w["extra"])          # fields only one keyed corpus has (Oracc's sense and morphemes)
                if w.get("qere"):
                    # Ketiv in the text, Qere in the margin: the reading is sounded, the writing is shown
                    tok["norm"] = w["qere"]
                    tok["prov"] = {"sound": "from the Qere perpetuum: the divine name is written with the vowels of the word read in its place, and the reading is sounded"
                                   if w.get("perpetuum") else "from the Qere (the margin reading); the surface is the Ketiv, the consonants as written"}
                if w.get("enclitic"):
                    tok["enclitic"] = w["enclitic"]
                for k in ("prefixes", "lexgloss", "strong"):
                    if w.get(k):
                        tok[k] = w[k]
                if w.get("tbgloss"):
                    tok["gloss"] = w["tbgloss"]
                # indeclinables (adverb, conjunction, particle, preposition, interjection) rightly
                # carry no inflection; an empty tag on anything that declines or conjugates is a gap
                if tb_fmt in ("agdt-cite", "agdt-stream", "ldt-stream", "glaux") and w["postag"][1:].strip("-") == "" and w["postag"][0] not in INDECLINABLE and tok["id"] not in morph_set:
                    fail("morph-empty-declinable", f"{book}.{n} {s} ({w['postag']})")
            elif tb_fmt != "none" and not verse_line and tok["id"] not in by_hand:
                fail("no-treebank-word", f"{book}.{n} {s}")
            snd = {}
            lexq = None
            if lang == "grc":
                said = tok.get("norm", s)        # a respelled word (a papyrus letter) takes its lengths from the usual spelling
                bare_s = greek.normalize_elision(said).rstrip("’")
                cut = greek.normalize_elision(said).endswith("’")    # elided: its ending is not in the word
                _, qhit = greek.apply_quantity(bare_s, quantities)
                # one spelling with two lengths (epic ἵκοντο, long by its augment or without one): a table may give
                # this word's own lengths under its id, before the form's
                own = quantities.get(tok["id"])
                # a long α, ι, υ the spelling does not show: the hand table first, then the lemma's LSJ
                # headword, then the length its declension gives the ending (pin 17); what none knows stays short
                q_lemma = grc_lemmas.get(tok["id"], {}).get("lemma") or tok.get("lemma")
                if own:
                    lexq = own_lengths[tok["id"]] = unicodedata.normalize("NFC", own)
                elif not qhit and q_lemma:
                    q_morph = grc_lemmas.get(tok["id"], {}).get("morph") or tok.get("morph")
                    q_morph = greek.elided_tag(q_morph) if cut else q_morph
                    lexq = greek.quantity_from_lexicon(bare_s, q_lemma, quantity_dialect, tok.get("lemma"), q_morph)
                    from_ending = bool(lexq and greek.ending_quantity(bare_s, q_lemma, q_morph, quantity_dialect))
                if own or not qhit:
                    mk_key = unicodedata.normalize("NFC", bare_s.lower())
                    mk = lexq.lower() if lexq else None
                    line_marks[mk_key] = mk if line_marks.get(mk_key, mk) == mk else None
                qsrc["table" if own or qhit else "lexicon" if lexq else "unmarked" if greek.unmarked_dichrona(bare_s) else "none-needed"] += 1
            table = quantities
            say = tok.get("norm", s)          # runic: sound comes from the normalized form
            if lang == "lat" and tok["id"] in quantities:
                # a form that is two words (terra, terrā): a table may give this token's own lengths under its id
                say = own_lengths[tok["id"]] = quantities[tok["id"]]
                table = {unicodedata.normalize("NFC", say.lower()): say}      # and not the form's
            if lexq:
                say = said.replace(bare_s, lexq) if bare_s in said else lexq
                if own:
                    table = {}                                       # and not the form's
            if ed_fmt == "weft-edition" and groups[book].get("dialect"):
                extra["dialect"] = groups[book]["dialect"]
            # pointed Hebrew or Aramaic without cantillation (a prayer book): the stress is declared, the
            # edition's stress_default (syllables from the end) unless the token gives its own `stress`
            hint = {}
            if token_edition and lang in ("hbo", "arc") and (et.get("stress") or edition.get("stress_default")):
                hint = {"stress": et.get("stress") or edition["stress_default"]}
            # a module that reads its token's context gets the edition token, its group and its printed
            # surface as arguments (WANTS_TOKEN; pin 58), not through a module global
            tokctx = {"etok": et, "group": g, "surface": tf_surface} if token_edition and getattr(phon, "WANTS_TOKEN", False) else {}
            for k_s, scheme in enumerate(m["schemes"]):
                r = phon.phonemize(say, scheme, table, **extra, **hint, **tokctx,
                                   **({"silluq": True} if w and w.get("silluq") else {}))
                snd[scheme] = {"ipa": r["ipa"], "respell": r["respell"]}
                if re.fullmatch(r"[.\u00a0 …]+", s):        # a printed gap (dots for lost letters): nothing to say
                    snd[scheme] = {"ipa": "…", "respell": "…"}
                if k_s == 0:
                    first_syllables = r.get("syllables", 0)
            if lang == "ja":
                tok["morae"] = first_syllables
            tok["sound"] = snd
            if lang == "grc" and (own or qhit):
                tok["prov"] = {"sound": f"weft.greek {greek.VERSION} + quantity table"}
            elif lang == "grc" and lexq:
                # agreement with the hand tables, measured 2026-10-30: 36 of 38 forms (the two misses are
                # endings LSJ cannot give), so a judgment, not a certainty (hard rule 2)
                tok["prov"] = {"sound": f"weft.greek {greek.VERSION} + vowel length from LSJ ({q_lemma}) and the "
                                         + ("declension of its ending (Smyth)" if from_ending else "first declension")}
                tok["conf"] = {"sound": 0.8}
            if lang == "lzh":
                tr = phon.phonemize(s, "tang", quantities, **tokctx)
                tok["tone"] = tr.get("tone")
                tok["final"] = tr.get("final")
                if tr.get("via"):
                    tok["prov"] = {"sound": f"Tang reading from the glyph variant {tr['via']}"}
                    fail("reading-from-variant", f"{n} {s}->{tr['via']}")
                if tr["respell"] == "?":
                    fail("reading-missing", f"{n} {s}")
            if lang == "lat" and not r["known"] and re.search(r"\w", s):     # a printed gap has no vowels to know
                # stress depends on vowel length: a word missing from the table is a guess
                tok["prov"] = {"sound": f"weft.latin {latin.VERSION}, quantity unknown"}
                fail("quantity-unknown", f"{book}.{n} {s}")
            toks.append(tok)
            ntok += 1
        line_rec = {
            "id": lid(book, n),
            "cite": f"{m['urn']}.{m['edition']['id']}:" + (f"{book}.{n}" if book is not None else f"{n}"),
            **({"stanza": book} if ed_fmt == "stanza-text" else {}),
            **({"stanza_title": f"Stanza {book} · {speakers[book]}"} if ed_fmt == "stanza-text" and speakers.get(book) else {}),
            **({"stanza": book, "stanza_title": groups[book]["title"]} if ed_fmt == "weft-edition" else {}),
            # a play: the part it stands in, the speaker on the first line of each speech, and how the
            # line is delivered (spoken, chanted or sung)
            **({k: v for k, v in drama[n].items() if v not in (False, None)} if ed_fmt == "tei-drama" else {}),
            **line_marks_ed.get((str(book), n), {}),
            **({"stanza": ed_sect[n][0], "stanza_title": f"{ed_sect[n][0]}. {heading_case(ed_sect[n][1])}"}
               if ed_fmt == "verse-text" and ed_sect.get(n, ("", ""))[0] else {}),
            # a section may carry an image of its own (a tapestry scene, a manuscript page), shown above it
            # section-level fields carried on the section's first line: an image, and for the Yijing
            # the hexagram (six digits, bottom line first, 1 = unbroken) and its trigrams
            **({k: groups[book][k] for k in ("figure", "hexagram", "trigrams") if groups[book].get(k)}
               if ed_fmt == "weft-edition" and n == 1 else {}),
            "text": text,
            "tokens": toks,
            **({"verse": True} if verse_line else {}),
        }
        if equation:
            # a displayed equation: MathML from its TeX for the page, and the words a reader says for it
            # (say) sounded in each scheme, so the equation has a sound row and a gloss row like a word
            line_rec["equation"] = equation_record(equation, phon, m["schemes"], quantities)
        if lang == "ja" and toks:
            # Japanese verse counts morae; the first scheme is the as-first-spoken reading
            line_rec["metre"] = f"{sum(t.get('morae', 0) for t in toks)} morae"
        if lang == "grc" and m.get("metre") == "hexameter" and toks:
            # dactylic hexameter scanned from the printed words; the licenses it used (lengthening,
            # synizesis, correption...) are features of the verse, kept as telemetry, not failures
            (hx, hflags, corr), against = scan_marked(
                lambda q: greek.scan_hexameter(text.split(), q, detail=True), quantities, line_marks)
            if against:
                fail("vowel-length-against-metre", f"{book}.{n} {against}")
            if hx:
                line_rec["metre"] = hx
            for cls, sample in hflags:
                if cls in ("metre-no-fit", "metre-ambiguous"):
                    fail(cls, f"{book}.{n} {sample}")
                else:
                    metre_flags[cls] += 1
            # the scan counts the printed words; it names its correptions by their index among them
            if len(text.split()) == len(toks):
                correption = set(corr)
            else:
                correption = set()
                fail("phrase-words-differ-from-tokens", f"{book}.{n} {len(text.split())} words, {len(toks)} tokens")
        elif lang == "grc" and ed_fmt == "weft-edition" and toks and groups[book].get("metre"):
            # a section of a Weft edition declares its measure: one name for every line (`elegiac` alternates
            # hexameter and pentameter, `sapphic` runs three Sapphic lines and an adonic), or a list, one name
            # per line, for a fragment that begins inside a couplet or a stanza; a null entry is a line with no
            # meter row. The scan is weft.greek.scan_line; a declared line that does not fit is a failure.
            gm = groups[book]["metre"]
            if n == 1 and isinstance(gm, list) and len(gm) != len(groups[book]["lines"]):
                fail("metre-list-length", f"{book}: {len(gm)} measures, {len(groups[book]['lines'])} lines")
            kind = line_measure(gm, n)
            correption = set()
            if kind:
                (hx, hflags, corr), against = scan_marked(
                    lambda q: greek.scan_line(text.split(), kind, q, detail=True), quantities, line_marks)
                if against:
                    fail("vowel-length-against-metre", f"{book}.{n} {against}")
                if hx:
                    line_rec["metre"] = hx
                    metre_kinds[kind.split("+")[0].split("-")[0]] += 1
                for cls, sample in hflags:
                    if cls in ("metre-no-fit", "metre-ambiguous", "metre-unknown"):
                        fail(cls, f"{book}.{n} {sample}")
                    else:
                        metre_flags[cls] += 1
                if len(text.split()) == len(toks):
                    correption = set(corr)
        else:
            correption = set()
        # Latin: the whole work in hexameters (manifest), or a section of a Weft edition with its own measure,
        # as for Greek: one name, or a list with one name per line (latin.scan_line names the measures)
        lat_kind = m.get("metre") if lang == "lat" and m.get("metre") == "hexameter" else None
        if lang == "lat" and ed_fmt == "weft-edition" and groups[book].get("metre"):
            gm = groups[book]["metre"]
            if n == 1 and isinstance(gm, list) and len(gm) != len(groups[book]["lines"]):
                fail("metre-list-length", f"{book}: {len(gm)} measures, {len(groups[book]['lines'])} lines")
            lat_kind = line_measure(gm, n)
        if lat_kind and toks:
            # the scan reads each token's lemma and morphology, from the treebank or, where the overlay sets
            # them, from curated/; the licenses it used are telemetry, as for Greek
            if lat_overlay is None:
                lat_overlay, unread = _curated_token_fields(work_dir, ("lemma", "morph", "enclitic"))
                for f in unread:
                    fail("curated-unparseable", f)
            words = text.split()
            if len(words) != len(toks) and ed_fmt != "weft-edition":
                words = [t["surface"] for t in toks]       # a dash standing between two words is no word of the verse
            ltoks = [{**t, **lat_overlay.get(t["id"], {})} for t in toks] if len(words) == len(toks) else []
            if toks and not ltoks:
                fail("phrase-words-differ-from-tokens", f"{book}.{n} {len(words)} words, {len(toks)} tokens")
            # a form the edition gives its own lengths (vēnit beside venit) is scanned with them
            own = {unicodedata.normalize("NFC", t["surface"].lower()): (own_lengths.get(t["id"]) or t["norm"]).lower()
                   for t in ltoks if t.get("norm") or t["id"] in own_lengths}
            if m.get("metre") == "hexameter":      # a half-line, or a line that runs on into the next (the manifest names them)
                lat_kind = (m.get("line_metres") or {}).get(f"{book}.{n}", lat_kind)
            lx, lflags = latin.scan_line(words, lat_kind, {**quantities, **own} if own else quantities,
                                         [t.get("lemma") for t in ltoks], [t.get("morph") for t in ltoks],
                                         [t.get("enclitic") for t in ltoks])
            if lx:
                line_rec["metre"] = lx
                if ed_fmt == "weft-edition":
                    metre_kinds[re.split(r"[-+~]", lat_kind)[0]] += 1
            for cls, sample in lflags:
                if cls in ("metre-no-fit", "metre-ambiguous", "metre-unknown"):
                    fail(cls, f"{book}.{n} {sample}")
                else:
                    metre_flags[cls] += 1
        if lang == "grc" and toks:
            # the line spoken whole (pin 18): elision and clitics linked, correption from the scan
            line_rec["phrase"], links = greek.connected(toks, m["schemes"], correption)
            phrase_links.update({k: v for k, v in links.items() if v})
        if lang == "ell" and toks:
            line_rec["phrase"], links = greek.connected_modern(toks)
            phrase_links.update({k: v for k, v in links.items() if v})
        if token_edition and toks and hasattr(phon, "line_metre"):
            # language hook: meter computed from the line's tokens, with its own failure classes
            m_str, mfails = phon.line_metre(etoks, edition)
            if m_str is False:            # the hook says this line has no meter (prose)
                line_rec.pop("metre", None)
            elif m_str:
                line_rec["metre"] = m_str
            for cls, sample in mfails:
                fail(cls, f"{book}.{n} {sample}")
        eline = groups[book]["lines"][n - _first(groups[book])] if ed_fmt == "weft-edition" else None
        if isinstance(eline, dict) and eline.get("yomi"):
            # a whole-line reading aloud, e.g. kanbun read in Japanese word order (yomikudashi)
            line_rec["reading"] = eline["yomi"]
        if token_edition and toks and hasattr(phon, "line_checks"):
            # language hook: sensors that compare the line against its source (spelling, marks)
            for cls, sample in phon.line_checks(text, etoks, edition):
                fail(cls, f"{book}.{n} {sample}")
        if token_edition and toks and (edition.get("ocr_check") or {}).get("pages"):
            # core sensor: an edition transcribed from scans, checked line by line against the hOCR (pin 63)
            from . import ocr as _ocr
            for cls, sample in _ocr.hocr_check(etoks, edition):
                fail(cls, f"{book}.{n} {sample}")
        if lang == "san" and toks:
            ns = [et["n"] for et in etoks]
            # sensor 1: the hand-entered transliteration must spell the printed Devanagari
            deva_iast, marks = sanskrit.devanagari(text)
            said = sanskrit.strip_accents("".join(ns)).replace("'", "")
            if deva_iast.replace("'", "") != said:
                fail("translit-mismatch", f"{book}.{n} {deva_iast} vs {said}")
            # sensor 2: raised pitch written as acutes must match the manuscript's accent strokes
            decoded = sanskrit.decode_marks(marks)
            written = sanskrit.accents_from_words(ns)
            if len(decoded) != len(written):
                fail("syllable-count-mismatch", f"{book}.{n} {len(decoded)} vs {len(written)}")
            else:
                sy_word = [w for w in ns for _ in range(sanskrit.phonemize(w)["syllables"])]
                for k, (d, wr) in enumerate(zip(decoded, written)):
                    if (d == "U") != (wr == "U"):
                        fail("accent-mismatch", f"{book}.{n} syllable {k + 1} ({sy_word[k]}): strokes say {d}, written {wr or '-'}")
            starts = [k for k, et in enumerate(etoks) if et.get("caesura")]
            pattern, sizes = sanskrit.metre([et.get("m") or et["n"] for et in etoks], starts)
            line_rec["metre"] = pattern
            want = (edition.get("metre") or {}).get("pada")
            for k, size in enumerate(sizes):
                if want and size != want:
                    # the Rigveda often counts a syllable its written form lost (ī́ḍyo read ī́ḍiyo)
                    fail("pada-syllables-short" if size < want else "pada-syllables-long", f"{book}.{n} pāda {k + 1}: {size}")
        if lang == "lzh" and toks and not token_edition:
            # Tang level/oblique tones and rhyme: regulated verse only (Li Bai); a Weft edition of
            # Chinese prose-verse sets its own meter or none
            # regulated verse: level (○) or oblique (●) tone per syllable, and the rhyme of the last
            pattern = "".join("○" if t.get("tone") == "level" else "●" for t in toks)
            line_rec["metre"] = f"{pattern} · rhyme -{toks[-1].get('final', '?')}"
        if norm:
            line_rec["text"] = " ".join(((t.get("lead") or "") + t["surface"] + (t.get("punct") or "")) for t in toks)
            line_rec["printed"] = printed_text
        lines.append(line_rec)
        if n in verse_scans or any(n in rest for rest, _ in verse_scans.values()):
            verse_marks[n] = line_marks

    for k in sorted(k for k in set(tb_diffs) - tb_diffs_used if tb_fmt != "ldt-stream" or k.startswith(f"{prefix}.{book}.")):   # one poem's list serves every book
        fail("treebank-difference-unused", k)
    for k in sorted(set(tb_extra) - tb_extra_used):
        fail("treebank-extra-unused", k)
    by_n = dict(zip((u[1] for u in units), lines)) if verse_scans else {}
    for n, (rest, flags) in verse_scans.items():
        # a play's spoken verses once more, with the lengths the lemmas give: an anceps whose vowel is long is
        # marked long. The first scan stands where the lengths would break the verse.
        parts = [by_n[x]["text"].split() for x in [n] + rest]
        marks = dict(verse_marks.get(n, {}))
        for half in rest:
            for k, v in verse_marks.get(half, {}).items():
                marks[k] = v if marks.get(k, v) == v else None
        (mx, mflags, mstarts), against = scan_marked(lambda q: greek.scan_trimeter(
            [w for p in parts for w in p], q, detail=True, measure=measures.get(n, "trimeter")), quantities, marks)
        if against:
            fail("vowel-length-against-metre", f"{n} {against}")
        for x, pattern in zip([n] + rest, greek.split_verse(mx, mstarts, [len(p) for p in parts[:-1]])):
            by_n[x]["metre"] = pattern
        for cls, sample in mflags:
            if cls in ("metre-no-fit", "metre-ambiguous"):
                fail(cls, f"{n} {sample}")
            else:
                metre_flags[cls] += 1
    gen = {
        "work": m["work"],
        "pipeline": {"weft": __version__, phon.__name__.rsplit(".", 1)[-1]: phon.VERSION},
        "layers": {
            "text": {"src": m["edition"]["id"]},
            **({"gloss": {"src": m["treebank"]["id"] + " (MISC Gloss)"}, "metre": {"src": f"weft.chinese {chinese.VERSION}: Tang tones"}}
               if lang == "lzh" and m.get("treebank") else {}),
            **({"lemma": {"src": m["treebank"]["id"] + (" (homograph numbers stripped)" if tb_fmt == "ldt-stream" else "")},
                "morph": {"src": m["treebank"]["id"]}} if tb_fmt != "none" else
               {"lemma": {"src": "none: no treebank; hand annotation in curated/"},
                "morph": {"src": "none: no treebank; hand annotation in curated/"}}),
            "sound": {"src": f"weft.{phon.__name__.rsplit('.', 1)[-1]} {phon.VERSION}" + (" + quantity table" if lang == "lat" else "")
                      + (", from the normalized form" if ed_fmt == "weft-edition" else "")},
            **({"script": {"src": f"weft.runic {runic.VERSION}: generated from the transliteration"}} if ed_fmt == "weft-edition" and lang == "runic" else {}),
            **({"translit": {"src": "Weft edition: hand-entered accented IAST, checked against the Devanagari and its accent strokes"},
                "metre": {"src": f"weft.sanskrit {sanskrit.VERSION}: syllable weight across the line"}} if lang == "san" else {}),
        },
        "lines": lines,
    }
    if hasattr(phon, "LAYERS"):
        gen["layers"].update(getattr(phon, "KEYED_LAYERS", phon.LAYERS) if tb_fmt == "keyed" else phon.LAYERS)
    if hasattr(phon, "VERSE_LAYER") and any(ln.get("metre") for ln in gen["lines"]):
        gen["layers"]["metre"] = phon.VERSE_LAYER
    if lang == "grc" and m.get("metre") == "hexameter":
        gen["layers"]["metre"] = {"src": f"weft.greek hexameter scanner {greek.SCANNER_VERSION}"}
    if lang == "grc" and metre_kinds:
        gen["layers"]["metre"] = {"src": f"weft.greek scanner {greek.SCANNER_VERSION}, the measure declared line by line in the edition ("
                                         + ", ".join(sorted(metre_kinds)) + ")"}
    if lang == "grc" and m.get("metre") == "trimeter":
        gen["layers"]["metre"] = {"src": f"weft.greek trimeter scanner {greek.TRIMETER_VERSION}"
                                         + (f" and tetrameter scanner {greek.TETRAMETER_VERSION}" if m["edition"].get("metres") else "") + ": spoken verses only"}
    if lang == "lat" and m.get("metre") == "hexameter":
        gen["layers"]["metre"] = {"src": f"weft.latin hexameter scanner {latin.SCANNER_VERSION}"}
    if lang == "lat" and metre_kinds:
        gen["layers"]["metre"] = {"src": f"weft.latin scanner {latin.SCANNER_VERSION}, the measure declared in the edition ("
                                         + ", ".join(sorted(metre_kinds)) + ")"}
    if lang == "ell":
        gen["layers"]["phrase"] = {"src": f"weft.greek connected speech, {greek.MODERN}"}
    if lang == "grc":
        gen["layers"]["phrase"] = {"src": f"weft.greek connected speech {greek.CONNECTED_VERSION}"}
    stem = ("inscriptions" if "inscriptions" in (yaml.safe_load((work_dir / m["edition"]["file"]).read_text()) or {}) else "sections") if ed_fmt == "weft-edition" else "lines" if book is None and ed_fmt != "stanza-text" else {"stanza-text": "stanzas", "verse-text": "lines"}.get(ed_fmt) or (
        f"chapter{book:02d}" if ed_fmt in ("conllu", "morphgnt", "oshb") else f"book{book:02d}")
    (work_dir / "gen").mkdir(exist_ok=True)
    out = work_dir / "gen" / f"{stem}.yaml"
    header = "# Generated by `weft draft`. Do not edit. Corrections go in curated/.\n"
    out.write_text(header + yaml.dump(gen, allow_unicode=True, sort_keys=False, width=200,
                                      default_flow_style=None))
    # sensor (pin 47): a Greek treebank lemma that is not an LSJ headword is most likely not a Greek word at
    # all (GLAUx's automatic parses invent some: ταραχθαίνω, κροκύφω). A lemma already corrected in curated/
    # is not reported. Without the headword list on this machine the sensor says it was skipped.
    sensors_skipped = []
    if lang == "grc" and qsrc and lexica_marks_missing():
        sensors_skipped.append("vowel length from LSJ: no LSJ quantity list on this machine (run weft lexica); "
                               "long α, ι, υ that no hand table lists are read short")
    if lang == "grc" and m.get("treebank") and tb_fmt == "glaux":      # automatic parses only; AGDT is by hand
        from . import lexica
        hw = lexica.lsj_headwords()
        if hw is None:
            sensors_skipped.append("lemma-not-in-lexicon: no LSJ headword list on this machine (run weft lexica)")
        else:
            fixed = set()
            for cf in sorted((work_dir / "curated").glob("*.yaml")) if (work_dir / "curated").is_dir() else []:
                for cs in yaml.safe_load(cf.read_text(encoding="utf-8")) or []:
                    fixed.update(k for k, v in (cs.get("set") or {}).items() if isinstance(v, dict) and "lemma" in v)
            for line_rec in lines:
                for tok in line_rec.get("tokens", []):
                    lem = tok.get("lemma") or ""
                    # names and adverbs are left out: LSJ omits many names and files an adverb under its
                    # adjective (μόνον under μόνος); a real word LSJ lacks is declared in data/grc_lemma_ok.yaml
                    if (not lem or tok["id"] in fixed or lem[:1].isupper() or (tok.get("morph") or "").startswith(("PROPN", "ADV", "d-"))
                            or lem in lexica.grc_lemma_ok()):
                        continue
                    if lexica.bare_grc(lem) and lexica.bare_grc(lem) not in hw:
                        fail("lemma-not-in-lexicon", f"{tok['id']} {lem}")
    report = {
        "run": {"weft": __version__, **({"sections": [u[0] for u in units if u[1] == 1]} if ed_fmt == "weft-edition"
                                          else {"stanzas": pilot["stanzas"]} if ed_fmt == "stanza-text"
                                          else {"lines": f"{first}-{last}"} if ed_fmt == "verse-text"
                                          else {"lines": f"{units[0][1]}-{units[-1][1]}"} if ed_fmt == "tei-drama"
                                          else {"book": book, "lines": f"{first}-{last}"})},
        "counts": {"lines": len(lines), "tokens": ntok},
        "failures": dict(failures),
        **({"lines_without_treebank": uncovered} if uncovered else {}),      # as the manifest's treebank.parts say
        **({"metre_licences": dict(metre_flags)} if metre_flags else {}),
        **({"metre_lines": dict(metre_kinds)} if metre_kinds else {}),
        **({"sensors_skipped": sensors_skipped} if sensors_skipped else {}),
        **({"quantity_sources": dict(qsrc)} if qsrc else {}),
        **({"phrase_links": dict(phrase_links)} if phrase_links else {}),
        "samples": samples,
        "failure_rate": {k: round(v / max(ntok, 1), 3) for k, v in failures.items()},
        "shift_left": [k for k, v in failures.items() if v / max(ntok, 1) > 0.15],
        "predicted_gaps": m.get("predicted_gaps", []),
    }
    (work_dir / "gen" / f"{stem}.run.yaml").write_text(
        yaml.dump(report, allow_unicode=True, sort_keys=False, width=200))
    for extra in (more if ed_fmt in ("conllu", "morphgnt", "oshb", "tei") else []):
        r2 = run(work_dir, extra.get("chapter") or extra["book"], extra["first"], extra["last"])
        report["counts"] = {k: report["counts"][k] + r2["counts"][k] for k in report["counts"]}
        for k, v in r2["failures"].items():
            report["failures"][k] = report["failures"].get(k, 0) + v
    return report
