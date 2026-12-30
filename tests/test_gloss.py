"""weft gloss: the candidate list, the confidence rule, and the run over a made-up LSJ."""
from pathlib import Path

from weft import gloss

LSJ = ('<entryFree id="n1" key="a)nh/r"><orth>x</orth><sense n="I"><tr TEIform="tr">nar-</tr><tr>man</tr>, '
       '<tr>husband</tr>, <tr>ahám</tr></sense></entryFree>\n'
       '<entryFree id="n2" key="me/gas"><sense n="I"><tr>big</tr></sense></entryFree>')


def test_cognates_are_not_senses(tmp_path):
    (tmp_path / "grc.lsj.perseus-eng1.xml").write_text(LSJ, encoding="utf-8")
    found = gloss.entries({"anhr", "megas"}, tmp_path)
    assert found["anhr"][0]["senses"] == ["man", "husband"]
    assert found["megas"][0]["senses"] == ["big"]


def test_confidence_falls_with_choice():
    one = [{"key": "a", "senses": ["big"]}]
    assert gloss.propose(one) == ("big", 0.9, None)
    assert gloss.propose([{"key": "a", "senses": list("abcd")}]) == ("a", 0.3, "many-senses")
    assert gloss.propose(one + one)[2] == "several-entries"
    assert gloss.propose([]) == (None, 0.0, "no-entry")
    assert gloss.propose([{"key": "a", "senses": []}])[2] == "no-translation-in-entry"
