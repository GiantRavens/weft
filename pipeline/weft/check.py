"""weft check: selftest of an assembled work. Every token has every layer; every reference resolves."""
from __future__ import annotations

from collections import Counter
from pathlib import Path

from .build import assemble


def check_about(wd: Path, manifest: dict, bad) -> None:
    """The manifest's wikipedia field and the about.yaml `weft about` wrote from it. A bad field or a
    malformed record fails; an article named but not yet fetched, or none to fetch, is a warning, so the
    gap stays in view until the about is fetched or written by hand."""
    import yaml
    from . import about
    try:
        w = about.field(manifest)
    except ValueError as e:
        bad("wikipedia-field", str(e))
        return
    if w is None:
        bad("wikipedia-unnamed", "add wikipedia: {title, match} to the manifest (weft about <work> --suggest)", warn=True)
        return
    p = wd / "about.yaml"
    cp = wd / "curated" / "about.yaml"
    if cp.exists():
        for cls in about.curated_problems(yaml.safe_load(cp.read_text()) or {}):
            bad(cls, str(cp.relative_to(wd)))
    if w["match"] == "none":
        if not cp.exists():
            bad("about-none", "no article fits: write the about by hand in curated/about.yaml", warn=True)
        return
    if not p.exists():
        bad("about-not-fetched", "run weft about " + wd.name, warn=True)
        return
    rec = yaml.safe_load(p.read_text()) or {}
    wp, wdat = rec.get("wikipedia") or {}, rec.get("wikidata") or {}
    if rec.get("work") != manifest.get("work"):
        bad("about-wrong-work", f"{rec.get('work')!r}")
    if rec.get("match") != w["match"]:
        bad("about-stale", f"about.yaml has match {rec.get('match')!r}, the manifest {w['match']!r}: rerun weft about")
    if not wp.get("lead") or not isinstance(wp.get("revision"), int) or "oldid=" not in str(wp.get("url")) or not wp.get("attribution"):
        bad("about-incomplete", "lead, revision, url and attribution are all required")
    if wdat and not about.QID.match(str(wdat.get("id"))):
        bad("about-bad-qid", str(wdat.get("id")))


def stray_pictures(repo: Path, work: str, pages: list[dict]) -> list[str]:
    """Keys in art/works/credits.yaml that name a numbered page of the work (homer-iliad-24) it does not
    have. The build would never show such a picture, so the check says so."""
    import re
    import yaml
    cp = repo / "art" / "works" / "credits.yaml"
    keys = (yaml.safe_load(cp.read_text(encoding="utf-8")) or {}) if cp.exists() else {}
    have = {Path(p["file"]).stem for p in pages}
    return [k for k in keys if re.fullmatch(re.escape(work) + r"-\d+", k)
            and k not in have and not (repo / "texts" / k).is_dir()]


def run(repo: Path, work: str) -> dict:
    from .paths import work_dir
    import yaml as _yaml
    try:
        _yaml.safe_load((work_dir(repo, work) / "manifest.yaml").read_text())
    except _yaml.YAMLError as e:                 # pin 234: name the class, not a traceback
        mark = getattr(e, "problem_mark", None)
        return {"work": work, "ok": False, "problems": {"manifest-unparseable": 1}, "warnings": {},
                "samples": {"manifest-unparseable": [f"line {mark.line + 1 if mark else '?'}: {getattr(e, 'problem', e)}"]}}
    data = assemble(work_dir(repo, work))
    import yaml
    from .build import EXTENTS, KINDS
    manifest = yaml.safe_load((work_dir(repo, work) / "manifest.yaml").read_text()) or {}
    problems: Counter[str] = Counter()
    warnings: Counter[str] = Counter()         # reported and counted, but not a failure of the work
    samples: dict[str, list[str]] = {}

    def bad(cls: str, s: str, warn: bool = False):
        (warnings if warn else problems)[cls] += 1
        samples.setdefault(cls, [])
        if len(samples[cls]) < 5:
            samples[cls].append(s)

    if manifest.get("kind") not in KINDS:
        bad("manifest-kind", f"{manifest.get('kind')!r}; one of {', '.join(KINDS)}")
    # every first scheme is a reconstruction unless its pronunciation is documented, so the page's invitation
    # to specialists is decided for each work, never left out by default (pin 79): low, medium, or none
    if manifest.get("sound_confidence") not in ("low", "medium", "none"):
        bad("sound-confidence", f"{manifest.get('sound_confidence')!r}; one of low (no descendant or description of the "
                                "sounds), medium (any other reconstruction), none (a documented pronunciation)")
    ext = manifest.get("extent")
    if not isinstance(ext, dict) or ext.get("is") not in EXTENTS:
        bad("manifest-extent", f"{ext!r}; extent: {{is: one of {', '.join(EXTENTS)}, of: \"the denominator in words\"}}")
    elif not isinstance(ext.get("of"), str) or not ext["of"].strip():
        bad("manifest-extent-of", "extent.of says how much of the work this is, in words (canto 1 of 34)")
    for sk, rows in (manifest.get("sound_key") or {}).items():
        if sk not in (manifest.get("schemes") or []):
            bad("manifest-sound-key", f"sound_key names {sk}, which is not one of the work's schemes")
        elif not isinstance(rows, list) or not all(isinstance(r, list) and len(r) == 2 and all(isinstance(x, str) for x in r) for r in rows):
            bad("manifest-sound-key", f"sound_key {sk}: a list of [symbol, what it says] pairs")
    check_about(work_dir(repo, work), manifest, bad)
    from . import stewardship
    from .draft import PHON
    for cls, detail in stewardship.problems(manifest, stewardship.indigenous(PHON.get(manifest.get("language")))):
        bad(cls, detail)
    ids, line_ids, order = set(), [], {}
    ntok = 0
    for i, line in enumerate(data["lines"]):
        ids.add(line["id"]); line_ids.append(line["id"]); order[line["id"]] = i
        # verse carries meter; prose (unit: sentence) has none to carry
        if data["work"].get("unit") not in ("sentence", "verse", "inscription", "section") and not line.get("metre"):
            bad("line-no-metre", line["id"])
        for t in line["tokens"]:
            ntok += 1
            ids.add(t["id"])
            for f in ("surface", "lemma", "morph", "gloss"):
                v = t.get(f)
                if v is None or v == "":
                    bad(f"token-no-{f}", t["id"])
                elif not isinstance(v, str):
                    # YAML 1.1 turns bare on/off/yes/no into booleans: quote them in the overlay
                    bad(f"{f}-not-string", f"{t['id']} {v!r}")
            for s in data["schemes"]:
                rs = t.get("sound", {}).get(s, {}).get("respell")
                if not rs:
                    bad(f"token-no-sound-{s}", t["id"])
                elif rs == "?":
                    # a module's "I could not read this word" (a character with no Tang reading in Unihan, a
                    # Sumerian sign without a value): shown on the page as ?, counted here as a warning so the
                    # gap stays visible without failing a work whose manifest predicts it
                    bad(f"token-sound-unknown-{s}", t["id"], warn=True)
            if isinstance(t.get("gloss"), str) and " " in t["gloss"]:
                bad("gloss-has-space", f"{t['id']} {t['gloss']!r}")
    from . import audio
    for cls, detail in audio.problems(audio.load(work_dir(repo, work)), list(data["schemes"]), ids):
        bad(cls, detail)
    for m in data["_curated_missing"]:
        bad("curated-unknown-id", m["missing"])
    if not data["notes"]:
        # every work in the library carries notes; none at all means a file failed to land
        bad("no-notes", work)
    for n in data["notes"]:
        if n.get("attach") not in ids:
            bad("note-unattached", n.get("id", "?"))
        if n.get("kind") == "quoted" and not n.get("source"):
            bad("quoted-note-no-source", n.get("id", "?"))
        for w in n.get("see_unknown") or []:
            bad("note-see-unknown", f"{n.get('id', '?')}: {w} is not a work this page may link to")
    for s in data["sense"]:
        covered = []
        for sp in s["spans"]:
            a, b = sp["lines"]
            if a not in order or b not in order or order[a] > order[b]:
                bad("sense-bad-span", f"{s['tr']} {a}-{b}")
                continue
            covered.extend(line_ids[order[a]: order[b] + 1])
        dup = [k for k, v in Counter(covered).items() if v > 1]
        if dup:
            bad("sense-overlap", f"{s['tr']} {dup[:3]}")
        gaps = [l for l in line_ids if l not in covered]
        partial = any(t["id"] == s["tr"] and t.get("partial") for t in data["translations"])
        if gaps and not partial:            # a translation declared partial may skip lines
            bad("sense-gap", f"{s['tr']} {gaps[:3]}")
    # a work divided into pages (pin 282): the pages cover the sections once, in order, and no translation
    # span runs from one page onto the next, since each page shows only the spans that begin on it
    from .build import pages_of
    pages, pfails = pages_of(manifest, data["lines"])
    for f in pfails:
        bad("pages", f)
    if pages:
        page_of = {l["id"]: k for k, p in enumerate(pages) for l in data["lines"] if str(l.get("stanza")) in set(p["sections"])}
        for s in data["sense"]:
            for sp in s["spans"]:
                a, b = sp["lines"]
                if a in page_of and b in page_of and page_of[a] != page_of[b]:
                    bad("sense-crosses-page", f"{s['tr']} {a}-{b}")
    for key in stray_pictures(repo, work, pages):
        bad("picture-no-such-page", f"{key} in art/works/credits.yaml")
    return {"work": work, "lines": len(line_ids), "tokens": ntok,
            "about": (manifest.get("wikipedia") or {}).get("match", "unnamed"),
            "translations": len(data["sense"]), "notes": len(data["notes"]),
            "problems": dict(problems), "warnings": dict(warnings), "samples": samples, "ok": not problems}
