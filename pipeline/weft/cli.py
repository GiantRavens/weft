"""weft CLI. Each subcommand reads the manifest, does one step, and reports counts and failure classes."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml


def repo_root() -> Path:
    p = Path.cwd().resolve()
    for d in [p, *p.parents]:
        if (d / "texts").is_dir() and (d / "pipeline" / "weft").is_dir():
            return d
    sys.exit("weft: run inside the weft repo")


def show(obj) -> None:
    print(yaml.dump(obj, allow_unicode=True, sort_keys=False, width=120).rstrip())


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="weft", description="Living interlinear editions")
    sub = ap.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("acquire", help="list a work's sources and licenses; download with --accept-licenses")
    q.add_argument("work")
    q.add_argument("--accept-licenses", action="store_true", help="I have read the licenses listed; download missing sources")
    d = sub.add_parser("draft", help="generate source, lemma, morph and sound layers into gen/")
    d.add_argument("work")
    d.add_argument("--book", type=int)
    d.add_argument("--lines", help="first-last, e.g. 1-10")
    b = sub.add_parser("build", help="assemble all layers into one self-contained HTML page")
    b.add_argument("work", help="a work's folder name, or 'all' for the whole library")
    b.add_argument("--private", action="store_true", help="include private/ overlays and private works; writes to private/build/")
    pv = sub.add_parser("previews", help="screenshot built pages for link cards (needs the previews extra)")
    pv.add_argument("work", help="a work's folder name, or 'all' for every built page")
    ep = sub.add_parser("epub", help="write EPUBs of the finished major works into site/build/epub (needs the epub extra); run before build")
    ep.add_argument("works", nargs="*", help="work or collection names; none, or 'all', for every one")
    ep.add_argument("--force", action="store_true", help="rewrite books even when nothing changed")
    ep.add_argument("--seed", metavar="URL", help="first fetch the published index and books, to keep their versions")
    c = sub.add_parser("check", help="selftest: every token has every layer, every reference resolves")
    c.add_argument("work")
    al = sub.add_parser("align", help="align verse-numbered translations (USFM) to the work automatically")
    al.add_argument("work")
    ph = sub.add_parser("say", help="phonemize Greek words in every scheme")
    ph.add_argument("words", nargs="+")
    sc = sub.add_parser("scaffold", help="start a work: folder, manifest skeleton with the language's schemes, edition skeleton")
    sc.add_argument("work"); sc.add_argument("--lang", required=True, help="language code of a pipeline module (grc, lat, non, de, ...)")
    sc.add_argument("--title"); sc.add_argument("--author"); sc.add_argument("--prefix", help="line-id prefix (default: first letters of the folder name)")
    sc.add_argument("--unit", default="section", help="section or stanza")
    sc.add_argument("--format", dest="fmt", default="weft-edition", help="weft-edition (default; writes edition.yaml) or stanza-text (a numbered-stanza text file, pinned with weft pin --edition --as stanza-text)")
    pn = sub.add_parser("pin", help="fetch a source, save it under sources/, hash it, record it in the manifest (Wikisource pages pinned by revision)")
    pn.add_argument("work"); pn.add_argument("url")
    pn.add_argument("--id", help="source id (default from the title and revision)"); pn.add_argument("--name", help="citation text")
    pn.add_argument("--license", dest="license_"); pn.add_argument("--license-url")
    pn.add_argument("--edition", action="store_true", help="record as the manifest's edition file rather than in sources_extra")
    pn.add_argument("--as", dest="as_", help="convert the fetched page: stanza-text (heimskringla.no poem pages) or wikitext (the page's wikitext as plain text, for a prose edition)")
    im = sub.add_parser("image", help="fetch a Commons image, write the 760 and 220 px JPEGs under art/works/, append the credits record")
    im.add_argument("work"); im.add_argument("commons_file", help='"File:Name.jpg"')
    im.add_argument("--caption"); im.add_argument("--alt")
    ov = sub.add_parser("overlay", help="expand a compact overlay spec into curated/ (docs/building.md, 'The overlay'), or print a reuse map")
    ov.add_argument("work"); ov.add_argument("spec", nargs="?", help="spec YAML: lines: {id: 'Surface|gloss|lemma|code ;; ...'}")
    ov.add_argument("--out", help="file name under curated/")
    ov.add_argument("--reuse", nargs="+", metavar="WORK", help="print surface -> annotation hints from these works' overlays and exit")
    ix = sub.add_parser("index", help="write the library's search index (search-index.js) and search page beside the built pages")
    ix.add_argument("--private", action="store_true", help="index the private build in private/build")
    oc = sub.add_parser("ocr", help="read the manifest's pinned page scans with Tesseract into gen/ocr/ (a witness) and collate with the edition")
    oc.add_argument("work")
    nc = sub.add_parser("notes-check", help="measure a work's editorial notes against a commentary's text: shared runs of 6+ words and quotations of 15+ words are reported")
    nc.add_argument("work"); nc.add_argument("--against", required=True, help="the commentary's text, a local file")
    qu = sub.add_parser("quantities", help="draft quantity-table entries for a Latin work's unlisted forms from Lewis and Short, for review (gen/quantities-proposed.yaml)")
    qu.add_argument("work")
    sub.add_parser("lexica", help="fetch the pinned LSJ (Perseus, CC BY-SA) once into ~/.cache/weft and write the headword list the lemma-not-in-lexicon sensor reads")
    gl = sub.add_parser("gloss", help="propose glosses for a Greek range from the LSJ entry of each treebank lemma, with a review queue (gen/gloss/; needs weft lexica)")
    gl.add_argument("work"); gl.add_argument("first", help="first line ID, e.g. od.1.1"); gl.add_argument("last", help="last line ID")
    ab = sub.add_parser("about", help="fetch the Wikipedia lead and Wikidata subjects named in the manifest into about.yaml")
    ab.add_argument("work", help="a work's folder name, or 'all' for every public work")
    ab.add_argument("--suggest", action="store_true", help="write nothing: list article candidates for works without a wikipedia field")
    a = ap.parse_args(argv)
    repo = repo_root()
    from . import paths

    if a.cmd == "acquire":
        from . import acquire
        r = acquire.run(paths.work_dir(repo, a.work), a.accept_licenses)
        show(r)
        return 0 if r["next"].startswith("All") else 1
    if a.cmd == "draft":
        from . import draft
        first = last = None
        if a.lines:
            first, last = (int(x) for x in a.lines.split("-"))
        show(draft.run(paths.work_dir(repo, a.work), a.book, first, last))
    elif a.cmd == "build":
        from . import build
        works = ([m["work"] for m in build.library_order(repo, a.private)
                  if list((paths.work_dir(repo, m["work"]) / "gen").glob("*.yaml"))]
                 if a.work == "all" else [a.work])
        for w in works:
            out = build.run(repo, w, a.private)
            print(f"built {out.relative_to(repo)} ({out.stat().st_size // 1024} KB)")
        if a.work == "all":
            from . import search
            r = search.write(repo, (repo / "private" / "build") if a.private else (repo / "site" / "build"), a.private)
            print(f"indexed {r['works']} works, {r['tokens']} tokens ({r['bytes'] // 1024} KB)" + (f"; {r['failures']}" if r["failures"] else ""))
        if not a.private:   # visit counting on the published pages only (pipeline/weft/analytics.py)
            from . import analytics
            print(f"analytics: stamped {analytics.stamp_dir(repo / 'site' / 'build')} pages")
    elif a.cmd == "epub":
        from . import epub
        report = epub.run(repo / "site" / "build" / "epub", [w for w in a.works if w != "all"], a.force, a.seed)
        for key, what in report:
            print(f"{key:28} {what}")
        if any(what.startswith("FAILED") for _, what in report):
            sys.exit(1)
    elif a.cmd == "previews":
        from . import build, previews
        out = repo / "site" / "build"
        works = ([m["work"] for m in build.library_order(repo) if (out / f"{m['work']}.html").exists()]
                 if a.work == "all" else [a.work])
        r = previews.run(out, works)
        show(r)
        return 0 if not (r["not_rendered"] or r["oversize"] or r["missing_page"]) else 1
    elif a.cmd == "check":
        from . import check
        r = check.run(repo, a.work)
        show(r)
        return 0 if r["ok"] else 1
    elif a.cmd == "align":
        from . import usfm
        for f in usfm.align(paths.work_dir(repo, a.work)):
            print(f"wrote {f}")
    elif a.cmd == "say":
        from . import greek
        q = yaml.safe_load((repo / "pipeline/weft/data/grc_quantities.yaml").read_text())
        for w in a.words:
            for s in ("restored", "erasmian"):
                r = greek.phonemize(w, s, q)
                print(f"{w}\t{s}\t{r['respell']}\t/{r['ipa']}/")
    elif a.cmd == "scaffold":
        from . import scaffold
        for f in scaffold.scaffold(repo, a.work, a.lang, a.title, a.author, a.prefix, a.unit, a.fmt):
            print(f"wrote {f.relative_to(repo)}")
        print("next: weft pin <work> <url> [--edition]; then fill every TODO in manifest.yaml. Playbook: docs/building.md")
    elif a.cmd == "pin":
        from . import scaffold
        show(scaffold.pin(repo, a.work, a.url, a.id, a.name, a.license_, a.license_url, a.edition, a.as_))
    elif a.cmd == "image":
        from . import scaffold
        show(scaffold.image(repo, a.work, a.commons_file, a.caption, a.alt))
    elif a.cmd == "index":
        from . import search
        r = search.write(repo, (repo / "private" / "build") if a.private else (repo / "site" / "build"), a.private)
        show(r)
        return 0 if not r["failures"] else 1
    elif a.cmd == "ocr":
        from . import ocr
        show(ocr.run(paths.work_dir(repo, a.work)))
    elif a.cmd == "notes-check":
        from . import notescheck
        from pathlib import Path as _P
        r = notescheck.run(paths.work_dir(repo, a.work), _P(a.against))
        show(r)
        return 0 if r["ok"] else 1
    elif a.cmd == "quantities":
        from . import quantities
        show(quantities.run(paths.work_dir(repo, a.work)))
    elif a.cmd == "lexica":
        from . import lexica
        lexica.fetch()
    elif a.cmd == "gloss":
        from . import gloss
        show(gloss.run(paths.work_dir(repo, a.work), a.first, a.last))
    elif a.cmd == "about":
        from . import about
        dirs = (sorted(d for d in (repo / "texts").iterdir() if (d / "manifest.yaml").exists())
                if a.work == "all" else [paths.work_dir(repo, a.work)])
        if a.suggest:
            show(about.suggest(dirs))
        else:
            r = about.run(dirs)
            show(r)
            return 0 if r["predicted_found"] == r["actual_found"] else 1
    elif a.cmd == "overlay":
        from . import scaffold
        if a.reuse:
            show(scaffold.reuse_map(repo, a.reuse))
        else:
            if not (a.spec and a.out):
                ap.error("overlay needs <spec> and --out, or --reuse WORK...")
            show(scaffold.overlay(repo, a.work, Path(a.spec), a.out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
