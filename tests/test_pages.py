"""A long work divided into pages (pin 282): the page list, the slice each page shows, and the check."""
from pathlib import Path

import yaml

from weft import build

REPO = Path(__file__).resolve().parents[1]


def _lines(*secs):
    return [{"id": f"x.{s}.{n}", "stanza": s, "tokens": [{"id": f"x.{s}.{n}.1"}]} for s in secs for n in (1, 2)]


def test_pages_cover_the_sections_once_and_in_order():
    m = {"work": "w", "pages": [{"label": "A", "first": "1", "last": "2"}, {"label": "B", "first": "3", "last": "3"}]}
    pages, fails = build.pages_of(m, _lines("1", "2", "3"))
    assert fails == []
    assert [(p["label"], p["file"], p["sections"]) for p in pages] == [("A", "w.html", ["1", "2"]), ("B", "w-2.html", ["3"])]


def test_a_skipped_or_missing_section_is_reported():
    m = {"work": "w", "pages": [{"label": "A", "first": "1", "last": "1"}, {"label": "B", "first": "3", "last": "3"}]}
    assert any("begins at 3" in f for f in build.pages_of(m, _lines("1", "2", "3"))[1])
    m = {"work": "w", "pages": [{"label": "A", "first": "1", "last": "2"}]}
    assert any("on no page" in f for f in build.pages_of(m, _lines("1", "2", "3"))[1])


def test_a_page_holds_its_lines_spans_and_notes_and_knows_every_section():
    m = {"work": "w", "pages": [{"label": "A", "first": "1", "last": "1"}, {"label": "B", "first": "2", "last": "2"}]}
    data = {"lines": _lines("1", "2"), "notes": [{"attach": "x.1.1.1"}, {"attach": "x.2.2.1"}],
            "sense": [{"tr": "t", "spans": [{"lines": ["x.1.1", "x.1.2"], "text": "a"}, {"lines": ["x.2.1", "x.2.2"], "text": "b"}]}]}
    pages, _ = build.pages_of(m, data["lines"])
    p2 = build.page_slice(data, pages, 1)
    assert [l["id"] for l in p2["lines"]] == ["x.2.1", "x.2.2"]
    assert [sp["text"] for sp in p2["sense"][0]["spans"]] == ["b"] and p2["notes"] == [{"attach": "x.2.2.1"}]
    assert p2["page"]["index"] == 1 and [s[:2] for s in p2["page"]["sections"]] == [["1", 0], ["2", 1]]


def test_provenance_is_stored_once_per_record():
    rec = {"by": "a", "date": "2026-12-16", "status": "draft"}
    data = {"lines": [{"id": "l", "tokens": [{"id": "t1", "curated": {"gloss": dict(rec), "lemma": dict(rec)}},
                                              {"id": "t2", "curated": {"gloss": dict(rec)}}]}]}
    build.compact_provenance(data)
    assert data["prov"] == [rec] and data["lines"][0]["tokens"][1]["curated"] == {"gloss": 0}


def test_every_divided_work_lists_valid_pages():
    """Reads only committed files (manifest and gen/), so it runs without fetched sources."""
    for mp in sorted((REPO / "texts").glob("*/manifest.yaml")):
        m = yaml.safe_load(mp.read_text())
        if not m.get("pages"):
            continue
        lines = [l for f in sorted((mp.parent / "gen").glob("*.yaml")) for l in (yaml.safe_load(f.read_text()) or {}).get("lines") or []]
        pages, fails = build.pages_of(m, lines)
        assert pages and fails == [], (m["work"], fails)


def test_a_numbered_page_keeps_its_address_when_a_book_is_added_before_it():
    six = {"label": "Book 6", "first": "6", "last": "6", "number": 6}
    one, five = {"label": "Book 1", "first": "1", "last": "1"}, {"label": "Book 5", "first": "5", "last": "5", "number": 5}
    files = lambda pages, *secs: [p["file"] for p in build.pages_of({"work": "w", "pages": pages}, _lines(*secs))[0]]
    assert files([one, six], "1", "6") == ["w.html", "w-6.html"]
    assert files([one, five, six], "1", "5", "6") == ["w.html", "w-5.html", "w-6.html"]
    clash = {"work": "w", "pages": [one, five, dict(six, number=5)]}
    assert any("one address" in f for f in build.pages_of(clash, _lines("1", "5", "6"))[1])


def test_a_page_shows_its_own_picture_or_the_works(tmp_path):
    """art/works/credits.yaml keys a page's picture by its address; the other pages and the library row
    keep the work's, and check reports a picture for a page the work does not have."""
    import base64
    from weft import check
    from test_golden import _link_site
    for d in ("docs", "pipeline"):
        (tmp_path / d).symlink_to(REPO / d)
    _link_site(tmp_path)
    (tmp_path / "texts").mkdir()
    (tmp_path / "texts" / "homer-odyssey").symlink_to(REPO / "texts" / "homer-odyssey")
    art = tmp_path / "art" / "works"
    art.mkdir(parents=True)
    rec = {}
    for key in ("homer-odyssey", "homer-odyssey-9", "homer-odyssey-99"):
        (art / f"{key}.jpg").write_bytes(key.encode())
        (art / f"{key}-thumb.jpg").write_bytes(f"{key} thumb".encode())
        rec[key] = {"image": f"art/works/{key}.jpg", "thumb": f"art/works/{key}-thumb.jpg", "caption": f"Caption of {key}.", "alt": key}
    (art / "credits.yaml").write_text(yaml.dump(rec))
    build.run(tmp_path, "homer-odyssey")
    out = tmp_path / "site" / "build"
    src = lambda s: f'src="data:image/jpeg;base64,{base64.b64encode(s.encode()).decode()}"'
    for page, key in (("homer-odyssey", "homer-odyssey"), ("homer-odyssey-9", "homer-odyssey-9"), ("homer-odyssey-11", "homer-odyssey")):
        html = (out / f"{page}.html").read_text()
        assert src(key) in html and f"Caption of {key}.<" in html, page
    assert src("homer-odyssey thumb") in (out / "index.html").read_text()
    assert not (out / "homer-odyssey-99.html").exists()
    pages = [{"file": f.name} for f in out.glob("homer-odyssey*.html")]          # the books grow; book 99 will not come
    assert check.stray_pictures(tmp_path, "homer-odyssey", pages) == ["homer-odyssey-99"]
    assert check.stray_pictures(REPO, "homer-odyssey", pages) == []


def test_a_photograph_keeps_its_own_license():
    """An old object is public domain; the photograph of it may not be, and its category says so."""
    from weft.scaffold import photo_license
    assert photo_license("Public domain", ["CC-BY-4.0", "Hoby cups"]) == "CC BY 4.0"
    assert photo_license("Public domain", ["CC-BY-SA-3.0-migrated"]) == "CC BY-SA 3.0"
    assert photo_license("Public domain", ["PD-old-100"]) == "Public domain"
    assert photo_license("CC BY-SA 4.0", ["CC-BY-SA-3.0"]) == "CC BY-SA 4.0"


def test_a_data_file_is_parsed_once_but_never_read_stale(tmp_path):
    """The build keeps what it has parsed: a caller may change its copy without changing the next one's, and a file written again is read again."""
    from weft import build
    f = tmp_path / "a.yaml"
    f.write_text("lines: [1, 2]\n")
    first = build.load_yaml(f)
    first["lines"].append(3)
    assert build.load_yaml(f) == {"lines": [1, 2]}
    f.write_text("lines: [1, 2, 9]\n")
    assert build.load_yaml(f) == {"lines": [1, 2, 9]}

