"""Matching edition tokens to treebank words where the two texts differ (found on Meditations books 3 to 12)."""
from weft import treebank


def _w(n, form):
    return {"form": form, "lemma": form, "postag": "n-s---mn-", "sentence": "1", "word": str(n)}


def _stream(*forms):
    return [_w(i + 1, f) for i, f in enumerate(forms)]


def _forms(pairs):
    return [p and p["form"] for p in pairs]


def test_an_editorial_sign_takes_no_treebank_word():
    pairs, fails, cursor = treebank.reconcile_stream(["πρὸς", "†", "ἔχει"], _stream("πρὸς", "ἔχει"), 0)
    assert _forms(pairs) == ["πρὸς", None, "ἔχει"]
    assert fails == ["form-mismatch:†|(sign)"] and cursor == 2


def test_a_treebank_word_the_edition_lacks_is_skipped_and_reported():
    pairs, fails, cursor = treebank.reconcile_stream(["ὅπερ", "ποιοῦμεν"], _stream("ὅπερ", "ἕκαστον", "ποιοῦμεν"), 0)
    assert _forms(pairs) == ["ὅπερ", "ποιοῦμεν"]
    assert fails == ["treebank-extra:ἕκαστον"] and cursor == 3


def test_an_edition_word_the_treebank_lacks_takes_none_and_the_next_still_matches():
    pairs, fails, cursor = treebank.reconcile_stream(["τὸ", "μὴ", "βλέπειν"], _stream("τὸ", "βλέπειν"), 0)
    assert _forms(pairs) == ["τὸ", None, "βλέπειν"]
    assert fails == ["form-mismatch:μὴ|(none)"] and cursor == 2


def test_quotation_marks_printed_against_a_word_do_not_hide_it():
    pairs, fails, _ = treebank.reconcile_stream(["ʽθεῶν", "δεῖται.ʼ"], _stream("θεῶν", "δεῖται"), 0)
    assert _forms(pairs) == ["θεῶν", "δεῖται"] and fails == []


def test_a_crasis_whose_second_word_opens_with_a_diphthong_is_rejoined():
    pairs, fails, cursor = treebank.reconcile_stream(["ἐγᾦμαι", "καὶ"], _stream("ἐγώ-", "οἶμαι", "καὶ"), 0)
    assert _forms(pairs) == ["ἐγώ-", "καὶ"] and fails == [] and cursor == 3
    assert pairs[0]["enclitic"]["lemma"] == "οἶμαι"


def test_a_stop_or_a_dash_printed_between_two_greek_words_still_splits_them():
    from weft.draft import split_greek_words
    assert split_greek_words(["φύσιν·μὴ"]) == ["φύσιν·", "μὴ"]
    assert split_greek_words(["ἀλόγων;—λογικῶν"]) == ["ἀλόγων;", "—", "λογικῶν"]
    assert split_greek_words(["σώματος—τῷ", "ὄντι"]) == ["σώματος", "—", "τῷ", "ὄντι"]
    assert split_greek_words(["εἶναι—", "—ταῦτα", "—"]) == ["εἶναι", "—", "—", "ταῦτα", "—"]
