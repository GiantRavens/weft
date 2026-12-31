"""The text of an EPUB: every note is in the book, and a play names its speakers (pipeline/weft/epub.py)."""
import json
import re

import pytest
import yaml

from weft import epub


@pytest.mark.parametrize("work", ["sophocles-antigone", "beowulf", "krakumal"])
def test_every_note_and_speaker_is_in_the_book(work):
    d = epub.assemble(epub.TEXTS / work)
    m = yaml.safe_load((epub.TEXTS / work / "manifest.yaml").read_text())
    parts = epub.render(work, d, m, epub.choose_translation(d), d["schemes"][0])
    book = "".join(x for *_, x in parts)
    assert book.count('<aside class="note"') == book.count('class="nref"') == len(d["notes"]) > 0
    for *_, x in parts:                       # each reference in a file meets its note there
        assert re.findall(r'href="#(n\d+)"', x) == re.findall(r'epub:type="footnote" id="(n\d+)"', x)
    assert book.count('<p class="speaker">') == sum(bool(l.get("speaker")) for l in d["lines"])
    assert ("speakers" in epub.seen(d, None)) == (work == "sophocles-antigone")


def test_every_book_listed_is_a_whole_work_with_art():
    for w in epub.SPEC:
        assert yaml.safe_load((epub.TEXTS / w / "manifest.yaml").read_text())["extent"]["is"] == "whole", w
        assert epub.art_file(w), w


BOOK = {"words": ["a", "b"], "sounds": ["a", "b"], "glosses": ["one", "two"], "translation": ["One two."], "notes": ["n1", "n2"], "speakers": []}


def test_a_new_version_says_what_it_changed():
    d = epub.describe
    assert d(BOOK, dict(BOOK, glosses=["one", "deux"])) == "1 gloss was changed."
    assert d(BOOK, dict(BOOK, notes=["n1", "n2b", "n3", "n4"])) == "1 note was revised. 2 notes were added."
    assert d(BOOK, dict(BOOK, notes=["n1"])) == "1 note was taken out."
    assert d(BOOK, dict(BOOK, words=["a", "b", "c"], glosses=["one", "two", "three"], sounds=["a", "b", "c"])) == "1 word was added to the text."
    assert d(BOOK, BOOK) == "Small corrections."


def test_a_version_is_kept_while_the_text_is_and_the_history_grows_when_it_changes(tmp_path):
    out = tmp_path / "beowulf.epub"
    past = json.loads((epub.ART / "history.json").read_text())["beowulf"]
    last = past[-1]["version"]
    assert epub.next_history("beowulf", {}, last.split("-")[1], "2030.01.01", out) == (last, past, False)      # also with no published index
    version, before, new = epub.next_history("beowulf", {"version": last, "history": past}, "0123abcd", "2030.01.01", out)
    assert (version, before, new) == ("2030.01.01-0123abcd", past, True)
    assert epub.next_history("not-a-book-yet", {}, "0123abcd", "2030.01.01", out) == ("2030.01.01-0123abcd", [], True)


def test_the_about_page_lists_the_versions_newest_first():
    x = epub.history_html([{"version": "2026.12.25-aaaaaaaa", "what": "Old."}, {"version": "2026.12.30-bbbbbbbb", "what": "New <b>."}])
    assert x.index("2026.12.30") < x.index("2026.12.25") and "New &lt;b&gt;." in x


def test_every_fifth_line_of_verse_has_its_number_and_prose_has_none():
    def numbers(work):
        d = epub.assemble(epub.TEXTS / work)
        m = yaml.safe_load((epub.TEXTS / work / "manifest.yaml").read_text())
        return re.findall(r'<span class="num">(\d+)</span>', "".join(x for *_, x in epub.render(work, d, m, epub.choose_translation(d), d["schemes"][0])))
    assert numbers("beowulf") == [str(n) for n in range(5, 3185, 5)]
    assert numbers("sophocles-antigone")[:3] == ["5", "10", "15"] and numbers("sophocles-antigone")[-1] == "1350"
    assert numbers("epictetus-enchiridion") == []
