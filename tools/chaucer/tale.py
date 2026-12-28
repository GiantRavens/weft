"""What every script here shares: the settings of one tale, its lines, and the annotation files.

A tale is a working folder that holds `tale.yaml` (see tale.example.yaml) and everything the scripts write. Each script
takes that folder as `--dir`. The repository is found from this file's own place, so the scripts run from anywhere.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "pipeline"))
from weft import middleenglish as me  # noqa: E402

POS = {"NOUN", "PROPN", "ADJ", "ADV", "NUM", "DET", "PRON", "VERB", "AUX", "ADP", "CCONJ", "SCONJ", "PART", "INTJ", "X"}
FEATS = {"Number": {"Sing", "Plur"}, "Case": {"Gen", "Nom", "Acc"}, "Degree": {"Cmp", "Sup"}, "Polarity": {"Neg"},
         "NumType": {"Card", "Ord"}, "PronType": {"Art", "Dem", "Ind", "Neg", "Int", "Rel", "Prs"}, "Poss": {"Yes"},
         "Person": {"1", "2", "3"}, "Gender": {"Masc", "Fem", "Neut"}, "Reflex": {"Yes"}, "Mood": {"Ind", "Sub", "Imp"},
         "Tense": {"Pres", "Past"}, "VerbForm": {"Inf", "Part"}}


def args(doc: str, *extra):
    """The command line: --dir, and whatever the script adds as (name, keyword arguments)."""
    p = argparse.ArgumentParser(description=doc, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dir", required=True, type=Path, help="the tale's working folder, which holds tale.yaml")
    for name, kw in extra:
        p.add_argument(name, **kw)
    a = p.parse_args()
    a.dir = a.dir.resolve()
    cfg = yaml.safe_load((a.dir / "tale.yaml").read_text(encoding="utf-8"))
    cfg["sections"] = stanzas(cfg)
    return a, cfg


def stanzas(cfg: dict) -> list[dict]:
    """The sections, with every section that has `stanza: 7` cut into one section for each stanza of so many lines. The
    stanzas are numbered through the tale from 1, the number is the id, and {n} in the title becomes it. `run` is the place
    in tale.yaml that a stanza came from, for what holds inside one run of stanzas."""
    out, k = [], 0
    ends = [s["first"] for s in cfg["sections"][1:]] + [cfg["last"] + 1]
    for run, (s, end) in enumerate(zip(cfg["sections"], ends)):
        if not s.get("stanza"):
            out.append({**s, "run": run})
            continue
        if (end - s["first"]) % s["stanza"]:
            raise SystemExit(f"lines {s['first']} to {end - 1} do not come out in stanzas of {s['stanza']}")
        for first in range(s["first"], end, s["stanza"]):
            k += 1
            out.append({**s, "id": str(k), "first": first, "title": s["title"].replace("{n}", str(k)), "run": run})
    return out


def path(d: Path, name: str) -> Path:
    """A path in tale.yaml: relative to the repository if the file is there, else to the working folder."""
    return REPO / name if (REPO / name).exists() else d / name


def lines(d: Path) -> list[dict]:
    """The lines that extract.py wrote: [{n, t, para}]."""
    return json.loads((d / "lines.json").read_text(encoding="utf-8"))


def words(line: str) -> list[str]:
    """The words of a line as printed; a dash that joins two words stays with the first."""
    return re.findall(r"\S*?—(?=[A-Za-z])|\S+", line)


def section_of(cfg: dict, n: int) -> str:
    """The id of the section that line n stands in."""
    return [s for s in cfg["sections"] if s["first"] <= n][-1]["id"]


def number(cfg: dict, n: int) -> int:
    """The number line n carries in its id: n itself, or counted from `count_from` in a section whose lines have no number
    of their own in the edition (the stanza that Skeat prints in the notes at the end of the Clerk's Tale)."""
    s = [s for s in cfg["sections"] if s["first"] <= n][-1]
    return n - s["first"] + s["count_from"] if "count_from" in s else n


def morph_problems(morph: str) -> list[str]:
    p, bad = morph.split(","), []
    if p[0] not in POS:
        bad.append(f"tag {p[0]!r}")
    for f in p[1:]:
        k, _, v = f.partition("=")
        if v not in FEATS.get(k, ()):
            bad.append(f"feature {f!r}")
    if len({f.split("=")[0] for f in p[1:]}) != len(p[1:]):
        bad.append("a feature twice")
    return bad


def ud(morph: str) -> str:
    """NOUN,Number=Plur as the curated file writes it: the tag, then the features in order, joined by |."""
    p = re.split(r"[,|]", morph)
    return "|".join([p[0], *sorted(p[1:])])


def rows(f: Path):
    """The rows of a hand-written file: (row number, text), without blank rows and # comments."""
    if f.exists():
        for k, ln in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if ln.strip() and not ln.startswith("#"):
                yield k, ln.strip()


def annotations(d: Path):
    """(the annotation, the notes, the problems). proposals.json holds the first proposal for every word; the files in
    ann/ and then those in review/ change it. A field written `=` keeps what was there."""
    prop = {k: dict(v) for k, v in json.loads((d / "proposals.json").read_text(encoding="utf-8")).items()}
    problems = []
    for f in [*sorted((d / "ann").glob("*.txt")), *sorted((d / "review").glob("*.txt"))]:
        for k, ln in rows(f):
            p = [x.strip() for x in ln.split("|")]
            at = f"{f.parent.name}/{f.name}:{k}"
            if len(p) != 4 or p[0] not in prop:
                problems.append(f"{at}: need LINE.WORD | gloss | lemma | grammar, got {ln!r}")
                continue
            t = prop[p[0]]
            for field, v in zip(("gloss", "lemma", "morph"), p[1:]):
                if v == "=" and not t.get(field):
                    problems.append(f"{at}: = keeps the {field}, but {p[0]} has none")
                elif v != "=":
                    t[field] = v
            t["sure"] = True
            for x in morph_problems(t.get("morph") or ""):
                problems.append(f"{at}: grammar {t.get('morph')!r}: {x}")
            if any(" " in (t.get(x) or " ") for x in ("gloss", "lemma")):
                problems.append(f"{at}: gloss and lemma must be filled and have no space: {ln!r}")
    return prop, problems


def notes(d: Path):
    """(notes in order, problems) from notes/*.txt. A note is a block:  `@ 1155` or `@ 1155.3`, then `source: ...` where
    the note states anything from outside the poem, then the text. A file in notes/ whose name sorts later replaces a
    note at the same place when its block says `@@`; `@@ 1155.3` with no text takes the note out."""
    n_words = {l["n"]: len(words(l["t"])) for l in lines(d)}
    out, problems = {}, []
    for f in sorted((d / "notes").glob("*.txt")):
        for block in re.split(r"\n(?=@)", "\n" + f.read_text(encoding="utf-8")):
            block = "\n".join(x for x in block.strip().split("\n") if not x.startswith("#")).strip()
            if not block:
                continue
            m = re.match(r"(@@?) (\d+)(?:\.(\d+))?(?:\s*\n|$)(?:source:\s*(.*?)\s*(?:\n|$))?(.*)", block, re.S)
            at = f"notes/{f.name}: {block[:40]!r}"
            if not m or int(m[2]) not in n_words or (m[3] and not 1 <= int(m[3]) <= n_words[int(m[2])]):
                problems.append(f"{at}: not a note block, or no such line or word")
                continue
            place = (int(m[2]), int(m[3] or 0))
            text = re.sub(r"\s+", " ", m[5]).strip()
            if m[1] == "@@":
                out.pop(place, None)
                if not text:
                    continue
            if len(text) < 20 or re.search(r"—|–|\*\*|\bfrom memory\b", text):
                problems.append(f"{at}: too short, or has a long dash, markdown or 'from memory'")
            out.setdefault(place, []).append({"source": m[4], "text": text})
    return [(p, x) for p, v in sorted(out.items()) for x in v], problems


def fixes(d: Path, extra: Path | None = None):
    """(the marks on single words, the lines declared right as they stand, problems) from sound/fix*.txt. Row by row:
    LINE.WORD e- | e+ | m N | weak | extra | say /ipa/    and    ok LINE reason"""
    out, ok, problems = {}, {}, []
    for f in sorted((d / "sound").glob("fix*.txt")) + ([extra] if extra else []):
        for k, ln in rows(f):
            p = ln.split()
            mark = out.setdefault(p[0], {}) if re.fullmatch(r"\d+\.\d+", p[0]) else None
            if p[0] == "ok" and len(p) > 1 and p[1].isdigit():
                ok[int(p[1])] = " ".join(p[2:])
            elif mark is None or len(p) < 2:
                problems.append(f"{f.name}:{k}: unreadable: {ln}")
            elif p[1] in ("e-", "e+"):
                mark["e"] = p[1][1]
            elif p[1] == "m" and p[2:] and p[2].isdigit():
                mark["m"] = int(p[2])
            elif p[1] in ("weak", "extra"):
                mark[p[1]] = True
            elif p[1] == "say" and p[2:] and re.fullmatch(r"/[^/]+/", p[2]):
                mark["n"] = p[2]
                problems += [f"{f.name}:{k}: {p[2]}: {x}" for x in me.entry_problems(p[2][1:-1])]
            elif p[1] == "clear":
                out.pop(p[0])
            else:
                problems.append(f"{f.name}:{k}: unreadable: {ln}")
    return out, ok, problems


def tokens(line: dict, marks: dict) -> list[dict]:
    """The line as the edition holds it: [{t, glue where no space follows, and any marks}]."""
    W = words(line["t"])
    joined = lambda j: j < len(W) and f"{W[j - 1]}{W[j]}" in line["t"].split()
    return [{"t": w, **({"glue": True} if joined(j) else {}), **marks.get(f"{line['n']}.{j}", {})} for j, w in enumerate(W, 1)]
