"""Shared helpers for the Latin epic tools (tools/latin-epic). Everything is keyed by work and book number.

What is published lives in texts/<work>/. What is not lives in one folder per book, <work folder>/<work>-bookNN/, with
ws/ (worksheets), spec/ (the annotation), notes/ (the notes), tr/ (the translations cut into units), al/ (the alignment)
and audit/. The work folder is private/latin-epic/ in this repository, which git ignores; the environment variable
LATIN_WORK names another. Every script takes `BOOK [...] [--work virgil-aeneid]`; the Aeneid is the default."""
from __future__ import annotations
import collections, json, os, pathlib, re, sys, unicodedata
import yaml

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
WORK = pathlib.Path(os.environ.get("LATIN_WORK") or REPO / "private" / "latin-epic").resolve()
sys.path.insert(0, str(REPO / "pipeline"))


def args(n_extra: int = 0, usage: str = ""):
    a = sys.argv[1:]
    work = "virgil-aeneid"
    if "--work" in a:
        i = a.index("--work"); work = a[i + 1]; del a[i:i + 2]
    if len(a) < 1 + n_extra:
        sys.exit(f"usage: {pathlib.Path(sys.argv[0]).name} BOOK {usage} [--work virgil-aeneid]")
    return work, int(a[0]), a[1:]


def wdir(work): return REPO / "texts" / work
def bdir(work, book):
    d = WORK / f"{work}-book{book:02d}"
    for s in ("ws", "spec", "notes", "audit", "tr", "al"):
        (d / s).mkdir(parents=True, exist_ok=True)
    return d
def load(path): return yaml.load(pathlib.Path(path).read_text(encoding="utf-8"), Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))
def manifest(work): return load(wdir(work) / "manifest.yaml")
_GEN = {}
def gen(work, book):
    if (work, book) not in _GEN:
        _GEN[(work, book)] = load(wdir(work) / "gen" / f"book{book:02d}.yaml")["lines"]
    return _GEN[(work, book)]
def published(work, but=None):
    return [n for f in sorted((wdir(work) / "gen").glob("book*.yaml")) if not f.name.endswith(".run.yaml") and (n := int(f.stem[4:])) != but]
def table_path(work, book): return REPO / "pipeline/weft/data" / f"lat_quantities_{work.split('-')[-1]}-{book}.yaml"
def credit(d):
    """who made and checked the layers, in the words that are published with them: BD/by.yaml"""
    p = d / "by.yaml"
    if not p.exists(): sys.exit(f"write {p} first (README.md, step 3)")
    return load(p)
def quote(s): return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'
def batches(work, book): return json.loads((bdir(work, book) / "batches.json").read_text())
def line_no(lid: str) -> int: return int(lid.split(".")[2])
def nfc(s): return unicodedata.normalize("NFC", s)
def bare(s: str) -> str:
    """lower case, no macrons, breves or diaereses"""
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if not unicodedata.combining(c))


def curated(work, skip_book=None, only_book=None):
    """id -> merged curated fields, from every curated file (optionally leaving one book's file out)."""
    out = {}
    for f in sorted((wdir(work) / "curated").glob("*.yaml")):
        if f.name == "about.yaml" or (skip_book and f.name == f"book{skip_book:02d}.yaml") or (only_book and f.name != f"book{only_book:02d}.yaml"): continue
        for cs in load(f) or []:
            for k, v in (cs.get("set") or {}).items(): out.setdefault(k, {}).update(v)
    return out


def latin_tables(skip=()):
    """form -> {form with its long vowels marked: [tables]} over every Latin table in the library"""
    out = collections.defaultdict(lambda: collections.defaultdict(list))
    for f in sorted((REPO / "pipeline/weft/data").glob("lat_quantities*.yaml")):
        name = f.stem.removeprefix("lat_quantities").strip("_-") or "base"
        if name in skip: continue
        for k, v in (load(f) or {}).items():
            if "." not in str(k): out[str(k)][nfc(str(v))].append(name)
    return out


# ---- the nine letters of a Latin tag (the Perseus Latin treebank's scheme)
POS = {"n": "noun", "v": "verb", "a": "adj", "d": "adv", "c": "conj", "r": "prep", "p": "pron", "m": "numeral", "i": "interj", "e": "exclam"}
PERS = {"1": "1st", "2": "2nd", "3": "3rd", "-": ""}
NUM = {"s": "sg", "p": "pl", "-": ""}
TENSE = {"p": "present", "i": "imperfect", "r": "perfect", "l": "pluperfect", "t": "futperf", "f": "future", "-": ""}
MOOD = {"i": "indic", "s": "subj", "n": "inf", "m": "imper", "p": "ptcp", "g": "gerundive/gerund", "u": "supine", "-": ""}
VOICE = {"a": "act", "p": "pass", "-": ""}
GEND = {"m": "masc", "f": "fem", "n": "neut", "-": ""}
CASE = {"n": "nom", "g": "gen", "d": "dat", "a": "acc", "b": "abl", "v": "voc", "l": "loc", "-": ""}
DEG = {"c": "comparative", "s": "superlative", "-": ""}
SLOTS = [POS, PERS, NUM, TENSE, MOOD, VOICE, GEND, CASE, DEG]


def tag_ok(tag: str) -> str | None:
    """None when the tag is well formed and whole, else what is wrong."""
    if not isinstance(tag, str) or len(tag) != 9: return f"tag {tag!r} is not 9 characters"
    for i, (c, table) in enumerate(zip(tag, SLOTS)):
        if c not in table: return f"tag {tag}: slot {i + 1} cannot be {c!r}"
    pos = tag[0]
    if pos == "v":
        if "-" in tag[3:6] and tag[4] not in "gu": return f"tag {tag}: verb without tense, mood or voice"
        if tag[4] in "ism" and "-" in tag[1:3]: return f"tag {tag}: finite verb without person or number"
        if tag[4] == "n" and tag[1:3] + tag[6:] != "-----": return f"tag {tag}: an infinitive has no person, number, gender or case"
        if tag[4] in "pg" and "-" in (tag[2], tag[6], tag[7]): return f"tag {tag}: participle without number, gender or case"
        if tag[4] == "g" and tag[3:6] != "pgp": return f"tag {tag}: a gerund or gerundive is written v-spgp.."
        if tag[4] == "p" and tag[1] != "-": return f"tag {tag}: a participle has no person"
    elif pos in "na" and "-" in (tag[2], tag[6], tag[7]): return f"tag {tag}: {POS[pos]} without number, gender or case"
    elif pos == "p" and "-" in (tag[2], tag[7]): return f"tag {tag}: pronoun without number or case"
    elif pos in "cdrmie" and tag[1:8] != "-------": return f"tag {tag}: {POS[pos]} takes no other letters"
    return None


def decode(tag: str) -> str:
    if not isinstance(tag, str) or len(tag) != 9: return "?"
    return " ".join(x for x in (t.get(c, "?") for c, t in zip(tag, SLOTS)) if x)


ENCLITIC = {"que": {"form": "-que", "lemma": "que", "morph": "c--------"}, "ne": {"form": "-ne", "lemma": "ne", "morph": "d--------"},
            "ve": {"form": "-ve", "lemma": "ve", "morph": "c--------"}, "cum": {"form": "-cum", "lemma": "cum", "morph": "r--------"}}
def enclitic_of(lengths: str):
    """the enclitic a marked form shows after its + (prīmā+que); illūc+ has none"""
    return ENCLITIC.get(lengths.split("+", 1)[1]) if "+" in lengths and lengths.split("+", 1)[1] in ENCLITIC else None


def scan(line_text, rows, work=None, lid=None, man=None):
    """Scan one verse with the lengths its rows give. rows: [(surface, lengths, lemma, tag)] -> (metre, flags)."""
    from weft import latin
    kind = ((man or {}).get("line_metres") or {}).get(lid or "", "hexameter")
    table = {nfc(s.lower()): nfc(q.lower()) for s, q, _, _ in rows}
    return latin.scan_line([s for s, *_ in rows], kind, table, [r[2] for r in rows], [r[3] for r in rows], [enclitic_of(r[1]) for r in rows])
