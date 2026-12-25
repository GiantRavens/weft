"""The EPUB downloads a built site offers (pipeline/weft/epubs.py)."""
import json
from weft import epubs


def site(tmp_path, idx, files):
    (tmp_path / "epub").mkdir()
    (tmp_path / "epub" / "index.json").write_text(json.dumps(idx))
    for f in files:
        (tmp_path / "epub" / f).write_bytes(b"x")
    return tmp_path


IDX = {"a": {"file": "a.epub", "version": "v1", "title": "A"},
       "b": {"file": "b.epub", "version": "v2", "title": "B"},
       "ab": {"file": "ab.epub", "version": "v3", "name": "A and B", "members": ["a", "c"]}}


def test_no_index_offers_nothing(tmp_path):
    assert epubs.for_work(tmp_path, "a") is None and epubs.collections(tmp_path) == []


def test_work_links_its_own_file_and_its_collection(tmp_path):
    out = site(tmp_path, IDX, ["a.epub", "b.epub", "ab.epub"])
    e = epubs.for_work(out, "a")
    assert e["href"] == "epub/a.epub" and e["version"] == "v1"
    assert [c["title"] for c in e["also"]] == ["A and B"]
    assert epubs.for_work(out, "b")["also"] == []


def test_member_without_its_own_epub_links_only_the_collection(tmp_path):
    e = epubs.for_work(site(tmp_path, IDX, ["a.epub", "b.epub", "ab.epub"]), "c")
    assert "href" not in e and e["also"][0]["href"] == "epub/ab.epub"


def test_a_file_missing_on_disk_is_not_offered(tmp_path):
    out = site(tmp_path, IDX, ["a.epub"])          # b.epub and ab.epub named in the index, absent on disk
    assert epubs.for_work(out, "b") is None
    assert epubs.for_work(out, "a")["also"] == [] and epubs.collections(out) == []
