"""Propose a gloss, lemma and grammar for every word, and write one worksheet for each batch of lines.

The proposals come from the Chaucer works already in the library: the annotation the same spelling has most often, taking
the words on either side into account where they have been met before. A row marked `?` is a guess that must be read: the
spelling is new, or it has had more than one meaning. Every row still has to be read in its line, marked or not.

  proposals.json   the first proposal for each word, by LINE.WORD
  ws/NN.txt        the lines of a batch, each word with its proposal, and the other readings met before
  ws/NN.notes.txt  the printed commentary on those lines, where tale.yaml names one
"""
import collections
import json
import re

import yaml

import tale


def earlier(cfg: dict):
    """(word key, neighbours, annotation) for every annotated word in the other works in Middle English."""
    names = cfg.get("learn_from") or sorted(
        p.parent.name for p in (tale.REPO / "texts").glob("*/manifest.yaml")
        if re.search(r"^language: enm$", p.read_text(encoding="utf-8"), re.M) and p.parent.name != cfg["work"])
    for name in names:
        w = tale.REPO / "texts" / name
        if not (w / "edition.yaml").exists():
            continue
        ann, prefix = {}, yaml.safe_load((w / "manifest.yaml").read_text(encoding="utf-8"))["prefix"]
        for f in sorted((w / "curated").glob("*.yaml")):
            for change in yaml.safe_load(f.read_text(encoding="utf-8")) or []:
                if isinstance(change, dict):
                    for i, v in (change.get("set") or {}).items():
                        ann.setdefault(i, {}).update(v)
        for sec in yaml.safe_load((w / "edition.yaml").read_text(encoding="utf-8"))["sections"]:
            for n, l in enumerate(sec["lines"], sec.get("first") or 1):
                ks = ["^", *(tale.me.key(t["t"]) for t in l["tokens"]), "$"]
                for j, t in enumerate(l["tokens"], 1):
                    a = ann.get(f"{prefix}.{sec['id']}.{n}.{j}")
                    if a and a.get("gloss"):
                        yield ks[j - 1:j + 2], (a["gloss"], a["lemma"], a["morph"].replace("|", ","))


def propose(cfg: dict, L: list[dict]) -> dict:
    seen = collections.defaultdict(collections.Counter)
    for (before, k, after), a in earlier(cfg):
        for place in ((before, k, after), (before, k, None), (None, k, after), (None, k, None)):
            seen[place][a] += 1
    out = {}
    for l in L:
        ks = ["^", *(tale.me.key(w) for w in tale.words(l["t"])), "$"]
        for j, w in enumerate(tale.words(l["t"]), 1):
            before, k, after = ks[j - 1:j + 2]
            alone = seen.get((None, k, None))
            row = {"t": w, "gloss": None, "lemma": None, "morph": None, "sure": False, "others": []}
            if alone:
                near = [seen[p] for p in ((before, k, after), (before, k, None), (None, k, after)) if p in seen]
                best = next((c for c in near if c.most_common(1)[0][1] >= 2), alone).most_common(1)[0][0]
                total = sum(alone.values())
                row.update(gloss=best[0], lemma=best[1], morph=best[2], sure=alone[best] / total > 0.9 and total > 2,
                           others=[list(a) for a, _ in alone.most_common(5) if a != best])
            out[f"{l['n']}.{j}"] = row
    return out


def commentary(text: str, first: int, last: int) -> list[str]:
    """The notes of a printed commentary whose paragraphs open with the line number they speak of."""
    notes, n = [], None
    for ln in text.split("\n"):
        if (m := re.match(r"\W*(\d{1,4})(?:[-,–]\s?\d+)*\.\s", ln)):
            n = int(m[1])
        if n is not None and first <= n <= last:
            notes.append(ln)
    return notes


if __name__ == "__main__":
    a, cfg = tale.args(__doc__)
    L = tale.lines(a.dir)
    P = propose(cfg, L)
    (a.dir / "proposals.json").write_text(json.dumps(P, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    for sub in ("ws", "ann", "review", "notes", "align", "sound", "lex"):
        (a.dir / sub).mkdir(exist_ok=True)
    com = cfg.get("commentary") and tale.path(a.dir, cfg["commentary"]).read_text(encoding="utf-8")
    size = cfg.get("batch", 60)
    batches = cfg.get("batches") or [L[i]["n"] for i in range(0, len(L), size)]
    for b, first in enumerate(batches, 1):
        last = batches[b] - 1 if b < len(batches) else L[-1]["n"]
        out = [f"# batch {b:02}, lines {first} to {last}: LINE.WORD word | gloss | lemma | grammar;  ? = read with care;  ~ = other readings"]
        for l in L:
            if not first <= l["n"] <= last:
                continue
            out.append(f"\n## {l['n']} {l['t']}")
            for j, w in enumerate(tale.words(l["t"]), 1):
                p = P[f"{l['n']}.{j}"]
                row = f"{'' if p['sure'] else '?'}{l['n']}.{j} {w} | {p['gloss'] or '-'} | {p['lemma'] or '-'} | {p['morph'] or '-'}"
                if not p["sure"] and p["others"]:
                    row += "   ~ " + " ~ ".join("/".join(o) for o in p["others"][:3])
                out.append(row)
        (a.dir / "ws" / f"{b:02}.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
        if com:
            (a.dir / "ws" / f"{b:02}.notes.txt").write_text("\n".join(commentary(com, first, last)) + "\n", encoding="utf-8")
    n = len(P)
    print(f"{len(batches)} worksheets; {n} words: {sum(p['sure'] for p in P.values())} with a steady proposal, "
          f"{sum(not p['sure'] and p['gloss'] is not None for p in P.values())} to be chosen, {sum(p['gloss'] is None for p in P.values())} new")
