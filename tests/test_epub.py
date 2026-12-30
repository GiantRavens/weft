"""The text of an EPUB: every note is in the book, and a play names its speakers (pipeline/weft/epub.py)."""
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
