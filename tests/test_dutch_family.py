"""Phonology guards for the Dutch family: early modern Dutch (dutch.py), Middle and Old Dutch
(middledutch.py) and Afrikaans (afrikaans.py). Each case names the rule it exists for; a change to a
rule is checked here before the works in the language are redrafted. Run: uv run --with pytest pytest -q"""
from weft import afrikaans, dutch, middledutch


def test_dutch_schemes_differ_where_the_module_says():
    # h1596 keeps ij apart from ei and the n of -en; nl1860 has the merged ij but keeps the n; modern drops it
    assert dutch.word_ipa("mijn", "h1596")[0] == "ˈmein"
    assert dutch.word_ipa("mijn", "nl1860")[0] == "ˈmɛin"
    assert dutch.word_ipa("lopen", "h1596")[0] == "ˈloː.pən"
    assert dutch.word_ipa("lopen", "nl1860")[0] == "ˈloː.pən"
    assert dutch.word_ipa("lopen", "modern")[0] == "ˈloː.pə"
    # ou: rounded in 1596 and 1860, lowered today; ui opens between 1596 and 1860
    assert dutch.word_ipa("hout", "nl1860")[0] == "ˈhɔut" and dutch.word_ipa("hout", "modern")[0] == "ˈhʌut"
    assert dutch.word_ipa("huis", "h1596")[0] == "ˈhøys" and dutch.word_ipa("huis", "nl1860")[0] == "ˈhœys"
    # w: bilabial only in 1596
    assert dutch.word_ipa("water", "h1596")[0].startswith("ˈwaː") and dutch.word_ipa("water", "nl1860")[0].startswith("ˈʋaː")


def test_dutch_dialect_field_is_sounded_in_the_historical_schemes_only():
    et = {"n": "maar", "d": "moor"}          # Bredero's Jerolimo
    assert dutch.phonemize("maar", "h1596", etok=et)["ipa"] == "ˈmoːr"
    assert dutch.phonemize("maar", "modern", etok=et)["ipa"] == "ˈmaːr"
    fields, fails = dutch.token_fields("moor", et, {})
    assert fields.get("dialect") == "moor" and fails == []


def test_middle_dutch_reconstruction_against_classroom_reading():
    mnl = lambda w: middledutch.word_ipa(w, "mnl1260")[0]
    cls = lambda w: middledutch.word_ipa(w, "classroom")[0]
    assert mnl("sijn") == "ziːn" and cls("sijn") == "sɛin"        # long i not yet a diphthong; initial s voiced
    assert mnl("huus") == "hyːs"                                    # long u not yet ui
    assert mnl("goet") == "ɣuət" and cls("goet") == "ɣut"           # oe as a glide
    assert mnl("scone") == "ˈskoː.nə"                               # sc as sk, final -e a syllable
    assert mnl("dietsche") == "ˈdiət.sə" and cls("dietsche") == "ˈdit.sxə"        # sch after a vowel has simplified
    assert mnl("malsch") == "mals" and mnl("scande") == "ˈskan.də"
    assert mnl("dicken") == "ˈdɪ.kən"                               # ck closes the syllable: short vowel
    assert mnl("vader") == "ˈvaː.dər"                               # lengthening in the open syllable
    assert mnl("dinghen") == "ˈdɪŋ.ɣən"                             # n + gh is not ng + h
    assert mnl("ghedaen") == "ɣə.ˈdaːn"                             # the prefix is unstressed
    assert mnl("te") == "tə" and mnl("ne") == "nə"                  # the clitics (skeptic review 2026-11-06)
    assert mnl("dese") == "ˈdeː.zə" and mnl("versamet") == "vər.ˈzaː.mət" and mnl("wesse") == "ˈwɛ.sə"   # medial s voiced after a vowel or prefix, not a doubled s
    assert mnl("sconinx") == "ˈskoː.nɪŋks"                          # n before x
    assert middledutch.word_ipa("onghemaket", "mnl1260", {"syl": "on.ghe.ˈma.ket"})[0] == "ɔn.ɣə.ˈmaː.kət"


def test_old_dutch_keeps_th_and_full_unstressed_vowels():
    odt = lambda w: middledutch.word_ipa(w, "odt1100")[0]
    assert odt("thū") == "θuː"
    assert odt("vogala") == "ˈvɔ.ɣa.la"
    assert odt("hagunnan") == "ha.ˈɣu.nan"
    assert odt("unbīdan") == "un.ˈbiː.dan"


def test_middle_dutch_sounds_the_medieval_spelling_not_the_modern_one():
    # draft hands phonemize the modern form (n) as `word`; the module must read t or s instead
    r = middledutch.phonemize("goed", "mnl1260", etok={"n": "goed"}, surface="goet,")
    assert r["ipa"] == "ɣuət"
    r = middledutch.phonemize("vos", "mnl1260", etok={"n": "vos", "s": "vos"}, surface="uos")
    assert r["ipa"] == "vɔs"
    r = middledutch.phonemize("u", "mnl1260", etok={"n": "u", "s": "u"}, surface="hu")     # the scribe's unetymological h
    assert r["ipa"] == "yː"


def test_afrikaans_letter_rules():
    af = lambda w: afrikaans.word_ipa(w)[0]
    assert af("wyd") == "vəit" and af("meisie") == "ˈməi.si"        # y and ei one sound; w as v
    assert af("koud") == "kœut"                                     # ou rounded
    assert af("hoog") == "huəx" and af("Heer") == "heːr"            # oo as a glide; ee before r a plain long vowel; g voiceless
    assert af("meer") == "meːr" and af("oor") == "oːr" and af("deur") == "døːr"
    assert af("skraal") == "skrɑːl" and af("rande") == "ˈran.də"    # aa back and long; short a plain
    assert af("dit") == "dət" and af("vinnig") == "ˈfə.nəx"         # short i central; v as f; -ig
    assert af("windjie") == "ˈvəɲ.ci"                               # the diminutive: palatal stop, palatal n
    assert af("winkende") == "ˈvəŋ.kən.də"                          # n before k across the boundary
    assert af("berge") == "ˈbɛr.ɣə"                                 # g voiced after r
    assert af("kwaad") == "kwɑːt" and af("twee") == "twiə" and af("water") == "ˈvɑː.tər"   # w after a consonant is w, else v
    assert af("sê") == "sɛː" and af("môre") == "ˈmɔː.rə"
    assert af("genade") == "xə.ˈnɑː.də"                             # unstressed prefix
    afrikaans._LEX = {"vergeet": "ver.ˈgeet", "weergalm": "ˈweer.ˌgalm", "eensame": "ˈeen.ˌsa.me", "koddige": "ˈkod.di.ge"}
    try:
        assert af("vergeet") == "fər.ˈxiət" and af("weergalm") == "ˈveːr.xalm"   # g stays voiceless across a prefix or compound boundary
        assert af("eensame") == "ˈiən.sɑː.mə"                       # the second element keeps its full vowel (secondary stress)
        assert af("koddige") == "ˈkɔ.də.xə"                         # -ig- is [ə]
    finally:
        afrikaans._LEX = None
    assert af("'n") == "ə"


def test_afrikaans_respelling_marks_stress_and_glides():
    ipa = afrikaans.word_ipa("verbleek")[0]
    assert afrikaans.respell(ipa) == "fuhr-BLEE-UHK"
