"""The teika-1235 scheme: Kyoto about 1235, before vowel pairs fused into long vowels."""
from weft import japanese as J


def r(kana, scheme):
    return J.phonemize(kana, scheme)["respell"]


def test_vowel_pairs_stay_apart_in_1235_and_fuse_later():
    assert r("てふ", "teika-1235") == "te-u"
    assert r("てふ", "hepburn") == "chō"
    assert r("けふ", "teika-1235") == "ke-u"
    assert r("けふ", "hepburn") == "kyō"


def test_consonants_of_1235():
    assert r("ひと", "teika-1235") == "fi-to"          # initial f
    assert r("かは", "teika-1235") == "ka-wa"          # medial は
    assert r("つゆ", "teika-1235") == "tu-yu"          # tu, not tsu
    assert r("みづ", "teika-1235") == "mi-du"          # du apart from zu
    assert r("こゑ", "teika-1235") == "ko-ye"
    assert r("かぜ", "teika-1235") == "ka-zhe"


def test_the_hold_mark_keeps_a_verb_ending_apart_in_the_modern_reading():
    assert r("おも'ふ", "hepburn") == "o-mo-u"
    assert r("おもふ", "hepburn") == "o-mō"


def test_the_hyakunin_isshu_counts_its_morae():
    """every poem is 5-7-5-7-7 or carries an extra mora (ji-amari) in a line; none runs short"""
    from pathlib import Path
    import yaml
    ed = yaml.safe_load((Path(__file__).parent.parent / "texts/hyakunin-isshu/edition.yaml").read_text())
    assert len(ed["sections"]) == 100
    for s in ed["sections"]:
        assert len(s["lines"]) == 5
        n = [len("".join(t["n"] for t in l["tokens"]).replace("'", "")) for l in s["lines"]]
        assert all(a >= b for a, b in zip(n, (5, 7, 5, 7, 7))), (s["id"], n)
        assert sum(n) <= 34, (s["id"], n)
