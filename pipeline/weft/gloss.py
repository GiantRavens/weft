"""weft gloss: propose a gloss for each treebank word from the LSJ entry for its lemma (Greek only).

Lemma and morphology are read from the drafted layer (the treebank's), never invented here (hard rule 3). The
candidates are the English translations LSJ prints in that lemma's entry, in the entry's order. The pick is
the first of them: a rule, not a reading of the context, and its confidence says so. A word whose entry offers
several senses, or two entries, falls below the review threshold and goes to the review queue. A contextual
pick by a model is not built.

The output, gen/gloss/<lines>.yaml, is a proposal: `weft build` does not read it and no page changes. It holds
LSJ text (Perseus, CC BY-SA 3.0) and is not committed.

Run `weft lexica` first: LSJ lives in ~/.cache/weft and is never committed.
"""
from __future__ import annotations

import html
import re
import unicodedata as ud
from pathlib import Path

import yaml

from . import __version__, lexica

VERSION = "0.1"
THRESHOLD = 0.6                    # below this a word goes to the review queue
_ENTRY = re.compile(r'<entryFree\b[^>]*?\bkey="([^"]+)"[^>]*>(.*?)</entryFree>', re.S)
_TR = re.compile(r"<tr\b[^>]*>(.*?)</tr>", re.S)
_STOP = {"a", "an", "the", "to", "of", "be", "in", "on", "at", "or", "and"}


def entries(wanted: set[str], lsj_dir: Path) -> dict[str, list[dict]]:
    """bare headword -> its LSJ entries as {key, senses}, for the wanted headwords only."""
    out: dict[str, list[dict]] = {}
    for p in sorted(lsj_dir.glob("grc.lsj.perseus-eng*.xml")):
        for key, body in _ENTRY.findall(p.read_text(encoding="utf-8")):
            bare = lexica.bare_beta(key)
            if bare not in wanted:
                continue
            senses = []
            for raw in _TR.findall(body[body.find("<sense"):] if "<sense" in body else body):
                s = " ".join(html.unescape(re.sub(r"<[^>]+>", "", raw)).split()).strip(" ,.;:")
                # LSJ tags cognates the same way (Sanskrit nar-, ahám): a gloss is plain English, not a stem
                if s and s not in senses and not s.endswith("-") and all(c.isascii() or not c.isalpha() for c in s):
                    senses.append(s)
            out.setdefault(bare, []).append({"key": key, "senses": senses})
    return out


def propose(found: list[dict]) -> tuple[str | None, float, str | None]:
    """(gloss, confidence, why it needs review) for one lemma's entries."""
    if not found:
        return None, 0.0, "no-entry"
    with_senses = [e for e in found if e["senses"]]
    if not with_senses:
        return None, 0.0, "no-translation-in-entry"
    first = with_senses[0]["senses"]
    if len(found) > 1:
        return first[0], 0.2, "several-entries"
    if len(first) == 1:
        return first[0], 0.9, None
    if len(first) <= 3:
        return first[0], 0.6, None
    return first[0], 0.3, "many-senses"


def _words(text: str) -> set[str]:
    """Content words cut to five letters, so that 'wandered' meets 'wander'."""
    plain = "".join(c for c in ud.normalize("NFD", text.lower()) if not ud.combining(c))
    return {w[:5] for w in re.findall(r"[a-z]+", plain) if w not in _STOP}


def run(work_dir: Path, first: str, last: str, lsj_dir: Path | None = None) -> dict:
    from . import build
    lsj_dir = lsj_dir or lexica.CACHE
    if not any(lsj_dir.glob("grc.lsj.perseus-eng*.xml")):
        raise SystemExit("weft gloss: LSJ is not fetched on this machine; run `weft lexica`")
    from .draft import load_manifest
    if load_manifest(work_dir).get("language") != "grc":
        raise SystemExit("weft gloss: LSJ covers Greek only")
    data = build.assemble(work_dir)
    ids = [l["id"] for l in data["lines"]]
    if first not in ids or last not in ids or ids.index(first) > ids.index(last):
        raise SystemExit(f"weft gloss: {first} to {last} is not a range of built lines")
    lines = data["lines"][ids.index(first):ids.index(last) + 1]
    toks = [t for l in lines for t in l["tokens"] if t.get("lemma") and lexica.bare_grc(t["lemma"])]
    lsj = entries({lexica.bare_grc(t["lemma"]) for t in toks}, lsj_dir)

    words, queue, failures = {}, [], {}
    compared = supported = picked = 0
    for t in toks:
        found = lsj.get(lexica.bare_grc(t["lemma"]), [])
        gloss, conf, why = propose(found)
        senses = [s for e in found for s in e["senses"]]
        words[t["id"]] = {"surface": t.get("surface"), "lemma": t["lemma"], "gloss": gloss,
                          "conf": {"gloss": conf}, "src": f"weft.gloss {VERSION}: LSJ first sense"}
        if why:
            failures[why] = failures.get(why, 0) + 1
        if conf < THRESHOLD:
            queue.append({"id": t["id"], "surface": t.get("surface"), "lemma": t["lemma"], "why": why,
                          "candidates": senses[:8]})
        # the measure: does the gloss already on the page use a word LSJ offers for this lemma?
        hand = _words(t.get("gloss") or "")
        if hand and senses:
            compared += 1
            supported += bool(hand & set().union(*map(_words, senses)))
            picked += bool(gloss and hand & _words(gloss))

    n = len(toks)
    report = {"work": work_dir.name, "lines": f"{first}..{last}", "words": n, "queued": len(queue),
              "failures": failures,
              "shift_left": sorted(k for k, v in failures.items() if n and v / n > 0.15),
              "against_page_gloss": {"compared": compared, "shares_a_word_with_some_sense": supported,
                                     "shares_a_word_with_the_pick": picked}}
    out = work_dir / "gen" / "gloss" / f"{first}-{last}.yaml"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("# Generated by `weft gloss`. A proposal for review, not a page layer. LSJ text: Perseus, CC BY-SA 3.0.\n"
                   + yaml.safe_dump({"pipeline": {"weft": __version__, "gloss": VERSION}, "report": report,
                                     "review_queue": queue, "words": words}, allow_unicode=True, sort_keys=False, width=120),
                   encoding="utf-8")
    return {**report, "out": str(out)}
