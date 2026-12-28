"""Shared helpers for the Homer book tools (tools/homer). Everything is keyed by work and book number.

What is published lives in texts/<work>/. What is not lives in one folder per book, <work folder>/<work>-bookNN/, with
ws/ (worksheets), spec/ (the annotation), tr/ (the translations cut into units), al/ (the alignment) and audit/ (reports).
The work folder is private/homer/ in this repository, which git ignores; the environment variable HOMER_WORK names another.

Every script takes `BOOK [...] [--work homer-iliad|homer-odyssey]`; the Iliad is the default."""
from __future__ import annotations
import json, os, pathlib, re, sys, unicodedata
import yaml

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
WORK = pathlib.Path(os.environ.get("HOMER_WORK") or REPO / "private" / "homer").resolve()
sys.path.insert(0, str(REPO / "pipeline"))


def args(n_extra: int = 0, usage: str = ""):
    """BOOK [extra...] [--work homer-iliad]"""
    a = sys.argv[1:]
    work = "homer-iliad"
    if "--work" in a:
        i = a.index("--work"); work = a[i + 1]; del a[i:i + 2]
    if len(a) < 1 + n_extra:
        sys.exit(f"usage: {pathlib.Path(sys.argv[0]).name} BOOK {usage} [--work homer-iliad|homer-odyssey]")
    return work, int(a[0]), a[1:]


def wdir(work): return REPO / "texts" / work
def bdir(work, book):
    d = WORK / f"{work}-book{book:02d}"
    for s in ("ws", "spec", "audit", "tr", "al"):
        (d / s).mkdir(parents=True, exist_ok=True)
    return d
def load(path): return yaml.load(pathlib.Path(path).read_text(), Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))
def manifest(work): return load(wdir(work) / "manifest.yaml")
_GEN = {}
def gen(work, book):
    """the drafted lines of one book (read once: the file is large and the YAML reader slow)"""
    if (work, book) not in _GEN:
        _GEN[(work, book)] = load(wdir(work) / "gen" / f"book{book:02d}.yaml")["lines"]
    return _GEN[(work, book)]
def published(work, but=None):
    """the numbers of the drafted books, leaving one out"""
    return [n for f in sorted((wdir(work) / "gen").glob("book*.yaml")) if not f.name.endswith(".run.yaml") and (n := int(f.stem[4:])) != but]
def quantities(work):
    q, m = {}, manifest(work)
    for f in ([m["quantities"]] if isinstance(m["quantities"], str) else m["quantities"]): q.update(load(REPO / f) or {})
    return q
def credit(d):
    """who made the annotation and the alignment, in the words that are published with them: BD/by.yaml"""
    p = d / "by.yaml"
    if not p.exists(): sys.exit(f"write {p}: who annotated, aligned and checked this book (README.md, step 3)")
    return load(p)
def quote(s): return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def curated(work, skip_book=None, only_book=None):
    """id -> merged curated fields, from every curated file (optionally leaving one book's file out)."""
    out = {}
    for f in sorted((wdir(work) / "curated").glob("*.yaml")):
        if skip_book and f.name == f"book{skip_book:02d}.yaml": continue
        if only_book and f.name != f"book{only_book:02d}.yaml": continue
        for cs in load(f) or []:
            for k, v in (cs.get("set") or {}).items():
                out.setdefault(k, {}).update(v)
    return out


def bare(s: str) -> str:
    """lower case, no accents or breathings, elision mark kept as ʼ"""
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return s.replace("\u2019", "ʼ").replace("'", "ʼ").replace("ς", "σ")


POS = {"n": "noun", "v": "verb", "t": "participle", "a": "adj", "d": "adv", "l": "article", "g": "particle", "c": "conj",
       "r": "prep", "p": "pron", "m": "numeral", "i": "interj", "e": "exclam", "u": "punct", "x": "irregular", "-": ""}
PERS = {"1": "1st", "2": "2nd", "3": "3rd", "-": ""}
NUM = {"s": "sg", "p": "pl", "d": "dual", "-": ""}
TENSE = {"p": "present", "i": "imperfect", "r": "perfect", "l": "pluperfect", "t": "futperf", "f": "future", "a": "aorist", "-": ""}
MOOD = {"i": "indic", "s": "subj", "o": "opt", "n": "inf", "m": "imper", "p": "ptcp", "-": ""}
VOICE = {"a": "act", "p": "pass", "m": "mid", "e": "mid-pass", "-": ""}
GEND = {"m": "masc", "f": "fem", "n": "neut", "-": ""}
CASE = {"n": "nom", "g": "gen", "d": "dat", "a": "acc", "v": "voc", "l": "loc", "-": ""}
DEG = {"c": "comparative", "s": "superlative", "-": ""}
SLOTS = [POS, PERS, NUM, TENSE, MOOD, VOICE, GEND, CASE, DEG]


def tag_ok(tag: str) -> str | None:
    """None when the 9-letter AGDT tag is well formed, else what is wrong."""
    if not isinstance(tag, str) or len(tag) != 9:
        return f"tag {tag!r} is not 9 characters"
    for i, (c, table) in enumerate(zip(tag, SLOTS)):
        if c not in table:
            return f"tag {tag}: slot {i + 1} cannot be {c!r}"
    pos = tag[0]
    if pos == "-":
        return f"tag {tag}: no part of speech"
    if pos == "v":
        if tag[4] == "-": return f"tag {tag}: verb without mood"
        if tag[3] == "-": return f"tag {tag}: verb without tense"
        if tag[5] == "-": return f"tag {tag}: verb without voice"
        if tag[4] in "isom" and (tag[1] == "-" or tag[2] == "-"): return f"tag {tag}: finite verb without person or number"
        if tag[4] == "p" and "-" in (tag[2], tag[6], tag[7]): return f"tag {tag}: participle without number, gender or case"
    if pos in "nal" and "-" in (tag[2], tag[6], tag[7]):
        return f"tag {tag}: {POS[pos]} without number, gender or case"
    return None


def decode(tag: str) -> str:
    if not isinstance(tag, str) or len(tag) != 9: return "?"
    return " ".join(x for x in (t.get(c, "?") for c, t in zip(tag, SLOTS)) if x)


def line_no(lid: str) -> int: return int(lid.split(".")[2])


def punct_after(line) -> list[str]:
    """trailing punctuation of each token, read from the line's printed text"""
    words = line["text"].split()
    out = []
    for i, t in enumerate(line["tokens"]):
        w = words[i] if i < len(words) else ""
        m = re.search(r"[.,;·:!?\u0387\u037e—]+$", w)
        out.append(m.group(0) if m else "")
    return out


def batches(work, book):
    p = bdir(work, book) / "batches.json"
    return json.loads(p.read_text()) if p.exists() else None
