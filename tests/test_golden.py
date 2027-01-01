"""Golden passage guards. Run: uv run --with pytest pytest -q"""
import re
from pathlib import Path

import shutil

import pytest
import yaml

from weft import check, draft, greek, latin, norse

REPO = Path(__file__).resolve().parents[1]


def sources_present(work: Path) -> bool:
    """True when every source the manifest pins is on disk. Sources are fetched by `weft acquire`
    and never committed, so on a fresh clone (and in CI) the draft-reproduction checks skip and
    the phonology and selftest checks still run."""
    m = yaml.safe_load((work / "manifest.yaml").read_text())
    specs = [m["edition"], m.get("treebank") or {}] + m.get("translations", []) + m.get("sources_extra", [])
    return all((work / s["file"]).exists() for s in specs if s.get("file"))
WORK = REPO / "texts" / "homer-odyssey"
Q = yaml.safe_load((REPO / "pipeline/weft/data/grc_quantities.yaml").read_text())

# Hand-verified expectations: the cases each rule exists for.
EXPECT = {
    # word: (restored respell, erasmian respell)
    "ἄνδρα": ("AN-dra", "AN-dra"),                 # stop+liquid onset
    "ἔννεπε": ("EN-ne-pe", "EN-ne-pe"),            # geminate split
    "μοῦσα": ("MOO-sa", "MOO-sa"),                 # circumflex on ου
    "πολλὰ": ("pol-la", "pol-LA"),                 # grave: no pitch rise, but Erasmian stress
    "πλάγχθη": ("PLANGKʰ-tʰê", "PLANGKH-thay"),   # γ before velar = ng; aspirates
    "ψυχὴν": ("psüü-kʰên", "psüü-KHAYN"),          # quantity table long upsilon
    "πόντῳ": ("PON-tawi", "PON-toh"),              # iota subscript: sounded vs silent
    "ἱέμενός": ("hee-E-me-NOS", "hee-E-me-NOS"),   # rough breathing, enclitic double accent
    "ἀφείλετο": ("a-PʰAY-le-to", "a-FAY-le-to"),   # spurious diphthong ει; φ
    "Ἠελίοιο": ("ê-e-LI-oy-o", "ay-e-LI-oy-o"),    # hiatus vs diphthong
    "δʼ": ("d’", "d’"),                            # elided particle
}


def test_expectations():
    for w, (r, e) in EXPECT.items():
        assert greek.phonemize(w, "restored", Q)["respell"] == r, w
        assert greek.phonemize(w, "erasmian", Q)["respell"] == e, w


def test_draft_is_deterministic_and_matches_committed_gen():
    if sources_present(WORK):   # draft needs the licensed sources; CI has none
        before = (WORK / "gen/book01.yaml").read_text()
        report = draft.run(WORK)
        after = (WORK / "gen/book01.yaml").read_text()
        assert before == after, "draft output changed: review the diff, then commit the new gen"
        # all 24 books
        assert report["counts"] == {"lines": 444 + 434 + 497 + 847 + 493 + 331 + 347 + 586 + 566 + 573 + 640 + 453 + 440 + 533 + 557 + 480 + 606 + 428 + 604 + 394 + 434 + 501 + 371 + 548,
                                    "tokens": 3175 + 3183 + 3584 + 6107 + 3624 + 2418 + 2473 + 4208 + 4041 + 4145 + 4533 + 3256 + 3157 + 3875 + 4024 + 3478 + 4381 + 3097 + 4368 + 2805 + 3117 + 3555 + 2683 + 3906}
        assert report["shift_left"] == []


def test_connected_speech():
    """Pin 18: the proem spoken whole. Elision and clitics are tied (‿); the correptions are the four
    places the hexameter's dactyls need a long final vowel or diphthong read short."""
    import unicodedata as ud
    nfc = lambda x: ud.normalize("NFC", x)
    g = yaml.safe_load(nfc((WORK / "gen/book01.yaml").read_text()))
    ph = {l["id"]: l["phrase"]["restored"] for l in g["lines"]}
    assert ph["od.1.1"]["ipa"].startswith("án.dra‿moj én.ne.pe")          # μοι ἔννεπε: correption
    assert ph["od.1.3"]["ipa"].startswith("pol.lɔ̂ːn d‿an.tʰrɔ́ː.pɔːn")      # δʼ ἀνθρώπων: elision
    assert "d‿hó ɡ‿en‿pón.tɔːi" in ph["od.1.4"]["ipa"]                    # two elisions, then ἐν leans forward
    assert "kàj hɛː.mîːn" in ph["od.1.10"]["ipa"]                         # καὶ ἡμῖν: diphthong to glide
    proem = {f"od.1.{n}" for n in range(1, 11)}    # the golden passage; the rest of book 1 has its own correptions
    assert sum(r["respell"].count("˘") for k, r in ph.items() if k in proem) == 4
    # the later scheme ties the same words but keeps the long vowels: correption is the verse's, scheme one only
    er = g["lines"][0]["phrase"]["erasmian"]["respell"]
    assert er.startswith("AN-dra‿moy EN-ne-pe") and "˘" not in er
    # clitics from the spelling, and the article told from the pronoun by its lemma
    assert greek.clitic("μοι") == "en" and greek.clitic("τις") == "en" and greek.clitic("ἐν") == "pro"
    assert greek.clitic("οἱ", "ὁ") == "pro" and greek.clitic("οἱ", "ἕ") == "en"
    assert greek.clitic("ἄνδρα") is None and greek.clitic("δʼ") is None     # accented; elided
    assert nfc(greek._correpted("pɛ̂ː")) == nfc("pɛ̂") and nfc(greek._correpted("kaì")) == nfc("kàj")
    # the scanner names the words it shortened, by their index among the printed words
    _, _, corr = greek.scan_hexameter("ἄνδρα μοι ἔννεπε, μοῦσα, πολύτροπον, ὃς μάλα πολλὰ".split(), Q, detail=True)
    assert corr == [1]


def test_the_proem_is_as_it_was_ruled():
    """The golden passage, Odyssey 1.1-10: its English word by word, and the thirteen words ruled on 2027-01-01. Change it by hand only."""
    from weft.build import assemble
    by = {l["id"]: l["tokens"] for l in assemble(WORK)["lines"][:10]}
    assert [" ".join(t["gloss"] for t in by[f"od.1.{n}"]) for n in range(1, 11)] == [
        "man to-me tell O-Muse of-many-turns who very much",
        "was-driven-wandering after of-Troy holy citadel he-sacked",
        "of-many and of-men he-saw cities and mind he-came-to-know",
        "many-things and he indeed on sea suffered pains his-own in heart",
        "striving-to-win his-own both life and homecoming of-comrades",
        "but not-even so comrades he-rescued eager though",
        "of-themselves for by-their-own by-reckless-follies they-perished",
        "fools who down cattle of-Hyperion of-the-Sun",
        "ate but he from-them took-away of-return day",
        "of-these-things from-somewhere at-least O-goddess O-daughter of-Zeus tell also to-us"]
    tag = lambda i: (lambda t: (t["lemma"], t["morph"]))(by[i.rsplit(".", 1)[0]][int(i.rsplit(".", 1)[1]) - 1])
    assert tag("od.1.4.9") == ("ἑός", "a-s---ma-") and tag("od.1.5.2") == ("ἑός", "a-s---fa-")
    assert {tag(i)[1][0] for i in ("od.1.4.3", "od.1.9.3", "od.1.9.4", "od.1.10.1")} == {"p"} and tag("od.1.6.2")[1][0] == "d"
    assert {tag(i)[1][5] for i in ("od.1.6.5", "od.1.7.5", "od.1.9.5")} == {"m"} and tag("od.1.6.6")[1][5] == "e"


def test_check_passes():
    r = check.run(REPO, "homer-odyssey")
    assert r["ok"], r["problems"]


LQ = yaml.safe_load((REPO / "pipeline/weft/data/lat_quantities.yaml").read_text())
LATIN = {
    # word: (classical, ecclesiastical)
    "dicere": ("DEE-ke-re", "DEE-che-re"),          # light penult: stress the antepenult; soft c
    "mutastis": ("moo-TAAS-tis", "moo-TAS-tees"),   # closed penult is heavy
    "primaque": ("pree-MAA-kwe", "pree-MA-kwe"),     # enclitic pulls stress to the host's last syllable
    "caelum": ("KAI-lum", "CHE-loom"),               # ae: ai vs e
    "vos": ("wohs", "vos"),                          # v = w; monosyllable unstressed caps
    "iunctarum": ("yoongk-TAA-rum", "yoongk-TA-room"),  # consonantal i; n before c = ng
    "dixere": ("deek-SAY-re", "deek-SE-re"),         # x makes position
    "chaos": ("KʰA-os", "KA-os"),                    # Greek aspirate
}


def test_latin_expectations():
    for w, (c, e) in LATIN.items():
        assert latin.phonemize(w, "classical", LQ)["respell"] == c, w
        assert latin.phonemize(w, "ecclesiastical", LQ)["respell"] == e, w
    assert latin.phonemize("agnus", "ecclesiastical", {})["respell"] == "A-nyoos"


def test_virgil_aeneid():
    """Books 1 to 6 whole, each a page: every line scanned from the poem's own tables of lengths, thirty-three of them half-lines."""
    from weft.build import assemble
    work = REPO / "texts" / "virgil-aeneid"
    if sources_present(work):   # draft needs the pinned sources; CI has none
        before = [(work / f"gen/book0{b}.yaml").read_text() for b in (1, 2, 3, 4, 5, 6)]
        report = draft.run(work)
        assert [(work / f"gen/book0{b}.yaml").read_text() for b in (1, 2, 3, 4, 5, 6)] == before
        assert report["counts"] == {"lines": 756 + 804 + 718 + 705 + 871 + 901, "tokens": 4880 + 5179 + 4532 + 4573 + 5559 + 5849} and report["failures"] == {}
    r = check.run(REPO, "virgil-aeneid")
    assert r["ok"], r["problems"]
    lines = {ln["id"]: ln for ln in assemble(work)["lines"]}
    assert lines["aen.1.1"]["text"] == "Arma virumque cano, Troiae qui primus ab oris"
    assert lines["aen.1.1"]["metre"] == "—◡◡|—◡◡|——|——|—◡◡|—×"
    assert all(ln.get("metre") for ln in lines.values())
    assert [i for i, ln in lines.items() if ln["metre"].count("|") < 5] == [
        "aen.1.534", "aen.1.560", "aen.1.636", *(f"aen.2.{n}" for n in (66, 233, 346, 468, 614, 623, 640, 720, 767, 787)),
        *(f"aen.3.{n}" for n in (218, 316, 340, 470, 527, 640, 661)), *(f"aen.4.{n}" for n in (44, 361, 400, 503, 516)), *(f"aen.5.{n}" for n in (294, 322, 574, 653, 792, 815)), "aen.6.94", "aen.6.835"]
    assert lines["aen.1.267"]["metre"].endswith("|—◡◡|—×")        # Iulus has three syllables
    words = {t["id"]: t for ln in lines.values() for t in ln["tokens"]}
    assert words["aen.1.656.3"]["surface"] == "iter"                # the printed book has a misprint
    assert words["aen.1.30.3"]["sound"]["classical"]["ipa"] == "ˈda.na.ʊm"      # Danaum: a and u stay apart
    assert "“" in lines["aen.1.37"]["text"]                        # speeches are marked
    # book 2: a passage in brackets has one pair, an inner speech single marks, and lines without a treebank word are whole
    assert lines["aen.2.567"]["text"].startswith("[") and lines["aen.2.588"]["text"].endswith("]")
    assert not any(c in lines[f"aen.2.{n}"]["text"] for n in range(568, 588) for c in "[]")
    assert (words["aen.2.116.1"]["surface"], words["aen.2.116.1"]["lead"]) == ("Sanguine", "‘")
    assert not words["aen.2.1.1"].get("tb") and words["aen.2.1.1"]["lemma"] == "conticesco" and all(words[w].get("morph") for w in words)
    # book 4: the words of the printed book, a speech that stops halfway, and the lines Greenough brackets
    assert (words["aen.4.94.7"]["surface"], words["aen.4.361.2"]["surface"]) == ("nomen", "non")
    assert lines["aen.4.361"]["text"] == "Italiam non sponte sequor.”"
    assert [n for n in range(1, 706) if lines[f"aen.4.{n}"]["text"].startswith("[")] == [126, 273, 528]
    # book 3: no treebank, a bracketed line, two misprints of the file, and four scansions the scanner had to learn or be given
    assert [n for n in range(1, 719) if lines[f"aen.3.{n}"]["text"].startswith("[")] == [595]
    assert not any(t.get("tb") for i, t in words.items() if i.startswith("aen.3.")) and all(t.get("morph") for i, t in words.items() if i.startswith("aen.3."))
    assert words["aen.3.668.1"]["surface"] == "verrimus" and lines["aen.3.549"]["metre"].endswith("|——|—×")
    assert lines["aen.3.211"]["metre"] == "—◡◡|—◡◡|——|——|—◡◡|—×" and lines["aen.3.161"]["metre"] == "——|——|——|—◡◡|—◡◡|—×"
    assert lines["aen.3.464"]["metre"] == "—◡◡|——|—◡◡|——|—◡◡|—×" and lines["aen.3.363"]["metre"] == "—◡◡|——|——|——|—◡◡|—×"
    assert (words["aen.3.1.1"]["lemma"], words["aen.3.718.6"]["lemma"]) == ("postquam", "quiesco")
    assert words["aen.4.1.1"]["lemma"] == "at" and words["aen.4.705.7"]["lemma"] == "recedo"
    # book 5: no treebank, three words in brackets, a slip of the printed book and a shortened hiatus
    assert sum(i.startswith("aen.5.") for i in lines) == 871
    assert "[" in lines["aen.5.595"]["text"] and words["aen.5.182.4"]["surface"] == "revomentem"
    assert not any(t.get("tb") for i, t in words.items() if i.startswith("aen.5.")) and all(t.get("morph") for i, t in words.items() if i.startswith("aen.5."))
    assert lines["aen.5.261"]["metre"] == "—◡◡|—◡◡|—◡◡|—◡◡|—◡◡|—×"
    assert lines["aen.5.1"]["text"].startswith("Interea medium Aeneas")
    # book 6: a misprint that only the meter shows, a line that runs on, a shortened vowel, and the lines Greenough brackets
    assert words["aen.6.684.7"]["surface"] == "vidit" and lines["aen.6.684"]["metre"].endswith("|—◡◡|—×")
    assert lines["aen.6.602"]["text"].endswith("cadentique") and lines["aen.6.602"]["metre"].count("|") == 5
    assert lines["aen.6.507"]["metre"] == "—◡◡|—◡◡|——|—◡◡|—◡◡|—×"
    assert [n for n in range(1, 902) if lines[f"aen.6.{n}"]["text"].startswith("[")] == [242, 601, 702, 716, 901]
    assert (words["aen.6.851.5"]["surface"], words["aen.6.851.5"]["lemma"]) == ("Romane", "Romanus") and words["aen.6.295.1"].get("tb")


def test_ovid_draft_and_check():
    work = REPO / "texts" / "ovid-metamorphoses"
    if sources_present(work):   # draft needs the licensed sources; CI has none
        before = (work / "gen/book01.yaml").read_text()
        report = draft.run(work)
        assert (work / "gen/book01.yaml").read_text() == before
        assert report["counts"] == {"lines": 779, "tokens": 5093}   # the whole of book 1
        # the treebank annotates selections of book 1 (manifest predicted_gaps): its gaps and the stream
        # alignment are reported as telemetry, and curated/ fills them; any other class is a regression
        known = {"no-treebank-line", "no-treebank-word", "treebank-extra", "morph-empty-declinable",
                 "stream-resync", "form-mismatch", "quantity-unknown", "metre-ambiguous"}
        assert set(report["failures"]) <= known, report["failures"]
        assert report["failures"].get("metre-ambiguous", 0) <= 1
    r = check.run(REPO, "ovid-metamorphoses")
    assert r["ok"], r["problems"]


NORSE = {
    # word: (old-norse, modern-icelandic)
    "Gáttir": ("GAAT-tir", "GOWT-tir"),        # acute = long; á diphthongized today
    "allar": ("AL-lar", "AT-lar"),              # modern ll = tl
    "frændr": ("frêndr", "FRAIN-dür"),          # modern epenthetic u before final r
    "orðstírr": ("ORDHS-teerr", "ORDHS-teerr"), # no epenthesis after rr
    "hvar": ("khwar", "kvar"),                  # hv
    "því": ("thwee", "thvee"),                  # þ, v = w in Old Norse
    "einn": ("einn", "aytn"),                   # modern nn after long vowel = tn
    "aldregi": ("ALD-re-ghi", "ALD-re-ghi"),    # g after a vowel is a fricative
}


def test_norse_expectations():
    for w, (o, m) in NORSE.items():
        assert norse.phonemize(w, "old-norse")["respell"] == o, w
        assert norse.phonemize(w, "modern-icelandic")["respell"] == m, w


def test_havamal_draft_and_check():
    work = REPO / "texts" / "edda-havamal"
    if sources_present(work):   # draft needs the licensed sources; CI has none
        before = (work / "gen/stanzas.yaml").read_text()
        report = draft.run(work)
        assert (work / "gen/stanzas.yaml").read_text() == before
        assert report["counts"] == {"lines": 1086, "tokens": 4046}   # all 164 stanzas (2026-10-04)
    r = check.run(REPO, "edda-havamal")
    assert r["ok"], r["problems"]


def test_vafthrudnismal_draft_and_check():
    """The first work built end to end with weft scaffold, pin (heimskringla, converted to stanza-text), overlay and image."""
    work = REPO / "texts" / "edda-vafthrudnismal"
    if sources_present(work):
        before = (work / "gen/stanzas.yaml").read_text()
        report = draft.run(work)
        assert (work / "gen/stanzas.yaml").read_text() == before
        assert report["counts"] == {"lines": 335, "tokens": 1235}   # all 55 stanzas (2026-10-08)
    gen = yaml.safe_load((work / "gen/stanzas.yaml").read_text())
    titles = {l["stanza"]: l.get("stanza_title") for l in gen["lines"]}
    assert titles[1] == "Stanza 1 · Óðinn kvað" and titles[2] == "Stanza 2 · Frigg kvað" and titles[5] is None   # 5 is narrative
    r = check.run(REPO, "edda-vafthrudnismal")
    assert r["ok"], r["problems"]


def test_grimnismal_draft_and_check():
    work = REPO / "texts" / "edda-grimnismal"
    if sources_present(work):
        before = (work / "gen/stanzas.yaml").read_text()
        report = draft.run(work)
        assert (work / "gen/stanzas.yaml").read_text() == before
        assert report["counts"] == {"lines": 361, "tokens": 1216}   # all 54 stanzas (2026-10-08)
    gen = yaml.safe_load((work / "gen/stanzas.yaml").read_text())
    assert all(l.get("stanza_title") is None for l in gen["lines"])   # a monologue: the prose names the speaker, the stanzas do not
    r = check.run(REPO, "edda-grimnismal")
    assert r["ok"], r["problems"]


def test_lokasenna_draft_and_check():
    work = REPO / "texts" / "edda-lokasenna"
    if sources_present(work):
        before = (work / "gen/stanzas.yaml").read_text()
        report = draft.run(work)
        assert (work / "gen/stanzas.yaml").read_text() == before
        assert report["counts"] == {"lines": 396, "tokens": 1494}   # all 65 stanzas; +6 lines in 23 and 33, recovered by pin 72
    gen = yaml.safe_load((work / "gen/stanzas.yaml").read_text())
    titles = {l["stanza"]: l.get("stanza_title") for l in gen["lines"]}
    assert titles[1] is None and titles[2] == "Stanza 2 · Eldir kvað" and titles[57] == "Stanza 57 · Þá kom Þórr at ok kvað"
    assert sum(1 for t in titles.values() if t) == 59
    r = check.run(REPO, "edda-lokasenna")
    assert r["ok"], r["problems"]


def test_heyne_and_old_english():
    from weft import oldenglish as oe
    assert oe.heyne_to_macron("Hwät") == "Hwæt"            # ä is short æ
    assert oe.heyne_to_macron("æghwylc") == "ǣghwylc"      # plain æ is long ǣ
    assert oe.heyne_to_macron("geâr-dagum") == "gēar-dagum"  # accent on the diphthong's second vowel
    assert oe.heyne_to_macron("þreátum") == "þrēatum"
    P = {"oftēah": "of"}
    cases = {
        "Gār-Dena": "GAAHR-de-nah",        # compound: first element stressed
        "gēar-dagum": "YǢAR-dah-ghum",     # g before a front vowel = y; g between back vowels = gh
        "meodo-setla": "MEO-do-se-tlah",   # s after a compound boundary stays voiceless
        "gefrūnon": "ye-FROO-non",         # ge- is never stressed
        "oftēah": "of-TǢAKH",              # verb prefix from the stress table
        "Scyld": "shüld",                  # sc = sh; y = ü
        "frōfre": "FROH-vre",              # f between voiced sounds = v
        "cyning": "KÜ-ning",               # c before y stays k; final ng sounds its g
        "bearnum": "BÆAR-num",             # be before a is the root diphthong ea, not the prefix
        "middan-geard": "MID-dahn-yæard",  # a compound's second element begins as a word: g = y, n not ng
        "ēci": "AY-chi",                   # c between front vowels = ch (Northumbrian ēci, West Saxon ēce)
    }
    for w, want in cases.items():
        assert oe.phonemize(w, "west-saxon", {}, prefixes=P)["respell"] == want, w


def test_beowulf_draft_and_check():
    work = REPO / "texts" / "beowulf"
    if sources_present(work):   # draft needs the licensed sources; CI has none
        before = (work / "gen/lines.yaml").read_text()
        report = draft.run(work)
        assert (work / "gen/lines.yaml").read_text() == before
        assert report["counts"] == {"lines": 3184, "tokens": 17394}   # the whole poem, in the edition's numbering
        # the one known failure: the margin misprints 2475 as 2175 (manifest predicted_gaps)
        assert report["failures"] == {"margin-number-mismatch": 1}
        g = yaml.safe_load((work / "gen/lines.yaml").read_text())
        L = {l["id"]: l for l in g["lines"]}
        # the edition's dashes and inner quotation marks are punctuation, not part of a word
        assert [t["surface"] for t in L["beo.266"]["tokens"]][-1] == "eorðan"
        assert L["beo.2048"]["tokens"][0]["surface"] == "Meaht" and L["beo.338"]["tokens"][0]["surface"] == "Wēn'"
        # the caesura is counted after punctuation merges: wunden opens the b-verse of the damaged 3152
        assert [t["surface"] for t in L["beo.3152"]["tokens"] if t.get("caesura")] == ["wunden"]
    r = check.run(REPO, "beowulf")
    assert r["ok"], r["problems"]


def test_grettir_draft_and_check():
    work = REPO / "texts" / "saga-grettir"
    if sources_present(work):   # draft needs the licensed sources; CI has none
        before = (work / "gen/chapter14.yaml").read_text()
        report = draft.run(work)
        assert (work / "gen/chapter14.yaml").read_text() == before
        assert report["counts"] == {"lines": 1540, "tokens": 18032}   # chapters 14-34, prose and verse
        assert report["failures"] == {}
    r = check.run(REPO, "saga-grettir")
    assert r["ok"], r["problems"]


def test_koine_and_john():
    k = {"λόγος": "LO-ghos", "ἐγένετο": "e-YE-ne-to", "αὐτοῦ": "av-TOO", "καὶ": "KE",
         "κατέλαβεν": "ka-TE-la-ven", "φαίνει": "FE-nee", "οὗτος": "OO-tos"}
    for w, want in k.items():
        assert greek.phonemize(w, "koine")["respell"] == want, w
    work = REPO / "texts" / "nt-john"
    if sources_present(work):   # draft needs the licensed sources; CI has none
        before = (work / "gen/chapter01.yaml").read_text()
        report = draft.run(work)
        assert (work / "gen/chapter01.yaml").read_text() == before
        assert report["counts"] == {"lines": 18, "tokens": 252}   # John 1:1-18, the prologue
    r = check.run(REPO, "nt-john")
    assert r["ok"], r["problems"]


def test_hebrew_and_genesis():
    from weft import hebrew as he
    cases = [  # (word, silluq, tiberian, modern-israeli)
        ("בְּרֵאשִׁ֖ית", False, "ba-ray-SHEETH", "be-re-SHEET"),    # vocal shewa; soft ת; hard בּ
        ("בָּרָ֣א", False, "baw-RAW", "ba-RA"),                       # qamets = ɔ; quiescent aleph
        ("וְר֣וּחַ", False, "va-ROO-aḥ", "ve-ROO-akh"),                # shureq; furtive patah
        ("א֑וֹר", False, "ʾohr", "or"),                               # holam waw after aleph
        ("הָאָֽרֶץ", True, "haw-ʾAW-reṣ", "ha-A-rets"),               # silluq marks the stress
        ("הַשָּׁמַ֖יִם", False, "hash-shaw-MA-yim", "ha-sha-MA-yeem"),  # gemination: Tiberian only
        ("וַֽיְהִי", False, "vay-hee", "vay-hee"),                      # before maqaf: unstressed
    ]
    for w, sil, t, m in cases:
        assert he.phonemize(w, "tiberian", silluq=sil)["respell"] == t, w
        assert he.phonemize(w, "modern-israeli", silluq=sil)["respell"] == m, w
    work = REPO / "texts" / "tanakh-genesis"
    if sources_present(work):   # draft needs the licensed sources; CI has none
        before = (work / "gen/chapter01.yaml").read_text()
        report = draft.run(work)
        assert (work / "gen/chapter01.yaml").read_text() == before
        assert report["counts"] == {"lines": 34, "tokens": 469}   # Genesis 1:1-2:3, the creation account
    g1 = yaml.safe_load((work / "gen/chapter01.yaml").read_text())
    lahem = next(t for l in g1["lines"] for t in l["tokens"] if t["id"] == "gen.1.28.5")
    assert lahem["lemma"] == "לְ"            # a preposition with a pronoun suffix is its own word
    r = check.run(REPO, "tanakh-genesis")
    assert r["ok"], r["problems"]


def test_chinese_and_libai():
    from weft import chinese as zh
    assert zh.tang_tone("ngiuæt") == "entering"
    assert zh.tang_tone("giǔ") == "rising"
    assert zh.tang_tone("dhì") == "departing"
    assert zh.tang_tone("guɑng") == "level"
    assert zh.tang_final("shriɑng") == "ɑng"
    work = REPO / "texts" / "libai-jingyesi"
    if sources_present(work):   # draft needs the licensed sources; CI has none
        before = (work / "gen/lines.yaml").read_text()
        report = draft.run(work)
        assert (work / "gen/lines.yaml").read_text() == before
        assert report["counts"] == {"lines": 4, "tokens": 20}
        assert report["failures"] == {"reading-from-variant": 1}      # 鄉 borrows from 鄕, by design
        g = yaml.safe_load(before)
        assert [l["metre"] for l in g["lines"]] == [
            "○○○●○ · rhyme -ɑng", "○●●●○ · rhyme -ɑng", "●○○○● · rhyme -uæt", "○○○●○ · rhyme -ɑng"]
    r = check.run(REPO, "libai-jingyesi")
    assert r["ok"], r["problems"]


def test_runes():
    from weft import runic
    assert runic.to_runes("hlewagastiz", "elder") == ("ᚺᛚᛖᚹᚨᚷᚨᛊᛏᛁᛉ", [])
    assert runic.to_runes("stonta", "younger-short-twig") == ("ᛌᛐᚬᚿᛐᛆ", [])     # ᚬ spells nasal a
    assert runic.to_runes("fuþarkgwhnijpïzstbemlŋdo", "elder")[0] == "ᚠᚢᚦᚨᚱᚲᚷᚹᚺᚾᛁᛃᛈᛇᛉᛊᛏᛒᛖᛗᛚᛜᛞᛟ"
    cases = {("Hlewagastiz", "pn"): "HLE-wa-ghas-tiz",   # g between vowels is a fricative; z stays z
             ("tawidō", "pn"): "TA-wi-dhoh",             # d between vowels = dh; macron = long
             ("standa", "oen"): "STAN-da",               # sound from the normalized form, not the runes
             ("faigian", "oen"): "FAI-ghi-an"}
    for (w, d), want in cases.items():
        assert runic.phonemize(w, dialect=d)["respell"] == want, w
    # one inscription per work since the 2026-10-09 split; together the same 4 lines and 41 tokens
    for name, counts in (("runes-kylver", {"lines": 1, "tokens": 24}), ("runes-gallehus", {"lines": 1, "tokens": 5}),
                         ("runes-rok", {"lines": 2, "tokens": 12})):
        work = REPO / "texts" / name
        if sources_present(work):
            before = (work / "gen/inscriptions.yaml").read_text()
            report = draft.run(work)
            assert (work / "gen/inscriptions.yaml").read_text() == before
            assert report["counts"] == counts
            assert report["failures"] == {}
        r = check.run(REPO, name)
        assert r["ok"], (name, r["problems"])


def test_anglo_latin_and_magna_carta():
    q = LQ
    cases = {"judicium": ("joo-DEE-tsee-oom", "yoo-DI-ki-um"),   # j = dʒ; ci before a vowel = tsi
             "legem": ("LE-jem", "LAY-gem"),                      # soft g before e
             "homo": ("O-mo", "HO-mo"),                           # h silent
             "imprisonetur": ("eem-pree-zo-NE-toor", "im-pri-so-NAY-tur"),  # s between vowels = z
             "utlagetur": ("oot-la-JE-toor", "ut-la-GAY-tur")}    # tl is not a Latin onset
    for w, (a, c) in cases.items():
        assert latin.phonemize(w, "anglo-latin", q)["respell"] == a, w
        assert latin.phonemize(w, "classical", q)["respell"] == c, w
    work = REPO / "texts" / "magna-carta"
    if sources_present(work):
        before = (work / "gen/sections.yaml").read_text()
        report = draft.run(work)
        assert (work / "gen/sections.yaml").read_text() == before
        assert report["counts"] == {"lines": 4, "tokens": 43}
        assert report["failures"] == {}             # includes: every line found verbatim in McKechnie
    r = check.run(REPO, "magna-carta")
    assert r["ok"], r["problems"]


def test_church_latin_mihi_and_nihil():
    """The church reading drops h, except in mihi, nihil and their compounds, where it is k."""
    from weft import latin
    say = lambda w: latin.phonemize(w, "ecclesiastical")["respell"]
    assert [say(w) for w in ("mihi", "nihil", "nihilominus")] == ["MEE-kee", "NEE-keel", "nee-kee-LO-mee-noos"]
    assert [say(w) for w in ("homo", "trahit")] == ["O-mo", "TRA-eet"]


def test_danish_medieval_latin():
    """Latin in Denmark around 1200 (Saxo), read from Holder's medieval spellings."""
    q = LQ
    cases = {"gracia": "GRA-see-a",          # ci before a vowel; c before i = s
             "gratia": "GRA-see-a",          # ti before a vowel takes the value of ci
             "Regnerus": "REG-ne-roos",      # g hard before n; no quantity, so the antepenult
             "Iuarus": "EE-va-roos",         # iu before a vowel is I + v, not j + u
             "michi": "MEE-kee",             # ch = k
             "mihi": "MEE-kee",              # h between vowels in mihi = k, as michi shows
             "nichil": "NEE-keel",
             "celum": "SE-loom",             # e for ae
             "caelum": "SE-loom",
             "cuius": "KOO-yoos",            # i between vowels = j
             "uirtus": "VEER-toos",          # initial u before a vowel = v
             "Siuardus": "see-VAR-doos",     # u between vowels = v; closed penult stressed
             "Syuardus": "see-VAR-doos",     # y = i
             "homo": "HO-mo",                 # h sounded
             "incipit": "EEN-see-peet",      # n stays n before soft c
             "quia": "KVEE-a"}               # the u of qu is not a vowel, so i stays a vowel
    for w, want in cases.items():
        assert latin.phonemize(w, "danish-medieval", q)["respell"] == want, w
    assert latin.phonemize("gracia", "as-first-read", q, dialect="danish")["respell"] == "GRA-see-a"
    assert latin.SCHEME_LABELS["danish-medieval"] == "As first read: Latin in Denmark around 1200 (approximate)"
    assert latin.phonemize("cuius", "danish-medieval", q)["known"]          # through the table's cujus
    # the existing schemes are untouched by the new one
    assert latin.phonemize("caelum", "anglo-norman", q)["respell"] == "TSE-lüm"


def test_national_latin_and_science():
    q = LQ
    eng = {"statu": "STAY-tyoo", "mutare": "myoo-TAY-ree", "omne": "OM-nee", "nisi": "NYE-sye",
           "Mutationem": "myoo-ta-shi-OH-nem", "actiones": "ak-shi-OH-neez", "viribus": "VI-ri-bus",
           "contrarias": "kon-TRAY-ri-as"}
    fr = {"Ego": "e-GO", "cogito": "ko-zhee-TO", "sum": "som", "tempore": "tan-po-RE", "omnium": "om-nee-OM"}
    for w, want in eng.items():
        assert latin.phonemize(w, "as-first-read", q, dialect="english")["respell"] == want, w
    for w, want in fr.items():
        assert latin.phonemize(w, "as-first-read", q, dialect="french")["respell"] == want, w
    # Descartes and Newton, one page each since the 2026-10-09 split; together the same 10 lines and 91 tokens
    for name, counts in (("descartes-principia", {"lines": 4, "tokens": 32}), ("newton-principia", {"lines": 6, "tokens": 59})):
        work = REPO / "texts" / name
        if sources_present(work):
            before = (work / "gen/sections.yaml").read_text()
            report = draft.run(work)
            assert (work / "gen/sections.yaml").read_text() == before
            assert report["counts"] == counts
            assert report["failures"] == {}             # every line verbatim in its own source
        r = check.run(REPO, name)
        assert r["ok"], (name, r["problems"])


def test_japanese_and_basho():
    from weft import japanese as jp
    assert jp.phonemize("かはづ", "edo-1686")["respell"] == "ka-wa-dzu"   # medial は = wa; づ = dzu
    assert jp.phonemize("かはづ", "modern")["respell"] == "ka-wa-zu"
    assert jp.phonemize("ふるいけ", "modern")["syllables"] == 4           # morae, not syllables
    work = REPO / "texts" / "basho-furuike"
    if sources_present(work):
        before = (work / "gen/sections.yaml").read_text()
        report = draft.run(work)
        assert (work / "gen/sections.yaml").read_text() == before
        assert report["counts"] == {"lines": 27, "tokens": 68}   # nine haiku, 1680-1694
        assert report["failures"] == {}
    g = yaml.safe_load((work / "gen/sections.yaml").read_text())
    assert [l["metre"] for l in g["lines"] if l["id"].startswith("ba.1686.")] == ["5 morae", "7 morae", "5 morae"]
    r = check.run(REPO, "basho-furuike")
    assert r["ok"], r["problems"]


def test_sanskrit_accent_strokes_decode():
    """Rigveda 1.1.1ab: the Devanagari accent strokes decode to the raised syllables written as
    acutes in the transliteration, and the gāyatrī pādas scan 8 + 8."""
    from weft import sanskrit as S
    deva = "अ॒ग्निमी॑ळे पु॒रोहि॑तं य॒ज्ञस्य॑ दे॒वमृ॒त्विज॑म् ।"
    words = ["agním", "īḷe", "puróhitaṃ", "yajñásya", "devám", "ṛtvíjam"]
    iast, marks = S.devanagari(deva)
    assert iast == S.strip_accents("".join(words))
    decoded = S.decode_marks(marks)
    written = S.accents_from_words(words)
    assert [d == "U" for d in decoded] == [w == "U" for w in written]
    assert S.metre(words, [3]) == ("—◡——◡—◡—|——◡—◡—◡×", [8, 8])
    assert S.phonemize("agním")["respell"] == "uhg-NIM"
    assert S.strip_accents("yaśásaṃ") == "yaśasaṃ"      # ś survives accent stripping


def test_voluspa_complete_and_annotated():
    """The whole Völuspá: 66 stanzas, every token hand-annotated (no treebank), every line scanned."""
    r = check.run(REPO, "edda-voluspa")
    assert r["ok"], r["problems"]
    g = yaml.safe_load((REPO / "texts/edda-voluspa/gen/stanzas.yaml").read_text())
    assert len({l["id"].split(".")[1] for l in g["lines"]}) == 66


def test_new_languages_check():
    """Akkadian, Classical Chinese prose, Old Tamil and Classical Persian works pass their checks."""
    for work in ("akkadian-hammurabi", "daodejing", "sunzi-art-of-war", "tamil-tirukkural", "persian-rubaiyat"):
        r = check.run(REPO, work)
        assert r["ok"], (work, r["problems"])


def test_reference_translation_is_cited_not_inlined(tmp_path):
    """A kind: reference translation (still in copyright) appears as a citation, never as text."""
    import shutil
    from weft import build
    work = tmp_path / "texts" / "basho-furuike"
    shutil.copytree(REPO / "texts" / "basho-furuike", work, ignore=shutil.ignore_patterns("sources"))
    m = yaml.safe_load((work / "manifest.yaml").read_text())
    m["translations"].append({"id": "later2000", "kind": "reference", "translator": "A. Translator",
                              "year": 2000, "title": "Haiku", "publisher": "A Press"})
    (work / "manifest.yaml").write_text(yaml.dump(m, allow_unicode=True))
    data = build.assemble(work)
    assert "later2000" in [r["id"] for r in data["references"]]
    assert "later2000" not in [t["id"] for t in data["translations"]]
    assert all(s["tr"] != "later2000" for s in data["sense"])


def test_renaissance_works_check():
    """Italian, Renaissance Latin and Middle French works pass their checks."""
    for work in ("dante-inferno-1", "petrarch-canzoniere-1", "pico-oration", "luther-95-theses", "erasmus-praise-of-folly", "machiavelli-prince",
                 "more-utopia", "montaigne-essais"):
        r = check.run(REPO, work)
        assert r["ok"], (work, r["problems"])


def test_hexameter_scanner_matches_hand_scansion():
    """The generated meter row equals every hand scansion in curated/ (Odyssey 1.1-10, Iliad 1.1-52) and
    every choice between two fits (Iliad 6.96, 6.277, 6.493), but for the lines marked as ones it misses:
    the hand work is the scanner's regression test."""
    for work in ("homer-odyssey", "homer-iliad"):
        wd = REPO / "texts" / work
        made = {l["id"]: l.get("metre") for f in sorted((wd / "gen").glob("book[0-9][0-9].yaml"))
                for l in yaml.safe_load(f.read_text())["lines"]}
        hand = {}
        for f in sorted((wd / "curated").glob("*.yaml")):
            for cs in yaml.safe_load(f.read_text()) or []:
                for k, v in (cs.get("set") or {}).items():
                    # a line the scanner cannot fit (synecphonesis at Iliad 1.277) is scanned by hand and
                    # marked scanner: no-fit; a line it scans wrongly (Iliad 24.762) is marked scanner: wrong.
                    # They are its open cases, not regressions
                    if isinstance(v, dict) and "metre" in v and v.get("scanner") not in ("no-fit", "wrong"):
                        hand[k] = v["metre"]
        assert hand, work
        wrong = {k: (made.get(k), v) for k, v in hand.items() if made.get(k) != v}
        assert not wrong, (work, wrong)


def test_hexameter_final_eo_and_correption_of_iota_subscript():
    """A final -εω is one syllable as a matter of course only in the genitive; a verb's -έω and a dative's -έῳ are two,
    or one where the verse needs it. A final ῳ, ῃ or ᾳ is read short before a vowel, as other long finals are."""
    import unicodedata as ud
    nfc = lambda x: ud.normalize("NFC", x)
    lines = {l["id"]: l for w in ("homer-iliad", "homer-odyssey") for f in (REPO / "texts" / w / "gen").glob("book[0-9][0-9].yaml")
             for l in yaml.safe_load(f.read_text())["lines"]}
    forced = lambda w: bool(greek._synizesis_candidates([w], None, set())[0])
    assert all(map(forced, ("Πηληϊάδεω", "Λαέρτεω,", "ἀγκυλομήτεω·", "Ἴδεώ")))
    assert not any(map(forced, ("ἐρέω·", "ἔω,", "εἰδέω", "θεῷ", "χρυσέῳ", "ἄνεῳ", "χρεὼ")))
    for n, metre in {
            "il.1.1": "—◡◡|—◡◡|——|—◡◡|—◡◡|—×",         # Πηληϊάδεω: the genitive, one syllable
            "od.9.505": "——|——|—◡◡|—◡◡|—◡◡|—×",        # Λαέρτεω, the same
            "il.1.76": "—◡◡|—◡◡|—◡◡|—◡◡|—◡◡|—×",       # ἐρέω: a verb, three syllables
            "il.1.119": "——|—◡◡|—◡◡|—◡◡|—◡◡|—×",       # ἔω
            "od.1.343": "——|—◡◡|—◡◡|——|—◡◡|—×",        # ποθέω
            "il.1.515": "—◡◡|—◡◡|—◡◡|—◡◡|—◡◡|—×",      # εἰδέω at the verse end: a verb that does need one
            "il.1.127": "—◡◡|——|—◡◡|—◡◡|—◡◡|—×",       # θεῷ: two
            "od.1.21": "—◡◡|—◡◡|—◡◡|——|—◡◡|—×",        # ἀντιθέῳ: four
            "il.1.15": "—◡◡|——|——|—◡◡|—◡◡|—×",         # χρυσέῳ: a dative that does need one, and is then shortened
            "od.9.328": "—◡◡|—◡◡|—◡◡|—◡◡|—◡◡|—×"}.items():   # κηλέῳ at the verse end, the same
        assert lines[n]["metre"] == metre, n
    assert [nfc(greek._correpted(x)) for x in ("mýː.tʰɔːi", "tʰe.ɔ̂ːi", "pán.tɛːi", "pɔːí", "kʰɔ́ː.raːi", "e.mêu")] == \
        [nfc(x) for x in ("mýː.tʰɔj", "tʰe.ɔ̂j", "pán.tɛj", "pɔ́j", "kʰɔ́ː.raj", "e.mêw")]
    said = lambda n: nfc(lines[n]["phrase"]["restored"]["ipa"])
    assert said("il.1.221").startswith(nfc("mýː.tʰɔj a.tʰɛː"))             # μύθῳ Ἀθηναίης
    assert said("il.1.384").startswith(nfc("pán.tɛj"))                      # πάντῃ ἀνὰ
    assert nfc("ɛː.me.té.rɔːi e.nì") in said("il.1.30")                     # ἡμετέρῳ ἐνὶ: kept long at the head of a foot


def test_latin_hexameter_scanner_matches_hand_scansion():
    """The Latin scanner agrees with every hand scansion in Ovid's curated/ (Metamorphoses 1.1-9, with
    the elisions primaqu(e) ab, mar(e) et, congestaqu(e) eodem), reading lemma and morphology as draft does."""
    wd = REPO / "texts" / "ovid-metamorphoses"
    gen = yaml.safe_load((wd / "gen" / "book01.yaml").read_text())
    overlay, _ = draft._curated_token_fields(wd, ("lemma", "morph", "enclitic"))
    qspec = yaml.safe_load((wd / "manifest.yaml").read_text()).get("quantities") or []
    wq = {}                                  # the work's tables merged in order, as draft merges them
    for qp in [qspec] if isinstance(qspec, str) else qspec:
        wq.update(yaml.safe_load((REPO / qp).read_text()) or {})
    hand = {}
    for f in sorted((wd / "curated").glob("*.yaml")):
        for cs in yaml.safe_load(f.read_text()) or []:
            for k, v in (cs.get("set") or {}).items():
                # a hand scansion marked scanner: (wrong, ambiguous, no-fit) records a line the scanner misses
                if isinstance(v, dict) and "metre" in v and "scanner" not in v:
                    hand[k] = v["metre"]
    assert len(hand) >= 9
    made = {}
    for line in gen["lines"]:
        if line["id"] in hand:
            toks = [{**t, **overlay.get(t["id"], {})} for t in line["tokens"]]
            made[line["id"]], _ = latin.scan_hexameter(line["text"].split(), wq, [t.get("lemma") for t in toks],
                                                      [t.get("morph") for t in toks], [t.get("enclitic") for t in toks])
    wrong = {k: (made.get(k), v) for k, v in hand.items() if made.get(k) != v}
    assert not wrong, wrong


def test_latin_hexameter_elision_and_muta_cum_liquida():
    """Elision of a final vowel, of -que and of vowel + m, across h; prodelision with est; and a stop + liquid
    that makes position in one place and not in another, in the same line. Lengths from a small table."""
    Q = {"conticuere": "conticuēre", "omnes": "omnēs", "intentique": "intentī+que", "ora": "ōra",
         "tenebant": "tenēbant", "monstrum": "mōnstrum", "horrendum": "horrendum", "informe": "īnfōrme",
         "ingens": "ingēns", "cui": "cui", "lumen": "lūmen", "ademptum": "ademptum", "et": "et", "primo": "prīmō",
         "similis": "similis", "volucri": "volucrī", "mox": "mox", "vera": "vēra", "volucris": "volucris"}
    # Aeneid 2.1: conticu(ere) omnes, intentiqu(e) ora
    assert latin.scan_hexameter("conticuere omnes intentique ora tenebant".split(), Q, detail=True) == \
        ("—◡◡|——|——|——|—◡◡|—×", [], [0, 2])
    # Aeneid 3.658: monstr(um) horrend(um) inform(e) ingens; cui one syllable
    assert latin.scan_hexameter("monstrum horrendum informe ingens cui lumen ademptum".split(), Q, detail=True) == \
        ("——|——|——|——|—◡◡|—×", [], [0, 1, 2])
    # Metamorphoses 13.607: vŏlŭcrī, then vŏlūcris, the cr making position only where the verse needs it
    assert latin.scan_hexameter("et primo similis volucri, mox vera volucris".split(), Q) == ("——|—◡◡|—◡◡|——|—◡◡|—×", [])
    # Metamorphoses 1.60, prodelision: tanta est is tantast, its last syllable closed by st; nothing elided
    Q2 = {"quin": "quīn", "lanient": "lanient", "mundum": "mundum", "tanta": "tanta", "est": "est",
          "discordia": "discordia", "fratrum": "frātrum"}
    assert latin.scan_hexameter("quin lanient mundum: tanta est discordia fratrum.".split(), Q2, detail=True) == \
        ("—◡◡|——|——|——|—◡◡|—×", [], [])


def test_glaux_works_keep_treebank_lemmas():
    """A GLAUx work whose reconciliation breaks loses lemmas silently (Marcus once lost 91%):
    nearly every generated token must carry a treebank lemma."""
    for work in ("marcus-meditations", "epictetus-enchiridion", "aristotle-metaphysics"):
        g = yaml.safe_load((REPO / "texts" / work / "gen" / "sections.yaml").read_text())
        toks = [t for l in g["lines"] for t in l["tokens"]]
        with_lemma = sum(1 for t in toks if t.get("lemma"))
        assert with_lemma / len(toks) > 0.98, (work, with_lemma, len(toks))


def test_voyages_check():
    """The voyages strand: Spanish, Franco-Italian and early modern Dutch works pass their checks."""
    for work in ("polo-cipangu", "columbus-letter-1493", "linschoten-japan"):
        r = check.run(REPO, work)
        assert r["ok"], (work, r["problems"])


def test_german_works_check():
    """Kant and Nietzsche (German, first editions) pass their checks."""
    for work in ("kant-aufklaerung", "kant-practical-reason", "nietzsche-gay-science", "nietzsche-zarathustra", "luther-bible"):
        r = check.run(REPO, work)
        assert r["ok"], (work, r["problems"])


def test_oldest_texts_check():
    """The oldest works: Old Egyptian (Pyramid Texts) and Sumerian (Temple Hymns) pass their checks."""
    for work in ("pyramid-texts-unas", "enheduanna-temple-hymns"):
        r = check.run(REPO, work)
        assert r["ok"], (work, r["problems"])


def test_norse_norman_and_papal_works_check():
    """The 2026-10-01 batch: Þrymskviða, the Bayeux Tapestry captions, Inter caetera, Gylfaginning, the Res Gestae."""
    for work in ("edda-thrymskvida", "bayeux-tapestry", "inter-caetera-1493", "res-gestae-augusti", "snorri-gylfaginning", "edda-fafnismal", "yijing"):
        r = check.run(REPO, work)
        assert r["ok"], (work, r["problems"])


def test_docs_render_clean(tmp_path):
    """The reader pages (docs/about.md, docs/languages.md) render with no stray Markdown and only working internal links."""
    import re
    from weft import docs
    docs.build_docs(REPO, tmp_path, {})
    pages = {p.name: p.read_text() for p in tmp_path.glob("*.html")}
    assert "about.html" in pages
    for name, html in pages.items():
        body = html.split("<main>", 1)[1]
        text = re.sub(r"<pre>.*?</pre>|<code>.*?</code>", "", body, flags=re.S)
        assert "**" not in text and "](" not in text and "\n#" not in text, name
        for anchor in re.findall(r'href="#([^"]+)"', body):
            assert f'id="{anchor}"' in body, (name, anchor)
        for target in re.findall(r'href="([a-z-]+)\.html', body):
            assert target in ("index", "search") or f"{target}.html" in pages, (name, target)   # search.html is written by weft index



def _link_site(tmp_path):
    """site/ for a fixture repo: the template, script and stylesheet linked, but its own empty build/,
    so a fixture build never writes into the real site/build (it once overwrote the library index
    with a fixture's title)."""
    (tmp_path / "site").mkdir()
    for f in ("template.html", "weft.css", "weft.js"):
        (tmp_path / "site" / f).symlink_to(REPO / "site" / f)
    (tmp_path / "site" / "build").mkdir()

def _private_fixture(tmp_path):
    """A repo whose private/ holds one private work (a copy of the Bashō work under a new name)."""
    for d in ("texts", "art", "docs", "pipeline"):
        (tmp_path / d).symlink_to(REPO / d)
    _link_site(tmp_path)
    pw = tmp_path / "private" / "basho-private"
    shutil.copytree(REPO / "texts" / "basho-furuike", pw, ignore=shutil.ignore_patterns("sources"))
    m = yaml.safe_load((pw / "manifest.yaml").read_text())
    m.update(work="basho-private", title="A private test work")
    (pw / "manifest.yaml").write_text(yaml.dump(m, allow_unicode=True, sort_keys=False))
    return tmp_path


def test_private_work_builds_privately_only(tmp_path):
    """A private work builds into private/build/ with the public library around it; the public
    build refuses it, and the public library never lists it."""
    from weft import build, paths
    repo = _private_fixture(tmp_path)
    assert paths.private_works(repo) == ["basho-private"]
    assert "basho-private" not in [m["work"] for m in build.library_order(repo)]
    with pytest.raises(SystemExit):
        build.run(repo, "basho-private", private=False)
    out = build.run(repo, "basho-private", private=True)
    assert out == repo / "private" / "build" / "basho-private.html"
    page = out.read_text()
    assert '"private_work": true' in page and "issues/new" not in page.split("window.WEFT", 1)[1].split("</script>", 1)[0]
    idx = (repo / "private" / "build" / "index.html").read_text()
    assert "A private test work" in idx and "Private build" in idx


def test_private_never_tracked():
    """Leak sensor: nothing under private/ (except its README) and no fetched source is in git,
    and the public site output holds no page for a private work."""
    import subprocess
    from weft import paths
    r = subprocess.run(["git", "ls-files", "private", "texts"], cwd=REPO, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr          # no git, no sensor: fail loudly rather than pass on nothing
    tracked = r.stdout.split()
    assert "texts/homer-odyssey/manifest.yaml" in tracked, "git ls-files returned nothing: the sensor is blind"
    leaks = [f for f in tracked if (f.startswith("private/") and f != "private/README.md")
             or ("/sources/" in f and not f.endswith("/sources/README.md"))]
    assert leaks == [], leaks
    built = REPO / "site" / "build"
    for w in paths.private_works(REPO):
        assert not (built / f"{w}.html").exists(), w


def test_japanese_kanbun_and_heike_check():
    """The Japanese works: kanbun read in Japanese (1615, 1703) and the Heike opening pass their checks,
    and every kanbun line carries a whole-line reading."""
    for work in ("buke-shohatto-1615", "ronin-statement-1703", "heike-gion-shoja"):
        r = check.run(REPO, work)
        assert r["ok"], (work, r["problems"])
    g = yaml.safe_load((REPO / "texts" / "buke-shohatto-1615" / "gen" / "sections.yaml").read_text())
    assert all(l.get("reading") for l in g["lines"])


def test_murasaki_diary_checks_and_sounds_like_1008():
    """Murasaki Shikibu's diary passes its checks; the scheme of about 1008 keeps f inside a word and wi, we,
    wo apart from i, ye, o, has no long vowels, and leaves the later schemes as they were."""
    from weft import japanese
    r = check.run(REPO, "murasaki-diary")
    assert r["ok"], r["problems"]
    say = lambda kana, scheme: japanese.phonemize(kana, scheme)["respell"]
    for kana, s1008, s1235 in (("おもふ", "o-mo-fu", None), ("は", "fa", "wa"), ("こゑ", "ko-we", "ko-ye"), ("ゐる", "wi-ru", "i-ru"),
                               ("をかし", "wo-ka-shi", "wo-ka-shi"), ("おと", "o-to", "wo-to"), ("みえ", "mi-ye", "mi-ye"),
                               ("にょうばう", "nyo-u-ba-u", "nyo-u-ba-u"), ("づし", "du-shi", "du-shi")):
        assert say(kana, "heian-1008") == s1008, kana
        assert s1235 is None or say(kana, "teika-1235") == s1235, kana
    ed = yaml.safe_load((REPO / "texts" / "murasaki-diary" / "edition.yaml").read_text())
    assert [len(s["lines"]) for s in ed["sections"]] == [10, 6, 6, 7, 5, 11, 8, 3, 3, 8, 5]
    g = yaml.safe_load((REPO / "texts" / "murasaki-diary" / "gen" / "sections.yaml").read_text())
    assert sum(1 for l in g["lines"] for t in l["tokens"] if t.get("lead")) == sum(1 for s in ed["sections"] for l in s["lines"] for t in l["tokens"] if t.get("lead")) > 0


def test_pillow_book_text_seasons_and_honors():
    """Sei Shōnagon's Pillow Book passes its checks, keeps the printed book's crows, and names whom a word honors."""
    from weft.treebank import decode_morph
    r = check.run(REPO, "sei-shonagon-pillow-book")
    assert r["ok"], r["problems"]
    d = REPO / "texts" / "sei-shonagon-pillow-book"
    g = yaml.safe_load((d / "gen" / "sections.yaml").read_text())
    assert len(g["lines"]) == 82
    text = {l["id"]: "".join(l["text"].split()) for l in g["lines"]}
    assert text["ps.1.1"] == "春は曙、"
    assert text["ps.1.9"].startswith("烏の")      # the transcription's 鳥 is a slip for 烏
    assert text["ps.5.3"] == "「少納言よ香爐峰の雪はいかならむ」と仰せられければ、"
    # Waley, free in the United States only, stands under the one passage no older free translation covers
    waley = yaml.safe_load((d / "sense" / "waley1928.yaml").read_text())
    assert {s["lines"][0].split(".")[1] for s in waley["spans"]} == {"4"}
    assert decode_morph("VERB|Polite=Humb|Honors=the_Empress") == "verb, humble, honors the Empress"
    assert decode_morph("AUX|Polite=Elev|Honors=the_ladies") == "auxiliary verb, honors the ladies"
    assert decode_morph("VERB|Polite=Elev") == "verb"


def test_christine_de_pizan_verse_counts_and_rhymes():
    """Christine de Pizan passes its checks; every line has its measure except the ones the edition names, and the
    scheme of about 1400 leaves Marco Polo's page without a meter."""
    r = check.run(REPO, "christine-de-pizan")
    assert r["ok"], r["problems"]
    d = REPO / "texts" / "christine-de-pizan"
    g = yaml.safe_load((d / "gen" / "sections.yaml").read_text())
    by = {l["id"]: l for l in g["lines"]}
    assert len(by) == 157
    assert by["cdp.1.7"]["metre"] == "10 syllables, 4 + 6 · refrain · rhyme c (-ée)"
    assert by["cdp.3.9"]["metre"].startswith("9 syllables (the others have 8)")
    want = {"1": 10, "2": 7, "3": 8, "4": 10, "5": 8, "6": 8}
    odd = {k for k, l in by.items() if not l["metre"].startswith(f"{want[k.split('.')[1]]} syllables")}
    assert odd == {"cdp.3.9", "cdp.5.15"}
    assert sum(l["tokens"][0]["surface"].startswith("Seulete") for k, l in by.items() if k.startswith("cdp.1.")) == 24
    polo = yaml.safe_load((REPO / "texts" / "polo-cipangu" / "gen" / "sections.yaml").read_text())
    assert "metre" not in polo["layers"] and not any("metre" in l for l in polo["lines"])


def test_mongol_rus_coptic_swahili_and_charters_check():
    """Middle Mongolian, Old East Slavic, Sahidic Coptic, Swahili, and the Berlin Act's 1885 French pass their checks."""
    for work in ("secret-history-mongols", "primary-chronicle-varangians", "coptic-mark", "swahili-tales-steere", "berlin-act-1885", "saer-de-quincy-charters"):
        r = check.run(REPO, work)
        assert r["ok"], (work, r["problems"])


def test_no_shadowed_tests():
    """Sensor: two test functions with the same name silently replace each other, so one never runs."""
    import collections, re
    names = re.findall(r"^def (test_\w+)", Path(__file__).read_text(), re.M)
    assert [n for n, k in collections.Counter(names).items() if k > 1] == []


BUILT_WORKS = sorted({p.parent.parent.name for p in (REPO / "texts").glob("*/gen/*.yaml") if not p.name.endswith(".run.yaml")})


def test_the_built_works_are_found():
    assert len(BUILT_WORKS) >= 57


@pytest.mark.parametrize("work", BUILT_WORKS)
def test_every_built_work_passes_check(work):
    """Every work with generated layers passes `weft check`, whether or not a test above names it.
    `weft build` does not run check, so this is the gate between a broken layer and a deployed page.
    One test a work: each is checked once however many books it has, and the suite can be split."""
    assert check.run(REPO, work)["problems"] == {}


def test_render_confines_data_to_data(tmp_path):
    """Committed YAML cannot write markup into the page or read files from outside the repository:
    the title is escaped, every < in the payload is \\u003c, and a figure path that climbs out is refused."""
    from weft import build
    repo = tmp_path
    for d in ("art", "docs", "pipeline"):
        (repo / d).symlink_to(REPO / d)
    _link_site(repo)
    work = repo / "texts" / "basho-furuike"
    shutil.copytree(REPO / "texts" / "basho-furuike", work, ignore=shutil.ignore_patterns("sources"))
    m = yaml.safe_load((work / "manifest.yaml").read_text())
    m["title"] = 'X</title><script>window.pwned=1</script> & co'
    (work / "manifest.yaml").write_text(yaml.dump(m, allow_unicode=True, sort_keys=False))
    gen = [p for p in sorted((work / "gen").glob("*.yaml")) if not p.name.endswith(".run.yaml")][0]
    g = yaml.safe_load(gen.read_text())
    g["lines"][0]["tokens"][0]["surface"] = "枯枝<!--<script>"
    gen.write_text(yaml.dump(g, allow_unicode=True, sort_keys=False))
    page = build.run(repo, "basho-furuike").read_text()
    head = page.split("<body>", 1)[0]
    assert "<script>window.pwned" not in head and "&lt;script&gt;window.pwned" in head and "&amp; co" in head
    payload = page.split("window.WEFT = ", 1)[1].split("</script>", 1)[0]
    assert "<" not in payload and "\\u003c!--\\u003cscript>" in payload
    g["lines"][0]["figure"] = {"file": "../../etc/hostname", "caption": "x"}
    gen.write_text(yaml.dump(g, allow_unicode=True, sort_keys=False))
    with pytest.raises(SystemExit, match="escapes the repository"):
        build.assemble(work)


def test_elvish_stress_matches_tolkien():
    """Quenya and Sindarin: the stress rule of Appendix E reproduces Tolkien's twelve worked examples
    (stressed vowel in capitals, his notation) and the stress he marked on words of Namárië in
    The Road Goes Ever On (1967), as cited by Eldamo."""
    from weft import elvish as E
    appendix_e = {"Isildur": "i-SIL-dur", "Oromë": "O-ro-me", "Eressëa": "e-RES-se-a", "Fëanor": "FE-a-nor", "ancalima": "an-KA-li-ma",
                  "Elentári": "e-len-TAA-ri", "Andúnë": "an-DOO-ne"}
    for w, want in appendix_e.items():
        assert E.word_sound(w, "qya")[1] == want, w
    for w, want in {"Denethor": "DE-ne-thor", "Periannath": "pe-ri-AN-nath", "Ecthelion": "ek-THE-li-on", "Pelargir": "pe-LAR-gir", "silivren": "si-LIV-ren"}.items():
        assert E.word_sound(w, "sjn")[1] == want, w
    rgeo = {"súrinen": "SOO-ri-nen", "únótimë": "oo-NOH-ti-me", "oromardi": "o-ro-MAR-di", "tellumar": "TEL-lu-mar", "ómaryo": "oh-MAR-yo",
            "Oiolossëo": "oy-o-LOS-se-o", "máryat": "MAAR-yat", "Calaciryo": "ka-la-KIR-yo", "Rómello": "roh-MEL-lo", "hiruvalyë": "hi-ru-VAL-ye",
            "enquantuva": "en-KWAN-tu-va", "falmalinnar": "fal-ma-LIN-nar", "Valimar": "VA-li-mar"}
    for w, want in rgeo.items():
        assert E.word_sound(w, "qya")[1] == want, w
    # letter values: c = k, qu = kw, final f = v, Sindarin y = ü, ae read as ai, ng final as in sing
    assert E.word_sound("Calacirya", "qya")[0].startswith("ˌka.la.")       # secondary stress, RGEO Càlacíryo
    assert E.word_sound("nef", "sjn")[0] == "nɛv"
    assert E.word_sound("emyn", "sjn")[1] == "E-mün"
    assert E.word_sound("aear", "sjn")[1] == "AI-ar"
    assert E.word_sound("thalion", "sjn")[0].endswith("ɔn")
    # RGEO p. 71: Sindarin ng at the start of a word is the ng of sing; the long diphthongs prolong
    # their first vowel. Inside a word ng is the ng of finger (and the IPA table must hold it)
    assert E.word_sound("nguruthos", "sjn")[0].startswith("ˈŋu")
    assert "uˑi̯" in E.word_sound("Fanuilos", "sjn")[0]
    assert E.word_sound("Ingwë", "qya") == ("ˈiŋ.gʷɛ", "ING-gwe", 2)
    assert E.word_sound("Angband", "sjn")[1] == "ANG-band"


def test_elvish_secondary_stress_matches_rgeo():
    """Quenya secondary stress (RGEO pp. 68-69) against the marks Tolkien printed on Namárië (RGEO
    p. 66): every syllable he marks major (acute) or minor (grave) carries ˈ or ˌ in the IPA, and no
    other. Words in the Lord of the Rings spelling; RGEO's hyphenated compounds as their parts;
    monosyllables, which take sentence stress, are left out."""
    from weft import elvish as E
    marks = {"súrinen": {0, 2}, "únótimë": {0, 1, 3}, "aldaron": {0, 2}, "avánier": {1, 3}, "oromardi": {0, 2},
             "lisse": {0}, "miruvóreva": {0, 2, 4}, "Andúnë": {0, 1}, "tellumar": {0, 2}, "tintilar": {0, 2},
             "eleni": {0, 2}, "ómaryo": {0, 1}, "lirinen": {0, 2}, "enquantuva": {0, 1, 3}, "Tintallë": {0, 1},
             "Oiolossëo": {0, 2, 4}, "Elentári": {0, 2}, "ortanë": {0, 2}, "undu": {0}, "lávë": {0}, "lumbulë": {0, 2},
             "sinda": {0}, "noriello": {0, 2}, "mornië": {0, 2}, "falmalinnar": {0, 2}, "hísië": {0, 2},
             "Calaciryo": {0, 2}, "oialë": {0, 2}, "Rómello": {0, 1}, "Valimar": {0, 2}, "Namárië": {1, 3},
             "hiruvalyë": {0, 2}, "hiruva": {0, 2}, "luini": {0}, "caita": {0}, "aire": {0}}
    stressed = lambda w: {k for k, s in enumerate(E.word_sound(w, "qya")[0].split(".")) if s[:1] in "ˈˌ"}
    for w, want in marks.items():
        assert stressed(w) == want, w
    # the one divergence: laurië (line 1) ends in two short syllables after the stress, so the rule
    # gives its last a light stress, but the light stress is one that "could be used metrically" and
    # the line does not use it; Tolkien leaves it unmarked
    assert stressed("laurië") == {0, 2}
    assert "ˌ" not in E.word_sound("Elbereth", "sjn")[0]           # no secondary stress in Sindarin


def test_aramaic_daniel():
    """Daniel 5 (Biblical Aramaic) reads through the Hebrew module: the OSHB's Aramaic verb stems decode
    from their own table, and a Ketiv (unpointed, as written) takes its sound from the Qere reading."""
    from weft import treebank as T
    assert "Stem=Peal" in T.oshb_to_ud("Vqp3ms", "A")
    assert "Stem=Qal" in T.oshb_to_ud("Vqp3ms", "H") and "Stem=Haphel" in T.oshb_to_ud("Vhp3ms", "A")
    g = yaml.safe_load((REPO / "texts/tanakh-daniel/gen/chapter05.yaml").read_text())
    toks = {t["id"]: t for l in g["lines"] for t in l["tokens"]}
    kasdaye = toks["dan.5.7.6"]
    import unicodedata
    letters = lambda x: "".join(c for c in x if not unicodedata.combining(c))
    assert kasdaye["surface"] == "כשדיא" and letters(kasdaye["norm"]) == "כשדאי"
    assert kasdaye["sound"]["tiberian"]["respell"] == "kas-daw-ʾAY"
    assert sum(1 for t in toks.values() if t.get("norm")) == 24
    r = check.run(REPO, "tanakh-daniel")
    assert r["ok"], r["problems"]


def test_shema_large_letters_and_the_divine_name(tmp_path):
    """The OSHB wraps the Shema's enlarged ayin and dalet in a <seg> inside the word, and the reader keeps
    their text; the divine name is sounded as the word read in its place (qere perpetuum), accent carried
    over, and after a prefix the reading follows the prefix as written (pin 167)."""
    from weft import treebank as T
    osis = tmp_path / "x.xml"
    osis.write_text('<osis xmlns="http://www.bibletechnologies.net/2003/OSIS/namespace"><verse osisID="Deut.6.4">'
                    '<w lemma="8085" morph="HVqv2ms">שְׁמַ֖<seg type="x-large">ע</seg></w>'
                    '<w lemma="3068" morph="HNp">יְהוָ֥ה</w>'
                    '<w lemma="l/3068" morph="HR/Np">לַ/יהוָ֥ה</w></verse></osis>', encoding="utf-8")
    rows = T.load_oshb(osis, "Deut", 6, 4, 4, {})[4]
    assert rows[0]["word"] == "שְׁמַ֖ע"
    assert rows[1]["qere"] == "אֲדֹנָ֥י" and rows[1]["perpetuum"]
    assert rows[2]["qere"] == "לַאדֹנָ֥י" and rows[2]["perpetuum"]
    from weft import hebrew as he   # a verse-final name: the silluq (written as meteg) carries over to the reading
    osis.write_text('<osis xmlns="http://www.bibletechnologies.net/2003/OSIS/namespace"><verse osisID="Deut.6.4">'
                    '<w lemma="3068" morph="HNp">יְהוָֽה</w></verse></osis>', encoding="utf-8")
    q = T.load_oshb(osis, "Deut", 6, 4, 4, {})[4][0]["qere"]
    assert he.phonemize(q, "tiberian", silluq=True)["respell"] == "ʾa-dhoh-NAWY"
    g = yaml.safe_load((REPO / "texts/tanakh-shema/gen/chapter06.yaml").read_text())
    toks = {t["id"]: t for l in g["lines"] for t in l["tokens"]}
    assert toks["deut.6.4.1"]["sound"]["tiberian"]["respell"] == "sha-MAʿ"
    assert toks["deut.6.4.6"]["sound"]["tiberian"]["respell"] == "ʾe-ḤAWDH"
    assert toks["deut.6.4.3"]["sound"]["tiberian"]["respell"] == "ʾa-dhoh-NAWY"
    r = check.run(REPO, "tanakh-shema")
    assert r["ok"], r["problems"]


def test_kaddish_prayer_book_pointing():
    """The Kaddish is pointed without cantillation: the stress is declared (final by default, the penult where the
    edition says so); כָּל standing alone is qamets qatan; the yod of the suffix ָיו is not sounded."""
    from weft import hebrew as he
    assert he.phonemize("יִתְגַּדַּל", "tiberian", stress=1)["respell"] == "yith-gad-DAL"
    assert he.phonemize("עָלֵינוּ", "modern-israeli", stress=2)["respell"] == "a-LE-noo"
    assert he.phonemize("דְּכָל", "modern-israeli", stress=1)["respell"] == "de-KHOL"
    assert he.phonemize("בִּמְרוֹמָיו", "tiberian", stress=1)["respell"] == "bim-roh-MAWV"
    for w in ("וַתּוּכָֽל", "מַאֲכָל֙", "הֵיכָל"):   # only כל and its prefixes, not any word ending in -כָל
        assert "KHOL" not in he.phonemize(w, "modern-israeli", stress=1)["respell"].upper(), w
    assert he.phonemize("בְּרֵאשִׁ֖ית", "tiberian", stress=1)["respell"] == "ba-ray-SHEETH"   # an accent wins
    r = check.run(REPO, "kaddish")
    assert r["ok"], r["problems"]


def test_elephantine_petition_supplied_vowels():
    """The petition of 407 BC and its answer: one line per papyrus line, the scribe's additions and Cowley's one
    restored letter marked, and a sound read from vowels that Weft supplies, each with its ground."""
    from weft import hebrew as he
    say = lambda w, **k: he.phonemize(w, "imperial-aramaic", **{"stress": 1, **k})["ipa"]
    assert say("דִּי") == "diː" and say("אֲגוּרָא") == "ʔa.ɡuː.ˈraː"
    assert say("אָמְרִֽן") == say("אָמְרִין") == "ʔaː.mə.ˈriːn"      # a meteg: a long vowel the scribe left unwritten
    assert say("עֲבַדוּ", stress=2) == "ʕa.ˈba.duː"                   # no softening of b and d after a vowel
    # the sensors: a form without a ground, a form with other consonants; written ז may stand for d
    grp = {"vocalization": {"דִּי": "a ground"}}
    assert he.token_fields("זי", {"n": "דִּי"}, grp)[1] == []
    assert [f[0] for f in he.token_fields("זך", {"n": "דֵּךְ"}, grp)[1]] == ["vocalization-without-basis"]
    assert [f[0] for f in he.token_fields("זך", {"n": "דִּי"}, grp)[1]] == ["vocalization-consonants-differ"]
    assert he.token_fields("רַבָּא", {}, {}) == ({}, [])                # a pointed text is left alone
    lines = yaml.safe_load((REPO / "texts/elephantine-petition/gen/sections.yaml").read_text())["lines"]
    by = {l["id"]: l for l in lines}
    toks = [t for l in lines for t in l["tokens"]]
    assert len(lines) == 41 and len(toks) == 510
    assert by["elep.mourning.16"]["text"].startswith("זי החוין בוידרנג זך כלביא הנפקו כבלא מן רגלוהי")
    assert "ולבו[נ]ה" in by["elep.unanswered.21"]["text"] and "((אלהא))" in by["elep.plot.5"]["text"]
    assert all(t["conf"]["sound"] == 0.3 and t["prov"]["sound"].startswith("reconstructed") for t in toks)
    # the petition asks for three offerings, the answer grants two
    said = lambda i: [t["norm"] for t in by[i]["tokens"]]
    assert "וַעֲלָוְתָא" in said("elep.request.25") and "וַעֲלָוְתָא" not in said("elep.answer.9")
    r = check.run(REPO, "elephantine-petition")
    assert r["ok"], r["problems"]


def test_cyrus_cylinder_breaks_and_late_sound():
    """The cylinder keeps the brackets of Oracc in both rows, reads its lemma through the Oracc word, and has a sound
    of its own: final short vowels gone, m between vowels said w. The Old Babylonian scheme is unchanged."""
    from weft import akkadian as ak
    say = lambda w, **k: ak.phonemize(w, "bab-540", etok=k)["respell"]
    assert [say(w) for w in ("šarru", "libbi", "qabli", "šalimtim")] == ["shar", "lib", "K'A-bal", "sha-LIMT"]
    assert say("šamê") == "sha-WAY" and say("īgugma") == "ee-GUG-ma" and say("ummānīya") == "um-maa-NEE-ya"
    assert say("uznam", end="mimation") == "U-zun" and say("uznam") == "UZ-nam"
    assert say("Šuanna") != say("Šuanna", end="kept") and say("…") == "…"
    assert ak.phonemize("šarrum", "ob-1750")["ipa"] == "ˈsar.rum"
    # brackets, the wedge before a man's name, a number, a gap, and a reading the sign list does not know
    assert ak.oracc_cuneiform("⸢KUR⸣-[šu-me-ri]")[0].startswith("⸢𒆳⸣[") and ak.oracc_cuneiform("[...") == ("[…", [])
    assert ak.oracc_cuneiform("{m}ku")[0] == "𒁹𒆪" and ak.oracc_cuneiform("10")[0] == "𒌋"
    assert ak.token_fields("qqq", {}, {}, {})[1][0][0] == "sign-unmapped"
    lines = yaml.safe_load((REPO / "texts/cyrus-cylinder/gen/sections.yaml").read_text())["lines"]
    by = {l["id"]: l for l in lines}
    toks = [t for l in lines for t in l["tokens"]]
    assert len(lines) == 46 and len(toks) == 681
    assert [t["norm"] for t in by["cyr.cyrus.20"]["tokens"]][:4] == ["anāku", "Kuraš", "šar", "kiššat"]
    # brackets balance over the whole text, in the transliteration and in the cuneiform
    for row in ("surface", "script"):
        s = "".join(t[row] for t in toks)
        assert s.count("[") == s.count("]") and s.count("⸢") == s.count("⸣"), row
    r = check.run(REPO, "cyrus-cylinder")
    assert r["ok"], r["problems"]


def test_index_newest_strip():
    """The library's 'newest texts' strip: every committed work has an arrival date from git, the strip
    lists the newest first, and a work git does not know still gets a date (from its manifest's mtime)."""
    import re
    from weft import build
    repo = Path(__file__).resolve().parents[1]
    ms = build.library_order(repo)
    dates = build.added_dates(repo, ms)
    assert set(dates) >= {m["work"] for m in ms}
    assert all(re.match(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}", d) for d in dates.values())
    out = repo / "site" / "build"
    html = build.newest_index(ms, out, dates, n=4)
    if any((out / f"{m['work']}.html").exists() for m in ms):
        shown = re.findall(r'datetime="([^"]+)"', html)
        assert 1 <= len(shown) <= 4 and shown == sorted(shown, reverse=True)
    ghost = dict(ms[0], work="not-in-git-" + ms[0]["work"])
    assert re.match(r"\d{4}-\d{2}-\d{2}T", build.added_dates(repo, [ghost])[ghost["work"]])


def test_every_work_has_a_kind_and_the_index_groups_them():
    """Every manifest names one of the seven kinds, and the library page's 'By kind' disclosure lists the
    kinds in their fixed order with every built work under exactly one of them."""
    import re
    from weft import build
    repo = Path(__file__).resolve().parents[1]
    ms = build.library_order(repo)
    assert all(m.get("kind") in build.KINDS for m in ms), [m["work"] for m in ms if m.get("kind") not in build.KINDS]
    out = repo / "site" / "build"
    html = build.kind_index(ms, out)
    built = [m for m in ms if (out / f"{m['work']}.html").exists()]
    if built:
        heads = re.findall(r"<li><b>([^<]+)</b>", html)
        assert heads == [build.KINDS[k] for k in build.KINDS if any(m["kind"] == k for m in built)]
        assert html.count("<a href=") == len(built)


def test_esperanto_rules():
    """Esperanto: one letter one sound, penultimate stress, glides in one syllable, the elided o leaving the
    stress in place, and the rule-based reading of the 1887 divided words (Fundamento rules 9, 10, 16)."""
    from weft import esperanto as E
    assert E.word_sound("ĉielo") == ("tʃi.ˈe.lo", "chee-E-lo", 3)
    assert E.word_sound("kaj")[2] == 1 and E.word_sound("ankaŭ")[1] == "AN-kow" and E.word_sound("hodiaŭ")[1] == "ho-DEE-ow"
    assert E.word_sound("estas")[0] == "ˈes.tas" and E.word_sound("patro")[0] == "ˈpa.tro"
    assert E.word_sound("kor’")[1] == "kor" and E.word_sound("l’mondo")[1] == "LMON-do"
    assert E.word_sound("senmoveco")[0] == "sen.mo.ˈve.tso" and E.word_sound("ĝi")[0] == "dʒi" and E.word_sound("ŝuldantoj")[0] == "ʃul.ˈdan.toj"
    assert E.analyze("Pan'o'n") == ("pano", "NOUN|Case=Acc|Number=Sing")
    assert E.analyze("ŝuld'ant'o'j") == ("ŝuldanto", "NOUN|VerbForm=Part|Tense=Pres|Voice=Act|Case=Nom|Number=Plur")
    assert E.analyze("liber'ig'u") == ("liberigi", "VERB|Mood=Imp|VerbForm=Fin")
    assert E.analyze("detru'it'a")[0] == "detrui" and "Voice=Pass" in E.analyze("detru'it'a")[1]
    assert E.analyze("ni'a'j'n") == ("nia", "DET|Poss=Yes|PronType=Prs|Person=1|Case=Acc|Number=Plur")
    assert E.analyze("kor’") == ("koro", "NOUN|Case=Nom|Number=Sing") and E.analyze("kiu") == ("kiu", "PRON|PronType=Rel")
    assert E.analyze("konduku") == ("konduki", "VERB|Mood=Imp|VerbForm=Fin")   # an undivided word, read from its ending


def test_old_irish_rules():
    """Old Irish from the normalized spelling: c t p voiced and b d g m lenited after a vowel, quality
    from the vowel letters, stress after a pretonic preverb, enclitics and hiatus, nasalization."""
    from weft import oldirish as O
    say = lambda w: O.phonemize(w)["ipa"]
    assert say("ocus") == "ˈo.ɡəs" and say("bán") == "baːn" and say("céin") == "kʲeːnʲ"
    assert say("do·tuit") == "də.ˈtudʲ" and say("caraim-se") == "ˈka.rəβ̃ʲ.sʲə"
    assert say("ṁenma-sam") == "ˈβ̃ʲen.mə.səβ̃" and say("dliged") == "ˈdʲlʲi.ɣʲəð"
    assert say("n-dil") == "nʲilʲ" and say("n-óendís").startswith("ˈnai̯")
    assert O.phonemize("ó ru·biäm")["syllables"] == 4 and O.phonemize("fria")["syllables"] == 1


def test_middle_welsh_rules():
    """Middle Welsh from the normalized spelling: penultimate stress, clear and obscure y, ll and dd, w and i as
    consonants before a vowel, the diphthongs, and a compound's parts."""
    from weft import welsh as W
    say = lambda w: W.phonemize(w)["ipa"]
    assert say("gatraeth") == "ˈɡat.rai̯θ" and say("llydan") == "ˈɬə.dan" and say("gŵr") == "ɡuːr"
    assert say("cleddyfawr") == "kle.ˈðə.vau̯r" and say("gwas") == "ɡwas" and say("iaith") == "jai̯θ"
    assert say("y") == "ə" and say("dyn") == "dɨn" and say("Mynyddawg") == "mə.ˈnə.ðau̯ɡ"
    assert say("yng-nghad") == "əŋ.ˈŋ̊ad" and say("a-thi") == "a.ˈθi" and say("arthur") == "ˈar.θʉr"   # a proclitic joined by a hyphen


def test_verify_fold_and_wildcard(tmp_path):
    """A printed letter the OCR cannot carry is declared once: verify_fold maps it (ẏ read as y), and
    verify_wildcard lets it match a declared class of renderings (ỽ read as O or C) while every other
    letter must match exactly."""
    import shutil
    w = tmp_path / "texts" / "t"
    (w / "sources").mkdir(parents=True)
    (w / "sources" / "s.txt").write_text("Gwyr a aeth  gatraeth\nNeut Oyf glot geinmyn\nNeut Cyf glot\n", encoding="utf-8")
    (w / "manifest.yaml").write_text("""work: t
title: T
author: A
language: wlm
prefix: t
urn: urn:weft:wlm:t
unit: section
pilot: {sections: ['1']}
edition: {id: e, format: weft-edition, file: edition.yaml}
treebank: null
schemes: [middle-welsh]
""", encoding="utf-8")
    def run(lines):
        toks = "\n".join("  - tokens:\n" + "\n".join(f"    - {{t: '{x}', n: '{x.lower()}'}}" for x in l.split()) for l in lines)
        (w / "edition.yaml").write_text("joiner: ' '\nverify_in: sources/s.txt\nverify_fold: {ẏ: y}\n"
                                        "verify_wildcard: {ỽ: '(?:[OoCc06dỽ]|Ci|Cr)'}\nsections:\n- id: '1'\n  title: S\n  lines:\n" + toks + "\n", encoding="utf-8")
        return draft.run(w)["failures"].get("edition-not-in-source", 0)
    assert run(["Gwẏr a aeth gatraeth", "Neut ỽyf glot geinmyn"]) == 0
    assert run(["Neut ỽyf glot geinmin"]) == 1          # the wildcard covers only ỽ: a wrong letter still fails
    assert run(["Neut ỽyf glat"]) == 1


def test_pangur_ban_seven_syllables():
    """Pangur Bán is in deibide, seven syllables to the line (Murphy 1956): every line of the draft counts
    seven from the normalized spelling, which tests the normalization and the module together."""
    work = REPO / "texts" / "pangur-ban"
    gen = yaml.safe_load((work / "gen/sections.yaml").read_text())
    counts = {l["id"]: sum(len(t["sound"]["old-irish"]["ipa"].replace(" ", ".").split(".")) for t in l["tokens"]) for l in gen["lines"]}
    assert len(counts) == 32 and set(counts.values()) == {7}, {k: v for k, v in counts.items() if v != 7}
    r = check.run(REPO, "pangur-ban")
    assert r["ok"], r["problems"]


def test_german_fraktur_ocr_normalizer(tmp_path):
    """The fraktur-ocr source format: long s to s, superscript-e umlauts to umlauts, the Fraktur hyphen
    rejoined, page numbers stripped; the comparison is without spaces, and a misreading left in the OCR
    (fie for sie) is not matched unless the token declares it in src."""
    from weft import german
    p = tmp_path / "ocr.txt"
    p.write_text("Der Vogelfaͤnger bin ich ja,\nStets luſtig, heißa! hopſaſa!\n89\nwenn ich dich ver⸗\nſtehen ſoll! Ich fing’ fie.\n", encoding="utf-8")
    src = german.source_text(p, "fraktur-ocr", r"(?m)^\s*\d+\s*$")
    assert "DerVogelfängerbinichja,Stetslustig,heißa!hopsasa!" in src
    assert "wennichdichverstehensoll!" in src and "89" not in src
    assert "Ichfing’fie." in src and "Ichfing’sie." not in src


def test_equation_lines_in_einstein():
    """A displayed equation is a line of its own: its TeX is checked against the source like any line, the page
    gets a MathML tree (never markup), and the words a reader says for it carry a sound row. The tree holds only
    MathML element names, so the page's builder can whitelist them."""
    import json
    from weft import draft
    gen = yaml.safe_load((Path(__file__).resolve().parents[1] / "texts" / "einstein-1905-energieinhalt" / "gen" / "sections.yaml").read_text())
    eqs = [l for l in gen["lines"] if l.get("equation")]
    assert len(eqs) == 8 and not any(l["tokens"] for l in eqs)
    e = eqs[-1]["equation"]
    assert e["tex"].startswith("K_{0}-K_{1}=") and e["mathml"]["t"] == "math" and e["mathml"]["a"]["display"] == "block"
    def tags(n): return {n["t"]} | set().union(*(tags(c) for c in n.get("c", []) if isinstance(c, dict)))
    assert tags(e["mathml"]) <= {"math", "mrow", "mi", "mn", "mo", "mfrac", "msup", "msub", "msqrt", "mtext", "mspace", "mstyle", "mpadded"}
    assert "<" not in json.dumps(e["mathml"]) and e["sound"]["modern"]["respell"]
    assert draft.mathml_tree(r"\frac{a}{b}")["c"][0]["c"][0]["t"] == "mfrac"


def test_german_monosyllables_stress_by_one_rule():
    """Every monosyllable in the German lexicon is stressed unless it is a function word (UNSTRESSED) or its
    entry says otherwise with ˈ: an entry made for a long vowel (zehn: ze:hn) once silently unstressed the word."""
    from weft import german
    for k, v in german.lexicon().items():
        syl = v.get("syl") if isinstance(v, dict) else v
        if not isinstance(syl, str) or "." in syl:
            continue
        ipa = german.word_ipa(k, "modern")[0]
        # an explicit ˈ is a judgment and wins (war, marked stressed); otherwise the rule decides
        assert ipa.startswith("ˈ") == ("ˈ" in syl or k not in german.UNSTRESSED), (k, syl, ipa)
    assert german.phonemize("zehn", "northern")["respell"] == "TSAYN"
    assert german.phonemize("gleich", "northern")["respell"] == "GLAIHY"
    assert german.phonemize("wär", "northern")["respell"] == "vehr"        # an auxiliary, as war
    assert german.phonemize("el", "modern")["respell"] == "EL"             # a letter name given as IPA


def test_latin_initial_i():
    """Word-initial i before a vowel is the consonant of iam, except before another i (iīs, iīdem: no
    Latin word begins ji-) and in declared Greek words (iambus, Iōnia). Pin 75."""
    from weft import latin as L
    syl = lambda w: L.phonemize(w, "classical")["syllables"]
    assert L.phonemize("iam", "classical")["ipa"] == "jam" and syl("iūnctus") == 2
    assert syl("iīs") == 2 and syl("iīsdem") == 3 and syl("iambus") == 3 and syl("Iōnia") == 4


def test_elvish_tengwar():
    """The Tengwar row (weft#196). Quenya: the words below were read letter by letter off Tolkien's
    Tengwar of Namárië (The Road Goes Ever On, 3rd ed. p. 65) and the classical mode reproduces each;
    the rest of the poem awaits the same reading (private/tolkien-namarie/review/). Sindarin: App. E's
    general use, Weft's transcription."""
    from weft import elvish as E
    cps = lambda w, l: " ".join("%04X" % ord(c) for c in E.tengwar(w, l))
    read_from_p65 = {
        "laurië": "E022 E02B E040 E020 E044 E02E E046",      # au: úre carries the a
        "lantar": "E022 E040 E00C E040 E014",                # nt anto; final r óre
        "súrinen": "E024 E02C E04C E020 E044 E010 E046 E010",  # ú on the long carrier; r rómen before a vowel
        "yéni": "E016 E043 E048 E010 E044",                  # anna with the y-dots; é a doubled accent
        "únótimë": "E02C E04C E010 E02C E04A E000 E044 E011 E046",
        "ve": "E015 E046",
        "rámar": "E020 E02C E040 E011 E040 E014",
        "aldaron": "E02E E040 E023 E040 E020 E04A E010",     # ld alda
        "yuldar": "E016 E043 E04C E023 E040 E014",
        "avánier": "E02E E040 E015 E02C E040 E010 E044 E02E E046 E014",
    }
    for w, want in read_from_p65.items():
        assert cps(w, "qya") == want, w
    assert cps("vanwa", "qya") == "E015 E040 E010 E017 E040"       # medial nw: númen + vilya, as Tolkien writes vanwa
    # Sindarin, general use: the vowel sign over the consonant after it; ng at the start is nwalme
    assert cps("Elbereth", "sjn") == "E022 E046 E005 E020 E046 E008 E046"
    assert cps("nguruthos", "sjn").startswith("E013")
    assert cps("Angband", "sjn") == "E007 E050 E040 E005 E004 E050 E040"


def test_namarie_pauses():
    """Tolkien's pause marks on Namárië (RGEO p. 76, weft#197): every mark on his page, on the word it
    follows, and the key quotes his definition. Private work: skipped where the owner's copy is absent."""
    p = REPO / "private/tolkien-namarie/curated/pauses.yaml"
    if not p.exists():
        pytest.skip("private work not present")
    marks = {k: v["pause"] for cs in yaml.safe_load(p.read_text()) for k, v in cs["set"].items()}
    assert marks == {
        "nam.1.1.5": "|", "nam.1.2.5": "|||", "nam.1.4.3": "||", "nam.1.6.2": "|", "nam.1.7.2": "|||",
        "nam.1.8.6": "|||", "nam.1.9.5": "|", "nam.1.10.5": "||", "nam.1.11.5": "|||", "nam.1.13.4": "||",
        "nam.1.14.4": "||", "nam.1.15.6": "|||", "nam.1.16.1": "|||", "nam.1.16.4": "||", "nam.1.17.3": "||",
        "nam.1.17.4": "|||"}
    from weft import elvish as E
    assert any("ascending order of time-length and tone-fall" in d for _, d in E.KEY["tolkien"])


def test_namarie_feet():
    """Tolkien's foot divisions on Namárië (RGEO p. 76, weft#200), recorded only where read clearly. Each
    string is the line's own text with | where a hairline is drawn; no line has more than 6 feet
    (RGEO p. 68: 5 or 6), and the lines read in full divide as he says (trochee opening line 2, anapaest
    in the second foot of line 1). Private work: skipped where absent."""
    p = REPO / "private/tolkien-namarie/curated/metre.yaml"
    if not p.exists():
        pytest.skip("private work not present")
    metre = {k: v["metre"] for cs in yaml.safe_load(p.read_text()) for k, v in cs["set"].items()}
    ed = yaml.safe_load((REPO / "private/tolkien-namarie/edition.yaml").read_text())
    text = {f"nam.1.{n}": " ".join(t["t"] for t in l["tokens"]) for n, l in enumerate(ed["sections"][0]["lines"], 1)}
    norm = lambda s: " ".join(s.replace("|", "").split())
    for k, m in metre.items():
        assert norm(m) == " ".join(text[k].split()), k       # the line itself, only dividers added
        assert m.count("|") <= 5, k
    assert metre["nam.1.1"].split("|")[1].strip() == "rië lan"      # the anapaest, foot 2
    assert metre["nam.1.2"].split("|")[0] == "yéni"                  # the opening trochee
    assert {"nam.1.10", "nam.1.12", "nam.1.14"}.isdisjoint(metre)    # not yet read


def test_oshb_short_segments_and_prefixed_divine_name():
    """Pin 167. A short OSHB segment no longer indexes past its end ("" in "123" is True, so a pronoun
    with no person broke Dan. 8), and empty features are dropped. The divine name after a prefix is sounded
    from the qere perpetuum: the prefix as written (its vowel is the reading's), then אדני without the
    hateph under its aleph, so לַיהוָה reads laʾdōnāy (Gen 4:3)."""
    from weft import treebank as T
    assert T.oshb_to_ud("Pp", "A") == "PRON|PronType=Prs" and T.oshb_to_ud("V", "A") == "VERB"
    if not (sources_present(REPO / "texts/tanakh-daniel") and sources_present(REPO / "texts/tanakh-genesis")):
        pytest.skip("OSHB sources not fetched (weft acquire); the segment checks above still ran")
    w = REPO / "texts/tanakh-daniel"
    m = yaml.safe_load((w / "manifest.yaml").read_text())
    lex = T.load_strong_lexicon(w / m["edition"]["lexicon"])
    assert len(T.load_oshb(w / m["edition"]["file"], "Dan", 8, 1, 60, lex)) == 27
    g = REPO / "texts/tanakh-genesis"
    gm = yaml.safe_load((g / "manifest.yaml").read_text())
    v = T.load_oshb(g / gm["edition"]["file"], gm["edition"]["osis_book"], 4, 3, 3, T.load_strong_lexicon(g / gm["edition"]["lexicon"]))
    name = next(r for r in v[3] if r.get("perpetuum"))
    assert name["qere"] == "לַֽאדֹנָֽי"


def test_ocr_witness_check_is_order_aware():
    """Pin 170. The OCR witness check walks the edition's lines in order through the witness: a line whose
    readings are copied from a later printed line is out of order, and witness letters left between two
    lines (a dropped line edge) are unattributed. The real Cherokee Constitution passes; two altered copies
    fail with those classes."""
    import copy
    from weft import ocr
    ed = yaml.safe_load((REPO / "texts/cherokee-constitution-1827/edition.yaml").read_text())
    lines = [l for s in ed["sections"] for l in s["lines"]]
    run = lambda e, ls: [c for l in ls for c, _ in ocr.witness_check(l["tokens"], e, "chr")]
    assert run(ed, lines) == []
    # (a) line 3 carries line 6's words: found only after the cursor has moved past it on the next pass
    e2 = copy.deepcopy(ed); l2 = [l for s in e2["sections"] for l in s["lines"]]
    l2[2]["tokens"] = copy.deepcopy(l2[5]["tokens"])
    assert "ocr-line-out-of-order" in run(e2, l2)
    # (b) a line loses its last word: the witness keeps letters no line accounts for
    e3 = copy.deepcopy(ed); l3 = [l for s in e3["sections"] for l in s["lines"]]
    l3[4]["tokens"] = l3[4]["tokens"][:-1]
    assert "ocr-letters-unattributed" in run(e3, l3)


def test_note_links_to_other_works(tmp_path):
    """Pin 77. A note's see: [work, ...] becomes links titled from those works' manifests; a public work's
    note never links to a private work, and a name that is no work is left for weft check to report."""
    import shutil
    from weft import build as B
    d = B.assemble(REPO / "texts/inter-caetera-1493")
    links = [l for n in d["notes"] for l in n.get("see_links", [])]
    assert {"href": "columbus-letter-1493.html", "title": yaml.safe_load((REPO / "texts/columbus-letter-1493/manifest.yaml").read_text())["title"]} in links
    shutil.copytree(REPO / "texts/basho-furuike", tmp_path / "texts/basho-furuike")
    (tmp_path / "private/secret").mkdir(parents=True)
    (tmp_path / "private/secret/manifest.yaml").write_text("work: secret\ntitle: Secret\n")
    nf = tmp_path / "texts/basho-furuike/notes/zz-see.yaml"
    first = yaml.safe_load(next((tmp_path / "texts/basho-furuike/notes").glob("*.yaml")).read_text())[0]["attach"]
    nf.write_text(yaml.safe_dump([{"id": "n.see", "attach": first, "kind": "editorial", "text": "x", "see": ["secret", "no-such-work"]}]))
    n = next(n for n in B.assemble(tmp_path / "texts/basho-furuike")["notes"] if n["id"] == "n.see")
    assert "see_links" not in n and n["see_unknown"] == ["secret", "no-such-work"]


def test_manifest_sound_key_override(tmp_path):
    """Pin 59. A manifest's sound_key replaces a scheme's shared key on that work's page only, and
    weft check reports a sound_key for a scheme the work does not use."""
    import shutil
    from weft import build as B, check as C
    shutil.copytree(REPO / "texts/basho-furuike", tmp_path / "texts/basho-furuike")
    mp = tmp_path / "texts/basho-furuike/manifest.yaml"
    m = yaml.safe_load(mp.read_text())
    m["sound_key"] = {"modern": [["CAPS", "a key written for this work"]], "no-such": [["x", "y"]]}
    mp.write_text(yaml.safe_dump(m, allow_unicode=True))
    d = B.assemble(tmp_path / "texts/basho-furuike")
    assert d["keys"]["modern"] == [("CAPS", "a key written for this work")]
    assert d["keys"]["edo-1686"] == B.assemble(REPO / "texts/basho-furuike")["keys"]["edo-1686"]   # the other scheme keeps the shared key
    r = C.run(tmp_path, "basho-furuike")
    assert "manifest-sound-key" in r["problems"]


def test_lemma_not_in_lexicon_sensor():
    """Pin 47. With the curated corrections ignored, GLAUx's invented lemmas in Epictetus and Marcus are
    caught (the four named in the ticket among them); with corrections and the declared exceptions, the
    drafts report none. Needs the LSJ headword list (weft lexica); skipped where it is absent."""
    from weft import lexica as L
    hw = L.lsj_headwords()
    if hw is None:
        pytest.skip("LSJ headword list not fetched (weft lexica)")
    raw = set()
    for w in ("epictetus-enchiridion", "marcus-meditations"):
        g = yaml.safe_load((REPO / f"texts/{w}/gen/sections.yaml").read_text())
        for l in g["lines"]:
            for t in l["tokens"]:
                lem = t.get("lemma") or ""
                if lem and not lem[:1].isupper() and not (t.get("morph") or "").startswith(("d-", "ADV")) \
                        and lem not in L.grc_lemma_ok() and L.bare_grc(lem) not in hw:
                    raw.add(lem)
    assert {"ταραχθαίνω", "περιβαλέω", "ἀπαραποδύς", "συντεύχω"} <= raw
    for w in ("epictetus-enchiridion", "marcus-meditations"):
        run = yaml.safe_load((REPO / f"texts/{w}/gen/sections.run.yaml").read_text())
        assert "lemma-not-in-lexicon" not in run["failures"], w


def test_tang_falls_back_to_baxter_middle_chinese():
    """Pin 154. A character with no Tang reading in Unihan shows Baxter's Middle Chinese, marked °,
    from the Baxter-Sagart list; a character in neither source stays ?, and the key says both."""
    from weft import chinese as C
    assert C.phonemize("弗", "tang", {})["respell"] == "°pjut"
    assert C.phonemize("〇", "tang", {})["respell"] == "?"
    assert any(sym.startswith("°") for sym, _ in C.KEY["tang"])


def test_notes_check_measures_closeness(tmp_path):
    """Pin 114. weft notes-check: an editorial note sharing a run of 6+ words with the commentary, or quoting
    15+ words, is reported; a retelling in other words passes."""
    from weft import notescheck as N
    src = tmp_path / "commentary.txt"
    src.write_text("The epithet is best taken as of many turns, a man who is never at a loss for a plan.", encoding="utf-8")
    (tmp_path / "w" / "notes").mkdir(parents=True)
    notes = [
        {"id": "n.ok", "kind": "editorial", "text": "The scholar reads the word as describing a resourceful man."},
        {"id": "n.run", "kind": "editorial", "text": "He says it means a man who is never at a loss for words."},
        {"id": "n.quote", "kind": "editorial", "text": "He writes \"one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen\"."},
        {"id": "n.pd", "kind": "quoted", "source": "x", "text": "best taken as of many turns, a man who is never at a loss"},
    ]
    (tmp_path / "w" / "notes" / "n.yaml").write_text(yaml.safe_dump(notes, allow_unicode=True))
    r = N.run(tmp_path / "w", src)
    assert r["notes"] == 3 and not r["ok"]
    assert r["failures"] == {"note-shares-run": 1, "note-quote-too-long": 1}
    assert r["samples"]["note-shares-run"][0].startswith("n.run: 9 words")


def test_tls_context_supplies_intermediates_without_weakening():
    """Pin 69. weft's fetches use the system roots plus pinned intermediates that some servers omit (Oracc);
    hostname checking and verification stay on, and partial chains stay off, so an intermediate never ends
    a chain on its own."""
    import ssl
    from weft import tls
    ctx = tls.context()
    assert ctx.verify_mode == ssl.CERT_REQUIRED and ctx.check_hostname
    assert not ctx.verify_flags & ssl.VERIFY_X509_PARTIAL_CHAIN
    assert all((tls.DIR / n).exists() for n in tls.PINS)


def test_hocr_check_is_core():
    """Pin 63. The hOCR body-column check lives in weft.ocr and runs for any edition whose ocr_check names
    pages: Linschoten's lines pass, and a line with a word changed is reported."""
    import copy
    from weft import ocr, dutch
    assert not hasattr(dutch, "line_checks")            # the check is core, not the Dutch module's
    if not sources_present(REPO / "texts/linschoten-japan"):
        pytest.skip("Linschoten's hOCR not fetched (weft acquire)")
    ed = yaml.safe_load((REPO / "texts/linschoten-japan/edition.yaml").read_text())
    lines = [l for s in ed["sections"] for l in s["lines"] if isinstance(l, dict)]
    assert all(ocr.hocr_check(l["tokens"], ed) == [] for l in lines)
    bad = copy.deepcopy(lines[0]["tokens"]); bad[0]["t"] = "Xyzzy"; bad[0].pop("ocr", None)
    assert ocr.hocr_check(bad, ed)[0][0] == "edition-not-in-source"


def test_keyed_treebank_core_sensors(tmp_path):
    """Pin 70. A keyed treebank (format: keyed) is read by the language module's load_treebank and looked up
    by draft, which reports under the core names: a token whose identifier is not in the corpus as
    no-treebank-word, a form that differs as form-mismatch, an unlemmatized word as treebank-lemma-missing.
    Uses a copy of the Enheduanna work; skipped where its Oracc file is not fetched."""
    import shutil
    from weft import draft
    src = REPO / "texts/enheduanna-temple-hymns"
    if not sources_present(src):
        pytest.skip("Oracc file not fetched (weft acquire)")
    wd = tmp_path / "texts" / "enheduanna-temple-hymns"
    shutil.copytree(src, wd)
    ed = yaml.safe_load((wd / "edition.yaml").read_text())
    toks = [t for s in ed["sections"] for l in s["lines"] if isinstance(l, dict) for t in l["tokens"]]
    toks[0]["ref"] = "P346196.no.such"            # no row
    toks[1]["t"] = toks[1]["t"] + "x"               # a form Oracc does not have
    (wd / "edition.yaml").write_text(yaml.safe_dump(ed, allow_unicode=True, sort_keys=False))
    r = draft.run(wd)
    assert r["failures"].get("no-treebank-word") == 1
    assert r["failures"].get("form-mismatch") == 1
    assert r["failures"].get("treebank-lemma-missing") == 4
    assert not any(k.startswith(("oracc-", "tla-")) for k in r["failures"])


def test_greek_vowel_length_from_lexicon():
    """Pin 17. A long α, ι, υ the spelling does not show: the first-declension -ας is long (a rule, needs no
    data); with the LSJ quantity list (weft lexica), the lemma's headword marks carry over to the form's
    stem, and they agree with the hand tables, which were checked against the hexameter."""
    from weft import greek as G, lexica as L
    assert G.first_declension_as("ψυχὰς", "ψυχή") == "ψυχᾱ̀ς"          # accusative plural
    assert G.first_declension_as("ἄνδρας", "ἀνήρ") is None              # third declension: short
    assert G.unmarked_dichrona("ἄνδρα") == 2 and G.unmarked_dichrona("ψῡχήν") == 0 and G.unmarked_dichrona("παῖς") == 0
    if L.lsj_long_marks() is None:
        pytest.skip("LSJ quantity list not built (weft lexica)")
    assert G.quantity_from_lexicon("ψυχὰς", "ψυχή") == "ψῡχᾱ̀ς"
    assert G.quantity_from_lexicon("μυθήσασθαι", "μυθέομαι") is not None
    assert G.quantity_from_lexicon("φύσις", "φύσις") is None              # LSJ: short υ, nothing to mark


def test_greek_vowel_length_by_lemma():
    """Lengths LSJ gives outside the headword's own letters (data/grc_quantities_lemma.yaml): a bracket, a
    principal part, the circumflex of the headword, a length that holds in one kind of Greek only."""
    import unicodedata
    from weft import greek as G
    q = lambda form, lemma, kind="prose": unicodedata.normalize("NFC", G.lemma_quantity(form, lemma, kind) or form)
    same = lambda x: unicodedata.normalize("NFC", x)
    for form, lemma, want in (
            ("νίκην", "νίκη", "νῑ́κην"), ("κίνδυνον", "κίνδυνος", "κίνδῡνον"),      # a bracket: νίκη [ῑ]
            ("πράγματα", "πρᾶγμα", "πρᾱ́γματα"), ("πράξεις", "πρᾶξις", "πρᾱ́ξεις"),   # the headword's circumflex
            ("ἔλυσα", "λύω", "ἔλῡσα"),                                               # a principal part
            ("ἀποκρίνασθαι", "ἀποκρίνω", "ἀποκρῑ́νασθαι"),                           # a compound
            ("ἀκίνητον", "ἀκίνητος", "ἀκῑ́νητον")):                                  # a derived word
        assert q(form, lemma) == same(want), form
    # one kind of Greek: καλός has a long α in Homer and a short one in Athens
    assert q("καλὸν", "καλός", "epic") == same("κᾱλὸν")
    assert q("καλὸν", "καλός", "tragic") == "καλὸν" and q("καλὸν", "καλός") == "καλὸν"
    # a macron before the breathing does not turn it into an elision mark: ἀίξασα keeps its four syllables
    assert G.phonemize(q("ἀίξασα", "ἀίσσω", "epic"), "restored")["syllables"] == 4
    # forms of the same words that are short, and look-alikes
    for form, lemma in (("κρινεῖ", "κρίνω"), ("αἰῶνα", "αἰών"), ("γίγνεται", "γίγνομαι"), ("λύσις", "λύσις")):
        assert G.lemma_quantity(form, lemma) is None, form
    # the meter shows a short vowel where the rule would have a long one (Iliad 1.147, 1.555)
    assert G.lemma_quantity("ἱλάσσεαι", "ἱλάσκομαι", "epic") is None
    assert G.lemma_quantity("παρείπῃ", "παρεῖπον", "epic") is None


def test_greek_headword_length_stays_off_other_endings():
    """A long vowel in a headword's ending is not carried to a form with another ending, and the accent can
    show that a last -ας is short."""
    import unicodedata
    from weft import greek as G, lexica as L
    for form, lemma in (("γυναῖκας", "γυνή"), ("ἔοικας", "ἔοικα"), ("μέμονάς", "μέμονα")):
        assert G.first_declension_as(form, lemma) is None, form
    if L.lsj_long_marks() is None:
        pytest.skip("LSJ quantity list not built (weft lexica)")
    for form, lemma in (("Αἴαντος", "Αἴας"), ("μέλανος", "μέλας"), ("ἅπαντα", "ἅπας"), ("ἀπόλλυμαι", "ἀπόλλυμι")):
        assert "\u0304" not in unicodedata.normalize("NFD", G.quantity_from_lexicon(form, lemma) or form), form


def test_greek_endings_take_their_length_from_the_declension():
    """The length of an ending comes from case, number, declension and accent (Smyth's grammar), told by the tag and
    the lemma: the same letters are long in one declension and short in another."""
    import unicodedata
    from weft import greek as G
    same = lambda x: unicodedata.normalize("NFC", x)
    q = lambda form, lemma, tag, kind="prose": same(G.ending_quantity(form, lemma, tag, kind) or form)
    for form, lemma, tag, want in (
            ("σοφία", "σοφία", "n-s---fn-", "σοφίᾱ"), ("ἡμέραν", "ἡμέρα", "n-s---fa-", "ἡμέρᾱν"),        # Smyth 218
            ("ἀξία", "ἄξιος", "a-s---fn-", "ἀξίᾱ"), ("ἀξίας", "ἄξιος", "a-s---fg-", "ἀξίᾱς"),            # 287
            ("τὰς", "ὁ", "l-p---fa-", "τᾱ̀ς"), ("τάσδε", "ὅδε", "p-p---fa-", "τᾱ́σδε"),                    # 332, 333
            ("οὔσας", "εἰμί", "v-pppafa-", "οὔσᾱς"), ("ἑαυτὰς", "ἑαυτοῦ", "p-p---fa-", "ἑαυτᾱ̀ς"),
            ("πολίτας", "πολίτης", "n-p---ma-", "πολίτᾱς"), ("νεανίας", "νεανίας", "n-s---mn-", "νεανίᾱς"),  # 222
            ("Ἀτρεΐδαο", "Ἀτρείδης", "n-s---mg-", "Ἀτρεΐδᾱο"), ("θεάων", "θεά", "n-p---fg-", "θεᾱ́ων"),    # 214 D.
            ("πιείρας", "πίων", "a-p---fa-", "πιείρᾱς"), ("Ἀτρεΐδα", "Ἀτρείδης", "n-d---mn-", "Ἀτρεΐδᾱ"),                                              # the dual
            ("βασιλέα", "βασιλεύς", "n-s---ma-", "βασιλέᾱ"), ("βασιλέας", "βασιλεύς", "n-p---ma-", "βασιλέᾱς"),  # 275
            ("λύσας", "λύω", "v-sapamn-", "λύσᾱς"), ("λύσασα", "λύω", "v-sapafn-", "λύσᾱσα"),             # 306
            ("λύσασιν", "λύω", "v-papamd-", "λύσᾱσιν"), ("δεικνὺς", "δείκνυμι", "v-sppamn-", "δεικνῡ̀ς"),  # 306, 308
            ("Κάλχας", "Κάλχας", "n-s---mn-", "Κάλχᾱς"),                                                  # 245, 250
            ("οἰκίαν", "οἰκία", "NOUN|Case=Acc|Gender=Fem|Number=Sing", "οἰκίᾱν")):                       # the other tag form
        assert q(form, lemma, tag) == same(want), form
    for form, lemma, tag in (
            ("γέφυρα", "γέφυρα", "n-s---fn-"), ("ἀλήθειά", "ἀλήθεια", "n-s---fn-"), ("μοῖραν", "μοῖρα", "n-s---fa-"),  # the accent
            ("δόξαν", "δόξα", "n-s---fa-"), ("μία", "εἷς", "a-s---fn-"), ("οὐδεμίαν", "οὐδείς", "a-s---fa-"),   # 219, 349
            ("παῖδας", "παῖς", "n-p---ca-"), ("ἐλπίδας", "ἐλπίς", "n-p---fa-"), ("βελτίονας", "ἀγαθός", "a-p---fac"),  # third
            ("μητέρα", "μήτηρ", "n-s---fa-"), ("ἄξια", "ἄξιος", "a-p---nn-"), ("λύσαν", "λύω", "v-sapann-"),
            ("πολῖτα", "πολίτης", "n-s---mv-"), ("μέγας", "μέγας", "a-s---mn-"), ("φυγὰς", "φυγάς", "n-s---mn-"),
            ("γέρας", "γέρας", "n-s---nn-"), ("δοὺς", "δίδωμι", "v-sapamn-"), ("λύσας", "λύω", "")):
        assert G.ending_quantity(form, lemma, tag) is None, form
    # the kind of Greek: Doric ᾱ under a lemma in -η in the songs of tragedy, a second noun with a short α in prose;
    # -έα of a king is long in Athens and not in Homer; the vocative is short in Homer
    assert q("ὀργά", "ὀργή", "n-s---fn-", "tragic") == same("ὀργᾱ́") and q("δίκαν", "δίκη", "n-s---fa-", "tragic") == same("δίκᾱν")
    assert G.ending_quantity("νάρκα", "νάρκη", "n-s---fn-") is None
    assert G.ending_quantity("Τυδέα", "Τυδεύς", "n-s---ma-", "epic") is None
    assert G.ending_quantity("νύμφα", "νύμφη", "n-s---fv-", "epic") is None
    # with a tag the ending goes by the tag; without one, as before
    assert G.quantity_from_lexicon("γλαφυρὰς", "γλαφυρός", "epic", None, "a-p---fa-") == same("γλαφυρᾱ̀ς")
    assert G.quantity_from_lexicon("γλαφυρὰς", "γλαφυρός", "epic") is None
    assert G.quantity_from_lexicon("ἐὰν", "ἐάν") == same("ἐᾱ̀ν") and G.quantity_from_lexicon("ἐπειδὰν", "ἐπειδάν") is None
    # Tyrtaeus has the short -ας of Doric twice, where the meter shows it (4.7, 7.1)
    table = yaml.safe_load((REPO / "pipeline/weft/data/grc_quantities_tyrtaeus.yaml").read_text())
    assert table["δημότας"] == "δημότας" and table["δεσπότας"] == "δεσπότας"


def test_greek_perfect_participle_vowel_before_ui():
    """μεμαυῖαν (Iliad 22.186) is με-μα-υῖ-αν: the α does not join the υ. Other words keep their αυ."""
    import unicodedata
    from weft import greek as G
    assert unicodedata.normalize("NFC", G.phonemize("μεμαυῖαν", "restored")["ipa"]) == unicodedata.normalize("NFC", "me.ma.ŷi.an")
    assert unicodedata.normalize("NFC", G.phonemize("ταῦτα", "restored")["ipa"]) == unicodedata.normalize("NFC", "tâu.ta") and G.phonemize("Ὀκταυία", "restored")["ipa"].count(".") == 3


def test_greek_finite_endings_and_cut_off_ones():
    """A verb's own endings: -ᾱσι of the third plural, the α contracted from α and ε in verbs in -άω (Smyth 59), and
    the same endings when elision has cut their last vowel off. The crasis of καί is long like that of the article (68)."""
    import unicodedata
    from weft import greek as G
    same = lambda x: unicodedata.normalize("NFC", x)
    q = lambda form, lemma, tag, kind="epic": same(G.quantity_from_lexicon(form, lemma, kind, None, tag) or form)
    for form, lemma, tag, want in (
            ("ἔασι", "εἰμί", "v3ppia---", "ἔᾱσι"), ("προσηύδα", "προσαυδάω", "v3siia---", "προσηύδᾱ"),
            ("ὅρα", "ὁράω", "v2spma---", "ὅρᾱ"), ("ἑώρα", "ὁράω", "v3siia---", "ἑώρᾱ"),
            ("φωνήσασʼ", "φωνέω", G.elided_tag("v-sapafn-"), "φωνήσᾱσʼ")):
        assert q(form.rstrip("ʼ"), lemma, tag).rstrip("ʼ") == same(want).rstrip("ʼ"), form
    # not a contracted verb: the -α of the aorist is short
    assert q("ἔλυσα", "λύω", "v1saia---").endswith("σα") and q("ἔπεμψα", "πέμπω", "v1saia---") == "ἔπεμψα"
    for form in ("κἀγὼ", "κἀπὶ", "κἀκεῖνα", "τἀνδρὸς"):
        assert "\u0304" in unicodedata.normalize("NFD", G.quantity_from_lexicon(form, "x", "prose") or form), form
    # κακός has a smooth breathing nowhere: no crasis, no length
    assert "\u0304" not in unicodedata.normalize("NFD", G.quantity_from_lexicon("κακὰ", "κακός") or "κακὰ")


def test_greek_lengths_the_meter_of_homer_showed():
    """Lengths the lexicon gives and the sound of Homer lacked, found by laying the sound beside the meter
    (tools/homer/meter_sound.py)."""
    import unicodedata
    from weft import greek as G
    same = lambda x: unicodedata.normalize("NFC", x)
    q = lambda form, lemma, kind="epic": same(G.lemma_quantity(form, lemma, kind) or form)
    for form, lemma, want in (
            ("Ποσειδάων", "Ποσειδῶν", "Ποσειδᾱ́ων"), ("Ἀγέλαος", "Ἀγέλαος", "Ἀγέλᾱος"), ("Τυδεΐδης", "Τυδείδης", "Τῡδεΐδης"),
            ("ἱερεύς", "ἱερεύς", "ἱερεύς"), ("μάστιγας", "μάστιξ", "μάστῑγας"), ("ἰητῆρα", "ἰητήρ", "ῑ̓ητῆρα"),
            ("πυροφόρον", "πυροφόρος", "πῡροφόρον"), ("κληίδεσσιν", "κλείς", "κληῑ́δεσσιν")):
        assert q(form, lemma) == same(want), form
    # one kind of Greek only: ἰατρός has a long ι in tragedy, and no mark is made for prose
    assert unicodedata.normalize("NFD", q("ἰατροῦ", "ἰατρός", "tragic")).startswith("ι\u0304")
    assert "\u0304" not in unicodedata.normalize("NFD", q("ἰατροῦ", "ἰατρός", "prose"))


def test_greek_length_of_one_word_by_its_id():
    """A spelling Homer has with two lengths is settled word by word, by the word's id, in the poem's own table: ἵκοντο
    is long with the augment and short without it."""
    import unicodedata
    gen = {}
    for f in (REPO / "texts/homer-iliad/gen").glob("*.yaml"):
        if ".run." in f.name:
            continue
        d = yaml.load(f.read_text(), getattr(yaml, "CSafeLoader", yaml.SafeLoader))
        for ln in (d if isinstance(d, list) else d["lines"]):
            gen.update({t["id"]: t for t in ln["tokens"]})
    table = yaml.safe_load((REPO / "pipeline/weft/data/grc_quantities_iliad.yaml").read_text())
    ids = {k: v for k, v in table.items() if k.startswith("il.")}
    assert ids["il.1.484.4"] and gen["il.1.484.4"]["surface"] == "ἵκοντο"
    ipa = lambda t: unicodedata.normalize("NFC", t["sound"]["restored"]["ipa"])
    assert ipa(gen["il.1.484.4"]) == unicodedata.normalize("NFC", "híː.kon.to")
    short = [t for i, t in gen.items() if t["surface"] == "ἵκοντο" and i not in ids]
    assert short and all(ipa(t) == unicodedata.normalize("NFC", "hí.kon.to") for t in short)
    # every entry is for a word of the poem, and is that word with nothing but lengths added
    bare = lambda x: "".join(c for c in unicodedata.normalize("NFD", x.lower()) if unicodedata.category(c) == "Ll")
    for i, v in ids.items():
        if i in gen:                              # an entry may wait for a book that is not in the edition yet
            assert bare(v) == bare(gen[i]["surface"]), i


@pytest.mark.parametrize("works", [("homer-iliad", "homer-odyssey"), ("sophocles-ajax", "sophocles-antigone", "sophocles-philoctetes"),
                                   ("aeschylus-persians", "sappho-poems", "tyrtaeus-elegies")])
def test_the_sound_of_greek_verse_agrees_with_its_meter(works):
    """No open syllable is sounded short where the meter has a long one, or long where it has a short one, but the
    words listed with a reason in tools/homer/meter_sound_known.yaml."""
    import subprocess, sys
    out = subprocess.run([sys.executable, str(REPO / "tools/homer/meter_sound.py"), *works], capture_output=True, text=True, cwd=REPO)
    assert out.returncode == 0, out.stderr[-800:]
    assert "SHORT, VERSE LONG: 0 rows" in out.stdout and "LONG, VERSE SHORT: 0 rows" in out.stdout, out.stdout[:3000]


def test_vowel_lengths_from_the_lexicon_never_break_a_verse():
    """The lexicon's lengths take part in the scan, but the meter wins: a line that fits without them and not
    with them keeps its first scan, and the contradiction is returned."""
    from weft import draft as D, greek as G
    line = "νῦν δʼ αἰνῶς δείδοικα κατὰ φρένα μή σε παρείπῃ".split()
    scan = lambda q: G.scan_hexameter(line, q, detail=True)
    first = scan({})
    kept, against = D.scan_marked(scan, {}, {"παρείπῃ": "πᾱρείπῃ"})
    assert first[0] and kept == first and against == "πᾱρείπῃ"
    line2 = "πολλὰ δʼ ἄρʼ ἔνθα καὶ ἔνθʼ ἴθυσε μάχη πεδίοιο".split()
    got, against = D.scan_marked(lambda q: G.scan_hexameter(line2, q, detail=True), {}, {"ἴθυσε": "ῑ̓́θῡσε"})
    assert got[0] == "—◡◡|—◡◡|——|—◡◡|—◡◡|—×" and against is None        # Iliad 6.2


def test_latin_quantities_draft_from_lewis_and_short(tmp_path):
    """Pin 21. weft quantities proposes table entries from Lewis and Short for the forms no table lists. With
    the Res Gestae's own table withheld, its proposals are checked against that table: at least 85% of the
    long marks it places are long there (90% measured), no proposal marks a nominative ending onto another
    form (aedem stays short), and nothing is written to a table. Needs weft lexica; skipped without it."""
    import shutil, unicodedata as ud
    from weft import quantities as Q, lexica as L
    if L.ls_long_marks() is None:
        pytest.skip("Lewis and Short list not built (weft lexica)")
    wd = tmp_path / "texts" / "res-gestae-augusti"
    shutil.copytree(REPO / "texts/res-gestae-augusti", wd, ignore=shutil.ignore_patterns("sources"))
    (tmp_path / "pipeline/weft/data").mkdir(parents=True)
    shutil.copy(REPO / "pipeline/weft/data/lat_quantities.yaml", tmp_path / "pipeline/weft/data/")
    m = yaml.safe_load((wd / "manifest.yaml").read_text())
    m["quantities"] = ["pipeline/weft/data/lat_quantities.yaml"]
    (wd / "manifest.yaml").write_text(yaml.safe_dump(m, allow_unicode=True))
    r = Q.run(wd)
    prop = yaml.safe_load((wd / "gen/quantities-proposed.yaml").read_text())
    held = yaml.safe_load((REPO / "pipeline/weft/data/lat_quantities_resgestae.yaml").read_text())
    def longs(s):
        out, k = set(), -1
        for ch in ud.normalize("NFD", s.lower()):
            if ud.combining(ch):
                if ch == "̄" and k >= 0:
                    out.add(k)
            elif "a" <= ch <= "z":
                k += 1
        return out
    placed = agree = 0
    for f, v in prop.items():
        if isinstance(held.get(f), str):
            p, h = longs(v), longs(held[f].replace("+", ""))
            placed += len(p); agree += len(p & h)
    assert r["proposed"] > 300 and agree / placed >= 0.85, (agree, placed)
    assert "aedem" not in prop or "̄" not in ud.normalize("NFD", prop["aedem"])
    assert not any("[" in k or "]" in k for k in prop)


def test_verse_text_headings_and_margin_numbers():
    """Beowulf (Harrison and Sharp 1894): the editors' section headings in capitals are not verses, a heading that
    runs onto a second line is still one heading, reading stops before the appendix, and the one margin number the
    edition misprints (2175 for 2475) is reported rather than trusted."""
    path = REPO / "texts" / "beowulf" / "sources" / "harrison-sharp1894.txt"
    if not path.exists():           # sources are fetched by each user; CI has none
        return
    ed, sect, probs = draft.verse_lines(path, "I. THE PASSING OF SCYLD.", 1, 9999, "APPENDIX", True)
    assert len(ed) == 3184 and max(ed) == 3184
    assert probs == ["margin-number-mismatch:2475 printed 2175"]
    assert sect[1][0] == "I" and sect[53][0] == "II" and sect[3184][0] == "XLIII"
    assert len({s[0] for s in sect.values()}) == 43
    assert sect[2146][1].endswith("BEÓWULF REIGNS.")              # the heading's second line joins it
    assert draft.heading_case("THE DISCOURSE IS ENDED.--BEÓWULF PREPARES TO LEAVE.") == \
        "The Discourse Is Ended.--Beówulf Prepares to Leave."


def test_middle_english_sound_and_count():
    """Chaucer's London English: the lexicon gives the sound, one rule decides final -e, and the
    line count allows one weak syllable over ten."""
    from weft import middleenglish as me
    say = lambda w, **k: me.phonemize(w, "london-1390", None, **k)
    assert say("shoures")["respell"] == "SHOO-ruhs"         # ou is the vowel of goose, before the shift
    assert say("knight")["respell"] == "knikht"             # k and gh are sounded
    assert say("swete")["respell"] == "SWAY-tuh"            # close long e; final -e sounded
    assert say("zzyx")["known"] is False                    # a form the lexicon lacks is reported
    assert me.entry_problems("ˈsoːt(ə)") == [] and me.entry_problems("soːtə")   # two syllables need a stress mark
    line = lambda s: [{"t": w} for w in s.split()]
    # droghte of, Marche hath: -e drops before a vowel and before a weak h
    l2 = line("The droghte of Marche hath perced to the rote,")
    assert me.resolve("droghte", l2[1], l2[2])[0] == ["drɔːxt"] or len(me.resolve("droghte", l2[1], l2[2])[0]) == 1
    assert len(me.resolve("Marche", l2[3], l2[4])[0]) == 1
    assert me.scan(l2) == (11, True)                        # ten and a weak eleventh: ro-te
    assert me.line_metre(l2, {"metre": {"name": "pentameter"}}) == ("11 syllables · ends on an unstressed syllable", [])
    # an edition mark overrules the rule; m counts a glide; extra declares a long line
    l = line("Ful ofte tyme he hadde the bord bigonne")
    assert me.line_metre(l, {"metre": {"name": "pentameter"}})[1]            # hadde the: twelve as the rule reads it
    l[4]["e"] = "-"
    assert me.line_metre(l, {"metre": {"name": "pentameter"}})[1] == []
    h = line("Twenty bokes, clad in blak or reed,")
    assert "headless" in me.line_metre(h, {"metre": {"name": "pentameter"}})[0]
    assert me.token_fields("rote,", {"t": "rote,"}, {})[0].get("punct") == ","
    assert me.resolve("/ˈrɔːt(ə)/", {"t": "rote"}, None)[0] == ["ˈrɔː", "tə"]   # a homograph sounded by the edition


def test_chaucer_general_prologue_checks():
    """The General Prologue passes its check, every line is counted, and the standard line numbers hold."""
    r = check.run(REPO, "chaucer-general-prologue")
    assert r["ok"], r["problems"]
    data = yaml.safe_load((REPO / "texts/chaucer-general-prologue/gen/sections.yaml").read_text())
    lines = data["lines"]
    assert len(lines) == 858 and all(l.get("metre") for l in lines)
    assert lines[444]["id"] == "ct.gp.445" and lines[444]["text"].startswith("A good Wyf was ther of bisyde Bathe")
    assert lines[630]["text"] == "Ne oynement that wolde clense and byte,"      # the printed reading, not the transcription's "dense"
    assert sum(1 for l in lines if "headless" in l["metre"]) == 7             # the seven headless lines


def test_chaucer_knights_tale_checks():
    """The Knight's Tale passes its check, whole, numbered as Fragment A between the General Prologue and the Miller."""
    r = check.run(REPO, "chaucer-knights-tale")
    assert r["ok"], r["problems"]
    data = yaml.safe_load((REPO / "texts/chaucer-knights-tale/gen/sections.yaml").read_text())
    lines = data["lines"]
    assert len(lines) == 2250 and sum(len(l["tokens"]) for l in lines) == 17112
    assert [int(l["id"].split(".")[2]) for l in lines] == list(range(859, 3109))
    assert (lines[0]["id"], lines[-1]["id"]) == ("ct.kt1a.859", "ct.kt4e.3108")
    assert all(l.get("metre") for l in lines)
    by = {l["id"].split(".")[2]: l for l in lines}
    # Skeat's own corrections, and two slips of the transcription mended from the printed page
    assert by["1248"]["text"].endswith("this:") and by["1419"]["text"].endswith("Emelye;")
    assert "ther-to he was" in by["1424"]["text"] and "his heed ther" in by["2043"]["text"]
    # one spelling, two words: see the verb, and the sea
    say = lambda line, word: [t["sound"]["london-1390"]["ipa"] for t in by[line]["tokens"] if t["surface"].lower() == word]
    assert say("1956", "see") == ["sɛː"] and say("1955", "see") == ["seː"]
    # the translation of 1912 leaves lines out, and notes say so
    notes = yaml.safe_load((REPO / "texts/chaucer-knights-tale/notes/knights-tale.yaml").read_text())
    for n in ("1059", "2113", "2884"):
        assert any(n in x["text"] + x["attach"] and "1912" in x["text"] and "leaves" in x["text"] for x in notes), n


def test_chaucer_millers_tale_checks():
    """The Miller's Prologue and Tale pass their check, and every line carries its Fragment A number."""
    r = check.run(REPO, "chaucer-millers-tale")
    assert r["ok"], r["problems"]
    data = yaml.safe_load((REPO / "texts/chaucer-millers-tale/gen/sections.yaml").read_text())
    lines = data["lines"]
    assert len(lines) == 746 and all(l.get("metre") for l in lines)
    by = {l["id"]: l for l in lines}
    # a section's `first` numbers its lines from the fragment's count, not from 1
    assert lines[0]["id"] == "ct.mip.3109" and lines[77]["id"] == "ct.mip.3186" and lines[-1]["id"] == "ct.mit.3854"
    assert by["ct.mit.3187"]["text"] == "Whylom ther was dwellinge at Oxenford"
    assert by["ct.mit.3187"]["tokens"][0]["id"] == "ct.mit.3187.1"
    # the printed readings, not the transcription's "be", "shall" and "hole"
    assert by["ct.mit.3201"]["text"] == "And ther-to he was sleigh and ful privee,"
    assert by["ct.mit.3502"]["text"].startswith("Thou shalt up-on") and "thou shalt laughen" in by["ct.mit.3722"]["text"]
    assert by["ct.mit.3812"]["text"] == "The hote culter brende so his toute,"
    # the night-spell is a charm in a looser measure, declared and not forced to ten
    assert by["ct.mit.3483"]["metre"].startswith("8 syllables")
    # the translation of 1912 leaves out the kiss: one span of asterisks, and a note saying so
    sense = yaml.safe_load((REPO / "texts/chaucer-millers-tale/sense/tatlock-mackaye1912.yaml").read_text())
    gap = [s for s in sense["spans"] if s["lines"] == ["ct.mit.3716", "ct.mit.3759"]]
    assert gap and gap[0]["text"] == "* * * * *"
    notes = yaml.safe_load((REPO / "texts/chaucer-millers-tale/notes/millers-tale.yaml").read_text())
    assert any(n["attach"] == "ct.mit.3716" and "leaves out lines 3716 to 3759" in n["text"] for n in notes)


def test_chaucer_reeves_tale_checks():
    """The Reeve's Prologue and Tale pass their check, whole, and the two students sound northern where the others do not."""
    r = check.run(REPO, "chaucer-reeves-tale")
    assert r["ok"], r["problems"]
    data = yaml.safe_load((REPO / "texts/chaucer-reeves-tale/gen/sections.yaml").read_text())
    lines = data["lines"]
    assert len(lines) == 470 and sum(len(l["tokens"]) for l in lines) == 3822
    assert [int(l["id"].split(".")[2]) for l in lines] == list(range(3855, 4325))
    assert (lines[0]["id"], lines[66]["id"], lines[-1]["id"]) == ("ct.rep.3855", "ct.ret.3921", "ct.ret.4324")
    assert all(l.get("metre") for l in lines)
    by = {l["id"].split(".")[2]: l for l in lines}
    assert by["3921"]["text"] == "At Trumpington, nat fer fro Cantebrigge,"
    # the printed readings, not the transcription's "By" and its extra comma
    assert by["4220"]["text"].startswith("Ey, benedicite!") and by["4296"]["text"] == "And by the wal a staf she fond anon,"
    say = lambda line, word: [t["sound"]["london-1390"]["ipa"] for t in by[line]["tokens"] if t["surface"].lower() == word]
    # John's northern long a in "na" and "ham", and the Reeve's London "no" and "so"
    assert say("4026", "na") == ["naː"] and say("4032", "ham") == ["haːm"] and say("4040", "swa") == ["swaː"]
    assert say("4067", "no") == ["nɔː"] and say("4001", "so") == ["sɔː"]
    # the translation of 1912 leaves lines out, and notes say so
    notes = yaml.safe_load((REPO / "texts/chaucer-reeves-tale/notes/reeves-tale.yaml").read_text())
    for n in ("4164", "4178", "4194", "4200", "4214", "4236", "4264", "4271", "4283", "4317"):
        assert any(x["attach"].split(".")[2] == n and "1912" in x["text"] and "leaves" in x["text"] for x in notes), n


def test_chaucer_cooks_tale_checks():
    """The Cook's Prologue and Tale pass their check, and end Fragment A where the tale breaks off."""
    r = check.run(REPO, "chaucer-cooks-tale")
    assert r["ok"], r["problems"]
    data = yaml.safe_load((REPO / "texts/chaucer-cooks-tale/gen/sections.yaml").read_text())
    lines = data["lines"]
    assert len(lines) == 98 and sum(len(l["tokens"]) for l in lines) == 771
    assert [int(l["id"].split(".")[2]) for l in lines] == list(range(4325, 4423))
    assert (lines[0]["id"], lines[40]["id"]) == ("ct.cop.4325", "ct.cot.4365") and all(l.get("metre") for l in lines)
    assert lines[-1]["text"] == "A shoppe, and swyved for hir sustenance."
    assert lines[11]["text"] == "If ever, sith I highte Hogge of Ware,"
    # what the manuscripts say where the tale stops
    notes = yaml.safe_load((REPO / "texts/chaucer-cooks-tale/notes/cooks-tale.yaml").read_text())
    assert any(n["attach"] == "ct.cot.4422" and "maked Chaucer na more" in n["text"] for n in notes)
    # General Prologue, Knight, Miller, Reeve and Cook: Fragment A without a gap, lines 1 to 4422
    works = ("general-prologue", "knights-tale", "millers-tale", "reeves-tale", "cooks-tale")
    ids = [l["id"] for w in works for l in yaml.safe_load((REPO / f"texts/chaucer-{w}/gen/sections.yaml").read_text())["lines"]]
    assert [int(i.split(".")[2]) for i in ids] == list(range(1, 4423))


def test_chaucer_wife_of_bath_checks():
    """The Wife of Bath's Prologue and Tale pass their check, and every line carries its Fragment D number."""
    r = check.run(REPO, "chaucer-wife-of-bath")
    assert r["ok"], r["problems"]
    data = yaml.safe_load((REPO / "texts/chaucer-wife-of-bath/gen/sections.yaml").read_text())
    lines = data["lines"]
    assert len(lines) == 1264 and all(l.get("metre") for l in lines)
    by = {l["id"]: l for l in lines}
    assert lines[0]["id"] == "ct.wbp.1" and lines[0]["text"] == "'Experience, though noon auctoritee"
    # the prologue ends at 856 and the tale goes on with the fragment's count
    assert lines[855]["id"] == "ct.wbp.856" and lines[856]["id"] == "ct.wbt.857" and lines[-1]["id"] == "ct.wbt.1264"
    # the printed readings, where the transcription slipped
    assert by["ct.wbp.108"]["text"] == "Bad nat every wight he sholde go selle"
    assert "woot thy pacience" in by["ct.wbp.849"]["text"]
    assert " bere yow" in by["ct.wbt.1108"]["text"]
    # a dash joined to two words divides them and is not part of a word's sound
    assert "that,—as" in by["ct.wbp.104"]["text"]
    # the translation of 1912 leaves lines out, and notes say so
    notes = yaml.safe_load((REPO / "texts/chaucer-wife-of-bath/notes/wife-of-bath.yaml").read_text())
    assert any(n["attach"] == "ct.wbp.115" and "leaves out lines 115 to 134" in n["text"] for n in notes)
def test_chaucer_pardoners_tale_checks():
    """The words of the Host, the Pardoner's Prologue and the Tale pass their check, numbered as Fragment C."""
    r = check.run(REPO, "chaucer-pardoners-tale")
    assert r["ok"], r["problems"]
    data = yaml.safe_load((REPO / "texts/chaucer-pardoners-tale/gen/sections.yaml").read_text())
    lines = data["lines"]
    assert len(lines) == 682 and sum(len(l["tokens"]) for l in lines) == 5288
    assert all(l.get("metre") for l in lines)
    by = {l["id"]: l for l in lines}
    # three sections, each numbered on from the fragment's count
    assert [lines[i]["id"] for i in (0, 41, 42, 175, 176, -1)] == [
        "ct.pdh.287", "ct.pdh.328", "ct.pdp.329", "ct.pdp.462", "ct.pdt.463", "ct.pdt.968"]
    assert by["ct.pdp.334"]["text"] == '"Radix malorum est Cupiditas."'
    # the printed reading, where the transcription slipped
    assert "thou shalt nat so" in by["ct.pdt.750"]["text"]
    # Skeat's brackets around the word he supplied are set aside in the text, and a note keeps them
    assert "[" not in by["ct.pdt.871"]["text"] and " of " in by["ct.pdt.871"]["text"]
    # one spelling, two words: Latin est, and est for east
    say = lambda line, word: [t["sound"]["london-1390"]["ipa"] for t in by[line]["tokens"] if t["surface"].lower() == word]
    assert say("ct.pdp.334", "est") == ["ɛst"] and say("ct.pdp.396", "est") == ["ɛːst"]
    # the translation of 1912 leaves a line out, and a note says so
    notes = yaml.safe_load((REPO / "texts/chaucer-pardoners-tale/notes/pardoners-tale.yaml").read_text())
    assert any(n["attach"] == "ct.pdt.536" and "leaves this line out" in n["text"] for n in notes)


def test_chaucer_nuns_priests_tale_checks():
    """The Nun's Priest's Prologue, Tale and Epilogue pass their check, numbered as Skeat's Group B."""
    r = check.run(REPO, "chaucer-nuns-priests-tale")
    assert r["ok"], r["problems"]
    data = yaml.safe_load((REPO / "texts/chaucer-nuns-priests-tale/gen/sections.yaml").read_text())
    lines = data["lines"]
    assert len(lines) == 696 and sum(len(l["tokens"]) for l in lines) == 5387
    assert all(l.get("metre") for l in lines)
    by = {l["id"]: l for l in lines}
    # three sections, each numbered on from the group's count
    assert [lines[i]["id"] for i in (0, 53, 54, 679, 680, -1)] == [
        "ct.npp.3957", "ct.npp.4010", "ct.npt.4011", "ct.npt.4636", "ct.npe.4637", "ct.npe.4652"]
    # Skeat's own corrections, one of them declared against the transcription
    assert by["ct.npt.4167"]["text"].startswith("That al the revers")
    assert "chyde" in by["ct.npt.4541"]["text"]
    # Skeat's brackets around the prefix he supplied are set aside in the text
    assert "y-passed" in by["ct.npt.4379"]["text"]
    # one spelling, two words: beams of light, and trumpets of brass
    say = lambda line, word: [t["sound"]["london-1390"]["ipa"] for t in by[line]["tokens"] if t["surface"].lower() == word]
    assert say("ct.npt.4132", "bemes") == ["ˈbɛː.məs"] and say("ct.npt.4588", "bemes") == ["ˈbeː.məs"]
    # the translation of 1912 leaves lines out, and notes say so
    notes = yaml.safe_load((REPO / "texts/chaucer-nuns-priests-tale/notes/nuns-priests-tale.yaml").read_text())
    assert any(n["attach"] == "ct.npe.4642" and "leaves out lines 4642 to 4644" in n["text"] for n in notes)


def test_chaucer_franklins_tale_checks():
    """The Franklin's Prologue and Tale pass their check, whole, with the four printed readings and the notes on the promise."""
    r = check.run(REPO, "chaucer-franklins-tale")
    assert r["ok"], r["problems"]
    data = yaml.safe_load((REPO / "texts/chaucer-franklins-tale/gen/sections.yaml").read_text())
    lines = data["lines"]
    assert len(lines) == 952 and sum(len(l["tokens"]) for l in lines) == 7301
    assert [int(l["id"].split(".")[2]) for l in lines] == list(range(673, 1625))
    assert [lines[i]["id"] for i in (0, 36, 56, -1)] == ["ct.frw.673", "ct.frp.709", "ct.frt.729", "ct.frt.1624"]
    assert all(l.get("metre") for l in lines)
    by = {l["id"].split(".")[2]: l for l in lines}
    assert by["1479"]["text"].startswith("Trouthe is the hyeste thing that man may kepe")
    # the printed readings, where the transcription has wool, natural, homes and superstitious
    for n, word in (("885", "woot"), ("1125", "naturel"), ("1191", "hornes"), ("1272", "supersticious")):
        assert word in by[n]["text"].replace(",", "").split(), n
    say = lambda line, word: [t["sound"]["london-1390"]["ipa"] for t in by[line]["tokens"] if t["surface"].lower() == word]
    # dede is a dead man in one line and a deed in another; see is the verb here and the sea there
    assert say("1181", "dede") == ["ˈdɛː.də"] and say("1543", "dede") == ["ˈdeː.də"]
    assert say("854", "see") == ["seː"] and say("1047", "see") == ["sɛː"]
    notes = yaml.safe_load((REPO / "texts/chaucer-franklins-tale/notes/franklins-tale.yaml").read_text())
    at = lambda n: " ".join(x["text"] for x in notes if x["attach"].split(".")[2] == n)
    assert "translation of 1912" in at("1005") and "Boccaccio" in at("710") and "Wife of Bath" in at("747") and "Free" in at("1622")


def test_chaucer_merchants_tale_checks():
    """The Merchant's Prologue, Tale and Epilogue pass their check, whole, and the lines cut in 1912 have a plain translation."""
    r = check.run(REPO, "chaucer-merchants-tale")
    assert r["ok"], r["problems"]
    data = yaml.safe_load((REPO / "texts/chaucer-merchants-tale/gen/sections.yaml").read_text())
    lines = data["lines"]
    assert len(lines) == 1228 and sum(len(l["tokens"]) for l in lines) == 9515
    assert [int(l["id"].split(".")[2]) for l in lines] == list(range(1213, 2441))
    assert [lines[i]["id"] for i in (0, 32, 1206, -1)] == ["ct.mrp.1213", "ct.mrt.1245", "ct.mre.2419", "ct.mre.2440"]
    assert all(l.get("metre") for l in lines)
    by = {l["id"].split(".")[2]: l for l in lines}
    # the printed readings, where the transcription has Justin and fill
    for n, word in (("1689", "Iustin"), ("2326", "ful")):
        assert word in by[n]["text"].replace(",", " ").split(), n
    say = lambda line, word: [t["sound"]["london-1390"]["ipa"] for t in by[line]["tokens"] if t["surface"].lower() == word]
    # to see has the close vowel, whatever the lexicon gives for the sea
    assert say("1923", "see") == ["seː"] and set(say("1598", "see") + say("2387", "see")) == {"seː"}
    plain = yaml.safe_load((REPO / "texts/chaucer-merchants-tale/sense/weft-editorial.yaml").read_text())
    assert plain["translation"] == "weft-editorial"
    ends = lambda e: [int(i.split(".")[2]) for i in e["lines"]]
    covered = {n for e in plain["spans"] for n in range(ends(e)[0], ends(e)[-1] + 1)}
    assert {1305, 1821, 1841, 1958, 2353, 2363, 2376, 2394} <= covered


def test_chaucer_clerks_tale_checks():
    """The Clerk's Prologue and Tale pass their check, whole, stanza by stanza, and the Envoy and the Host's words have a plain translation."""
    r = check.run(REPO, "chaucer-clerks-tale")
    assert r["ok"], r["problems"]
    lines = yaml.safe_load((REPO / "texts/chaucer-clerks-tale/gen/sections.yaml").read_text())["lines"]
    assert len(lines) == 1219 and sum(len(l["tokens"]) for l in lines) == 9427
    place = [l["id"].split(".")[1:] for l in lines]
    assert [int(n) for _, n in place] == [*range(1, 1213), *range(1, 8)]
    # the Prologue in one section, then stanzas: 160 of seven lines, the Envoy in six of six, and the Host's
    assert [sum(1 for s, _ in place if s == x) for x in ("clp", "1", "160", "161", "166", "167")] == [56, 7, 7, 6, 6, 7]
    assert len({s for s, _ in place}) == 168
    assert all(l.get("metre") for l in lines)
    by = {l["id"]: l for l in lines}
    # the printed readings, where the transcription has convey en, boom and bom
    text = {l["id"].split(".", 1)[1]: l["text"].replace(",", " ").split() for l in lines}
    assert "conveyen" in text["clp.55"] and "hoom" in text["102.766"] and "born" in text["158.1160"]
    say = lambda line, word: [t["sound"]["london-1390"]["ipa"] for t in by[line]["tokens"] if t["surface"].lower() == word]
    # the rhymes of a stanza hold in the sound line, and look-alike words keep their own vowels
    assert say("ctcl.72.555", "see") == ["seː"] and say("ctcl.28.250", "leve") == ["lɛːv"]
    plain = yaml.safe_load((REPO / "texts/chaucer-clerks-tale/sense/weft-editorial.yaml").read_text())
    ends = lambda e: [i.split(".", 1)[1] for i in e["lines"]]
    assert plain["translation"] == "weft-editorial" and {ends(e)[0] for e in plain["spans"]} >= {"161.1177", "167.1"}


def test_chaucer_friars_tale_checks():
    """The Friar's Prologue and Tale pass their check, whole, and the line left out in 1912 has a plain translation."""
    r = check.run(REPO, "chaucer-friars-tale")
    assert r["ok"], r["problems"]
    data = yaml.safe_load((REPO / "texts/chaucer-friars-tale/gen/sections.yaml").read_text())
    lines = data["lines"]
    assert len(lines) == 400 and sum(len(l["tokens"]) for l in lines) == 3137
    assert [int(l["id"].split(".")[2]) for l in lines] == list(range(1265, 1665))
    assert [lines[i]["id"] for i in (0, 34, -1)] == ["ct.frp.1265", "ct.frt.1299", "ct.frt.1664"]
    assert all(l.get("metre") for l in lines)
    by = {l["id"].split(".")[2]: l for l in lines}
    # the printed readings, where the transcription has shall and them
    assert "thou shalt see" in by["1558"]["text"] and "though thou" in by["1611"]["text"]
    say = lambda line, word: [t["sound"]["london-1390"]["ipa"] for t in by[line]["tokens"] if t["surface"].lower() == word]
    # to see and here have the close vowel; dede is "dead" at 1508
    assert say("1414", "see") == ["seː"] and say("1567", "heer") == ["heːr"] and say("1508", "dede") == ["ˈdɛː.də"]
    plain = yaml.safe_load((REPO / "texts/chaucer-friars-tale/sense/weft-editorial.yaml").read_text())
    assert plain["translation"] == "weft-editorial"
    assert any(s["lines"][0].endswith(".1441") for s in plain["spans"])


def test_chaucer_summoners_tale_checks():
    """The Summoner's Prologue and Tale pass their check, whole, and the passages cut in 1912 have a plain translation."""
    r = check.run(REPO, "chaucer-summoners-tale")
    assert r["ok"], r["problems"]
    data = yaml.safe_load((REPO / "texts/chaucer-summoners-tale/gen/sections.yaml").read_text())
    lines = data["lines"]
    assert len(lines) == 630 and sum(len(l["tokens"]) for l in lines) == 4939
    assert [int(l["id"].split(".")[2]) for l in lines] == list(range(1665, 2295))
    assert [lines[i]["id"] for i in (0, 44, -1)] == ["ct.sup.1665", "ct.sut.1709", "ct.sut.2294"]
    assert all(l.get("metre") for l in lines)
    by = {l["id"].split(".")[2]: l for l in lines}
    # the printed readings, where the transcription has shall and faithfully
    for n, word in (("2090", "shalt"), ("2203", "feithfully"), ("2251", "shalt")):
        assert word in by[n]["text"].replace(".", " ").split(), n
    say = lambda line, word: [t["sound"]["london-1390"]["ipa"] for t in by[line]["tokens"] if t["surface"].lower() == word]
    # sone is "soon" at 1853 and "son" at 1996; "their" at 1939 is the air
    assert say("1853", "sone") == ["soːn"] and say("1996", "sone") == ["sun"] and say("1939", "their") == ["ðair"]
    plain = yaml.safe_load((REPO / "texts/chaucer-summoners-tale/sense/weft-editorial.yaml").read_text())
    assert plain["translation"] == "weft-editorial"
    ends = lambda e: [int(i.split(".")[2]) for i in e["lines"]]
    covered = {n for e in plain["spans"] for n in range(ends(e)[0], ends(e)[-1] + 1)}
    assert set(range(2124, 2156)) | set(range(2243, 2295)) | {1690, 1694, 2226, 2233} <= covered


def test_greek_scan_line_other_measures():
    """The declared measures beside the hexameter: pentameter, Sapphic line, adonic, and their failures."""
    from weft import greek
    q = {"καλὸν": "κᾱλὸν"}
    scan = lambda s, m, q=None: greek.scan_line(s.split(), m, q)
    assert scan("ἄνδρ᾽ ἀγαθὸν περὶ ᾗ πατρίδι μαρνάμενον·", "pentameter")[0] == "—◡◡|—◡◡|—‖—◡◡|—◡◡|×"
    assert scan("τεθνάμεναι γὰρ καλὸν ἐνὶ προμάχοισι πεσόντα", "hexameter", q)[0].endswith("|—×")
    # the same weights with no word end at the middle are not a pentameter
    assert scan("ἄνδρα γὰρ εὐδοκίμοισι περίδρομον ἔμμεναι", "pentameter")[1][0][0] == "metre-no-fit"
    assert scan("καὶ γὰρ αἰ φεύγει, ταχέως διώξει,", "sapphic") == ("—◡—×—◡◡—◡—×", [])
    assert scan("κωὐκ ἐθέλοισα.", "adonic") == ("—◡◡—×", [])
    assert scan("κωὐκ ἐθέλοισα.", "sapphic")[1][0][0] == "metre-no-fit"
    assert scan("κωὐκ ἐθέλοισα.", "glyconic") == (None, [("metre-unknown", "glyconic")])
    assert len(greek.scan_line(["α"], "glyconic", detail=True)) == 3
    # a word divided over the verse end: the first line's template and the remainder
    assert greek.metre_templates("sapphic+2")[0][1].endswith("‖—◡") and greek.metre_templates("adonic-2")[0][1] == "◡—×"
    # digamma is a consonant in every scheme
    assert all(greek.phonemize("ϝέσπερε", s)["ipa"].startswith(("w", "ˈw")) for s in ("restored", "erasmian"))


def test_sappho_and_tyrtaeus():
    """Both lyric works pass their checks; line counts, a known line of each, and the declared meter hold."""
    def work(w):
        r = check.run(REPO, w)
        assert r["ok"], r["problems"]
        return {l["id"]: l for l in yaml.safe_load((REPO / "texts" / w / "gen/sections.yaml").read_text())["lines"]}
    sap, tyr = work("sappho-poems"), work("tyrtaeus-elegies")
    assert len(sap) == 135 and len(tyr) == 143
    assert sap["sap.1.1"]["text"] == "Ποικιλόθρον', ἀθάνατ' Ἀφρόδιτα," and sap["sap.1.1"]["metre"] == "—◡—×—◡◡—◡—×"
    assert sap["sap.1.4"]["metre"] == "—◡◡—×"
    assert "metre" not in sap["sap.95.2"] and "metre" not in sap["sap.52.1"]     # no measure declared, no row
    assert len([l for l in sap if l.startswith("sap.91.")]) == 8                 # four lines and four refrains
    assert tyr["tyrt.10.1"]["text"].startswith("Τεθνάμεναι γὰρ καλὸν")
    assert all(l.get("metre") for l in tyr.values())
    assert sum("‖" in l["metre"] for l in tyr.values()) == 72                    # the pentameters
    assert tyr["tyrt.10.31"]["text"].split()[1:] == tyr["tyrt.11.21"]["text"].split()[1:]   # the repeated couplet


def test_sulpicia_elegies():
    """All six elegies: line and word counts, a known line, and a meter row on every line, hexameter and
    pentameter by turns. A hexameter does not pass as a pentameter."""
    r = check.run(REPO, "sulpicia-elegies")
    assert r["ok"], r["problems"]
    lines = yaml.safe_load((REPO / "texts/sulpicia-elegies/gen/sections.yaml").read_text())["lines"]
    by = {l["id"]: l for l in lines}
    assert len(lines) == 40 and sum(len(l["tokens"]) for l in lines) == 256
    assert by["sulp.16.4"]["text"] == "scortum quam Servi filia Sulpicia:"
    assert by["sulp.16.4"]["metre"] == "——|——|—‖—◡◡|—◡◡|×"
    assert all(("‖" in l["metre"]) == (int(l["id"].split(".")[2]) % 2 == 0) for l in lines)
    # the perfect vēnit (13.1) and the present venit (15.4) share a spelling; the meter needs both lengths
    assert by["sulp.13.1"]["metre"].startswith("——|—◡◡") and by["sulp.15.4"]["metre"].endswith("—◡◡|—◡◡|×")
    Q = {"arma": "arma", "gravi": "gravī", "numero": "numerō", "violentaque": "violenta+que", "bella": "bella", "parabam": "parābam"}
    assert latin.scan_line("arma gravi numero violentaque bella parabam".split(), "hexameter", Q)[0] == "—◡◡|—◡◡|—◡◡|—◡◡|—◡◡|—×"
    assert latin.scan_line("arma gravi numero violentaque bella parabam".split(), "pentameter", Q)[0] is None
    assert latin.scan_line(["arma"], "galliambic", Q) == (None, [("metre-unknown", "galliambic")])


def test_catullus_poems():
    """Twenty-five poems in four kinds of verse: counts, known lines, the lost line of 51, the words that run
    over a verse end in 11, and no line passing in a measure that is not its own."""
    r = check.run(REPO, "catullus-poems")
    assert r["ok"], r["problems"]
    lines = yaml.safe_load((REPO / "texts/catullus-poems/gen/sections.yaml").read_text())["lines"]
    by = {l["id"]: l for l in lines}
    assert len(lines) == 324 and sum(len(l["tokens"]) for l in lines) == 1748                 # one is the gap of 51.8
    assert by["cat.85.1"]["text"] == "Odi et amo. quare id faciam fortasse requiris."
    assert [l["id"] for l in lines if not l.get("metre")] == ["cat.51.8"]
    assert by["cat.5.1"]["metre"] == "———◡◡—◡—◡—×" and by["cat.8.1"]["metre"] == "◡—◡—|◡—◡—|◡——×"
    assert by["cat.2.13"]["metre"].endswith("—◡◡—◡—◡—×")                        # soluit, three syllables
    assert by["cat.11.11"]["text"].endswith("ultimosque") and by["cat.11.12"]["text"] == "Britannos,"
    Q = yaml.safe_load((REPO / "pipeline/weft/data/lat_quantities_catullus.yaml").read_text())
    # fits as it stands, with no licence: in its own measure and in no other
    scan = lambda text, kind: latin.scan_line(text.split(), kind, Q)[0] is not None and not latin.scan_line(text.split(), kind, Q)[1]
    # a word that lost a final -e keeps its stress; cuius has a double j, and hoc before a vowel is heavy
    assert latin.phonemize("illuc", "classical", Q)["ipa"] == "ɪl.ˈluːk" and latin.phonemize("cuius", "classical", Q)["ipa"] == "ˈkʊj.jʊs"
    assert by["cat.31.11"]["metre"].startswith("——◡—|")
    kiss, miser, sapph = "vivamus, mea Lesbia, atque amemus,", "miser Catulle, desinas ineptire", "Furi et Aureli, comites Catulli,"
    assert scan(kiss, "hendecasyllabic") and scan(miser, "choliambic") and scan(sapph, "sapphic")
    assert not any(scan(t, k) for t, k in ((kiss, "choliambic"), (kiss, "sapphic"), (miser, "hendecasyllabic"),
                                           (sapph, "hendecasyllabic"), (sapph, "sapphic~"), (kiss, "hexameter")))


def test_herodotus_thermopylae():
    """Book 7.101-105 and 201-233: line count, the epitaph, meter on the verse only, and Ionic without h."""
    r = check.run(REPO, "herodotus-thermopylae")
    assert r["ok"], r["problems"]
    lines = yaml.safe_load((REPO / "texts/herodotus-thermopylae/gen/sections.yaml").read_text())["lines"]
    by = {l["id"]: l for l in lines}
    assert len(lines) == 420 and sum(len(l["tokens"]) for l in lines) == 3987
    assert by["hdt.7.228.7"]["text"].startswith("ὦ ξεῖνʼ, ἀγγέλλειν Λακεδαιμονίοις")
    metred = [l["id"] for l in lines if l.get("metre")]
    assert len(metred) == 14 and {i.split(".")[2] for i in metred} == {"220", "228"}
    assert "hdt.7.220.13" not in metred                                          # does not scan as printed
    sounds = [t["sound"] for l in lines for t in l["tokens"]]
    assert not any("h" in s["restored"]["ipa"] for s in sounds) and any("h" in s["erasmian"]["ipa"] for s in sounds)


def test_plato_apology():
    """The whole Apology: line count, Stephanus marks from 17a to 42a, and the speakers with Meletus."""
    r = check.run(REPO, "plato-apology")
    assert r["ok"], r["problems"]
    lines = yaml.safe_load((REPO / "texts/plato-apology/gen/sections.yaml").read_text())["lines"]
    by = {l["id"]: l for l in lines}
    assert len(lines) == 842 and sum(len(l["tokens"]) for l in lines) == 8744
    assert "ὁ δὲ ἀνεξέταστος βίος οὐ βιωτὸς ἀνθρώπῳ" in " ".join(l["text"] for l in lines)
    refs = [x for l in lines if l.get("ref") for x in l["ref"].split()]        # one line holds both 35e and 36a
    assert refs == [f"{n}{c}" for n in range(17, 42) for c in "abcde" if f"{n}{c}" != "17e"] + ["42a"]
    assert {l["speaker"] for l in lines if l.get("speaker")} == {"Socrates", "Meletus"}
    judges = [l["id"].split(".")[1] for l in lines if "ἄνδρες δικασταί" in l["text"]]
    assert judges == ["26b", "39e", "40c", "40c", "41c"]                         # Meletus once, Socrates only at the end


def test_thucydides_history():
    """2.34-46 and 5.84-116: line count, the printed section numbers, and the speakers of the Melian Dialogue."""
    r = check.run(REPO, "thucydides-history")
    assert r["ok"], r["problems"]
    lines = yaml.safe_load((REPO / "texts/thucydides-history/gen/sections.yaml").read_text())["lines"]
    by = {l["id"]: l for l in lines}
    assert len(lines) == 531 and sum(len(l["tokens"]) for l in lines) == 4227
    assert by["thuc.5.89.9"]["text"] == "δυνατὰ δὲ οἱ προύχοντες πράσσουσι"
    refs = [x for l in lines if l.get("ref") for x in l["ref"].split()]
    assert len(refs) == len(set(refs)) and {"2.37.1", "2.46.2", "5.89", "5.116.4"} <= set(refs)
    chapters = [f"2.{n}" for n in range(34, 47)] + [f"5.{n}" for n in range(84, 117)]
    assert list(dict.fromkeys(l["id"][5:].rsplit(".", 1)[0] for l in lines)) == chapters
    spoken = {l["id"].split(".")[2] for l in lines if l.get("speaker")}
    assert spoken == {str(n) for n in range(87, 112)}                            # named only where the print names them
    assert {l["speaker"] for l in lines if l.get("speaker")} == {"Athenians", "Melians"}


def test_psilosis_drops_h_in_the_restored_reading_only():
    ipa = lambda w, scheme, **k: greek.phonemize(w, scheme, **k)["ipa"]
    assert ipa("ὁδός", "restored").startswith("h") and not ipa("ὁδός", "restored", psilosis=True).startswith("h")
    assert ipa("ὁδός", "erasmian", psilosis=True) == ipa("ὁδός", "erasmian")
    assert ipa("ῥήμασι", "restored", psilosis=True) == ipa("ῥήμασι", "restored")


def test_trimeter_scanner():
    """Sophocles' spoken verse: one line for each thing the iambic trimeter scanner has to know. A place is
    marked by its syllable, × only where the spelling leaves an anceps open (and at the line's end)."""
    table = dict(Q)
    table.update(yaml.safe_load((REPO / "pipeline/weft/data/grc_quantities_ajax.yaml").read_text()))
    scan = lambda s: greek.scan_trimeter(s.split(), table)
    for text, want, flags in [
        ("πεῖράν τινʼ ἐχθρῶν ἁρπάσαι θηρώμενον·", "——◡—|——◡—|——◡×", []),
        ("ὦ Θάνατε Θάνατε, νῦν μʼ ἐπίσκεψαι μολών.", "—◡◡◡◡◡|◡—◡—|——◡×", ["metre-resolution"] * 2),
        ("Τελαμῶνι; πῶς με τλήσεταί ποτʼ εἰσιδεῖν", "◡◡—◡—|◡—◡—|◡—◡×", ["metre-anapaest-first-foot"]),
        ("τὸ μὴ οὐ πέτροισι πᾶς καταξανθεὶς θανεῖν·", "◡—◡—|×—◡—|——◡×", ["metre-synecphonesis"]),
        ("νῦν δʼ εἰμὶ δούλη· θεοῖς γὰρ ὧδʼ ἔδοξέ που", "——◡—|——◡—|◡—◡×", ["metre-synizesis-assumed"]),
        # an anapaest past the first foot is allowed to a name only: Λᾱομέδοντος
        ("βασίλεια, Λαομέδοντος· ἔκκριτον δέ νιν", "◡◡—◡—|◡◡—◡—|×—◡×", ["metre-anapaest-first-foot", "metre-anapaest-name"]),
        # a short final vowel may count as long before ῥ-, and μή runs into εἰ- (Antigone 318, 33)
        ("τί δὲ ῥυθμίζεις τὴν ἐμὴν λύπην ὅπου;", "×—◡—|——◡—|×—◡×", []),
        ("καὶ δεῦρο νεῖσθαι ταῦτα τοῖσι μὴ εἰδόσιν", "——◡—|——◡—|×—◡×", ["metre-synecphonesis"]),
    ]:
        metre, fl = scan(text)
        assert (metre, sorted(c for c, _ in fl)) == (want, sorted(flags)), text
    assert scan("βασίλεια, λαομέδοντος· ἔκκριτον δέ νιν")[0] is None                # the same without its capital
    # a verse shared by two speakers is scanned whole and divided where the second voice begins
    a, b = "εὔφημα φώνει.".split(), "πόλλʼ ἄγαν ἤδη θροεῖς.".split()
    metre, _, starts = greek.scan_trimeter(a + b, table, detail=True)
    first, second = greek.split_trimeter(metre, starts, len(a))
    assert first + second == metre and first == "——◡—|—"


def test_tei_drama_reader(tmp_path):
    """edition.format tei-drama: parts, speakers, delivery, a lettered half-line and a bracketed verse."""
    x = tmp_path / "play.xml"
    x.write_text("""<TEI xmlns="http://www.tei-c.org/ns/1.0"><text><body><div type="edition">
      <div subtype="episode"><sp><speaker>Αἴας</speaker><l n="1">εὔφημα φώνει.</l></sp>
        <sp><speaker>Τέκμησσα</speaker><l n="1b">πόλλʼ ἄγαν.</l><l n="2"><del>καὶ ταῦτα</del></l></sp></div>
      <div subtype="anapests"><sp><speaker>Χορός</speaker><l n="3">Τελαμώνιε παῖ</l></sp></div>
      <div subtype="strophe"><sp><speaker>Χορός</speaker><l n="4">ὦ κλεινὰ</l></sp>
        <sp><speaker>Κῆρυξ</speaker><l n="5">τί φῄς;</l><l n="5">τί φῄς;</l></sp></div>
      </div></body></text></TEI>""", encoding="utf-8")
    spec = {"parts": [{"id": "a", "first": 1, "title": "A"}, {"id": "b", "first": 3, "title": "B"}, {"id": "c", "first": 9, "title": "C"}],
            "speakers": {"Αἴας": "Ajax", "Τέκμησσα": "Tecmessa", "Χορός": "Chorus"}}
    lines, meta, probs = draft.drama_lines(x, spec)
    assert [n for n, _ in lines] == ["1", "1b", "2", "3", "4", "5"] and dict(lines)["2"] == "[καὶ ταῦτα]"
    assert [meta[n]["delivery"] for n, _ in lines] == ["spoken"] * 3 + ["chanted"] + ["lyric"] * 2
    assert [meta[n].get("speaker") for n, _ in lines] == ["Ajax", "Tecmessa", None, "Chorus", "Chorus", "Κῆρυξ"]
    assert [meta[n]["stanza"] for n, _ in lines] == ["a", "a", "a", "b", "b", "b"] and meta["2"]["bracketed"]
    assert meta["5"].get("other_voice") and not meta["4"].get("other_voice")
    assert probs == ["speaker-unnamed:Κῆρυξ", "line-number-missing-or-repeated:5", "part-start-not-a-line:9"]
    # stated delivery, a correction from the printed page, and a transcriber's note inside a verse
    x.write_text(x.read_text().replace("πόλλʼ ἄγαν.", "πόλλʼ<note>sic</note>ἄγαν."), encoding="utf-8")
    spec["delivery"] = [{"first": 4, "as": "spoken"}, {"first": 5, "last": 8, "as": "lyric"}]
    spec["corrections"] = [{"at": "4", "file": "κλεινὰ", "print": "κλεινὴ", "page": 1}, {"at": "3", "file": "ὦ", "print": "ἦ", "page": 1},
                           {"at": "7", "file": "ὦ", "print": "ἦ", "page": 1}]
    lines, meta, probs = draft.drama_lines(x, spec)
    assert dict(lines)["1b"] == "πόλλʼ ἄγαν." and dict(lines)["4"] == "ὦ κλεινὴ" and meta["4"]["delivery"] == "spoken"
    assert {"edition-correction-not-found:3 ὦ", "edition-correction-not-a-line:7", "delivery-not-a-run-of-lines:5-8 lyric"} <= set(probs)


def test_sophocles_ajax():
    """The Ajax whole: every line under its standard number, speakers, delivery, and a scan for the spoken
    verses that keeps Porson's law (no word break after a long ninth place) from end to end."""
    work = REPO / "texts/sophocles-ajax"
    r = check.run(REPO, "sophocles-ajax")
    assert r["ok"], r["problems"]
    if sources_present(work):
        before = (work / "gen/lines.yaml").read_text()
        report = draft.run(work)
        assert (work / "gen/lines.yaml").read_text() == before, "draft output changed: review the diff, then commit the new gen"
        assert not report["failures"], report["samples"]
    lines = {l["id"]: l for l in yaml.safe_load((work / "gen/lines.yaml").read_text())["lines"]}
    assert len(lines) == 1376 and sum(len(l["tokens"]) for l in lines.values()) == 7915
    assert lines["aj.1"]["text"] == "ἀεὶ μέν, ὦ παῖ Λαρτίου, δέδορκά σε" and lines["aj.1"]["speaker"] == "Athena"
    assert "aj.1420" in lines and lines["aj.591b"]["speaker"] == "Ajax"
    assert (lines["aj.591"]["metre"] + lines["aj.591b"]["metre"]).count("|") == 2       # one verse, two speakers
    assert lines["aj.134"]["delivery"] == "chanted" and lines["aj.596"]["delivery"] == "lyric"
    assert not any(l.get("metre") for l in lines.values() if l["delivery"] != "spoken")
    assert len({l["stanza"] for l in lines.values()}) == 11
    table = dict(Q)
    table.update(yaml.safe_load((REPO / "pipeline/weft/data/grc_quantities_ajax.yaml").read_text()))
    scanned = 0
    for l in lines.values():
        if l["delivery"] == "spoken" and (l.get("metre") or "").count("|") == 2:
            metre, _, st = greek.scan_trimeter(l["text"].split(), table, detail=True)
            # the draft also knows the lengths LSJ gives by lemma: they turn an unknown × into —, and nothing else
            assert len(metre) == len(l["metre"]) and all(a == b or (a, b) == ("×", "—") for a, b in zip(metre, l["metre"])), l["text"]
            assert not (metre.split("|")[2][0] == "—" and st[8] != st[9] and st[7] == st[8]), l["text"]
            scanned += 1
    assert scanned == 1004


def test_sophocles_philoctetes():
    """The Philoctetes whole: every printed line, the verses shared by up to four speakers scanned as one verse, the
    cries kept, the tetrameters before the god appears, and no spoken verse without a scan but the declared ones."""
    work = REPO / "texts/sophocles-philoctetes"
    r = check.run(REPO, "sophocles-philoctetes")
    assert r["ok"], r["problems"]
    if sources_present(work):
        before = (work / "gen/lines.yaml").read_text()
        report = draft.run(work)
        assert (work / "gen/lines.yaml").read_text() == before, "draft output changed: review the diff, then commit the new gen"
        assert not report["failures"], report["samples"]
    lines = {l["id"][5:]: l for l in yaml.safe_load((work / "gen/lines.yaml").read_text())["lines"]}
    assert len(lines) == 1474 and sum(len(l["tokens"]) for l in lines.values()) == 8830
    assert lines["1"]["text"] == "ἀκτὴ μὲν ἥδε τῆς περιρρύτου χθονὸς" and lines["1"]["speaker"] == "Odysseus"
    assert lines["746"]["text"].startswith("ἀπαππαπαῖ") and lines["746"]["metre"].count("|") == 2       # a cry, and a whole verse
    shared = [lines[n]["metre"] for n in ("753", "753a", "753b", "753c")]
    assert all(shared) and "".join(shared).count("|") == 2
    assert "".join(lines[n]["metre"] for n in ("1402", "1402a")).count("|") == 3                          # a tetrameter
    assert lines["1408"]["speaker"] == "Heracles" and lines["1418"]["delivery"] == "spoken"
    assert not any(l.get("metre") for l in lines.values() if l["delivery"] != "spoken")
    bare = {n for n, l in lines.items() if l["delivery"] == "spoken" and not l.get("metre")}
    assert bare == {"219", "732", "735a", "736", "739", "750", "759", "759a", "785", "787", "790", "795a", "804", "1018a"}


def test_sophocles_antigone():
    """The Antigone whole: every line under its standard number, the printed page's readings where the file departs
    from it, sung stanzas told from spoken verse in the last scene, and a scan that keeps Porson's law."""
    work = REPO / "texts/sophocles-antigone"
    r = check.run(REPO, "sophocles-antigone")
    assert r["ok"], r["problems"]
    if sources_present(work):
        before = (work / "gen/lines.yaml").read_text()
        report = draft.run(work)
        assert (work / "gen/lines.yaml").read_text() == before, "draft output changed: review the diff, then commit the new gen"
        assert not report["failures"], report["samples"]
    lines = {l["id"]: l for l in yaml.safe_load((work / "gen/lines.yaml").read_text())["lines"]}
    assert len(lines) == 1257 and sum(len(l["tokens"]) for l in lines.values()) == 7360
    assert lines["ant.1"]["text"].startswith("ὦ κοινὸν αὐτάδελφον") and lines["ant.1"]["speaker"] == "Antigone"
    assert "ant.1353" in lines and len({l["stanza"] for l in lines.values()}) == 14
    assert lines["ant.572"]["speaker"] == "Antigone"                             # Ismene in the manuscripts
    assert "ἀντιπάλου" in lines["ant.125"]["text"] and "κοπὶς" in lines["ant.602"]["text"]      # as Storr prints
    assert [lines[f"ant.{n}"]["delivery"] for n in (100, 162, 333, 531, 876, 1271, 1301, 1353)] == \
        ["lyric", "spoken", "lyric", "spoken", "lyric", "lyric", "spoken", "chanted"]
    assert not any(l.get("metre") for l in lines.values() if l["delivery"] != "spoken")
    table = dict(Q)
    table.update(yaml.safe_load((REPO / "pipeline/weft/data/grc_quantities_antigone.yaml").read_text()))
    scanned = 0
    for l in lines.values():
        if l["delivery"] == "spoken" and l.get("metre"):
            metre, _, st = greek.scan_trimeter(l["text"].split(), table, detail=True)
            # the draft also knows the lengths LSJ gives by lemma: they turn an unknown × into —, and nothing else
            assert len(metre) == len(l["metre"]) and all(a == b or (a, b) == ("×", "—") for a, b in zip(metre, l["metre"])), l["text"]
            assert not (metre.split("|")[2][0] == "—" and st[8] != st[9] and st[7] == st[8]), l["text"]
            scanned += 1
    assert scanned == 912                                                        # all but the two cries, 323 and 1048


def test_iliad_books_one_six_nine_sixteen_eighteen_twenty_two_and_twenty_four():
    """The Iliad holds seven whole books, each on its own page: book 1 as it was, and books 6 (529 lines), 9 (709),
    16 (867), 18 (617), 22 (515) and 24 (804) with every word glossed, their translations in files of their own, and the lines the scanner leaves open settled."""


def test_trochaic_tetrameter_and_an_editors_marks(tmp_path):
    """The longer spoken line of early tragedy, and the marks of a damaged text: daggers, a supplement, a lost line, a
    word divided at the line end, a speaker named once, and a run of lines in the other measure."""
    table = dict(Q)
    table.update(yaml.safe_load((REPO / "pipeline/weft/data/grc_quantities_persians.yaml").read_text()))
    scan = lambda s: greek.scan_tetrameter(s.split(), table)
    assert scan("ὦ βαθυζώνων ἄνασσα Περσίδων ὑπερτάτη,") == ("—◡——|—◡—×|—◡—×|—◡×", [])
    metre, flags = scan("πότερα γὰρ τοξουλκὸς αἰχμὴ διὰ χεροῖν αὐτοῖς πρέπει;")
    assert metre == "◡◡◡——|—◡——|◡◡◡——|—◡×" and [c for c, _ in flags] == ["metre-resolution"] * 2
    assert scan("ὦ τέκνον, τίς ἐστʼ ἐκεῖνος")[0] is None and greek.scan_trimeter("ὦ βαθυζώνων ἄνασσα Περσίδων ὑπερτάτη,".split(), table)[0] is None
    x = tmp_path / "play.xml"
    x.write_text("""<TEI xmlns="http://www.tei-c.org/ns/1.0"><text><body><div type="edition">
      <div subtype="episode"><sp><speaker>Χορός</speaker><l n="1">ὦ <add>γὰρ</add> βαθυζώνων</l><l n="2">ἄνασσα</l></sp></div>
      <div subtype="strophe"><sp><speaker>Χορός</speaker><l n="3">†τί τάδε†</l><l n="4"><gap/></l><l n="5">ἀν-</l>
        <l n="6">τίπορον ἁρμόσας</l></sp></div></div></body></text></TEI>""", encoding="utf-8")
    spec = {"parts": [{"id": "a", "first": 1, "title": "A"}], "speakers": {"Χορός": "Chorus"}, "show_supplied": True, "speaker_once": True,
            "metres": [{"first": 2, "as": "tetrameter"}, {"first": 9, "as": "tetrameter"}]}
    lines, meta, probs = draft.drama_lines(x, spec)
    assert lines == [("1", "ὦ ⟨γὰρ⟩ βαθυζώνων"), ("2", "ἄνασσα"), ("3", "†τί τάδε†"), ("4", "…"), ("5", "ἀντίπορον"), ("6", "ἁρμόσας")]
    assert [n for n, r in meta.items() if r.get("speaker")] == ["1"] and meta["2"]["measure"] == "tetrameter" and meta["4"]["gap"]
    assert probs == ["metre-not-a-run-of-lines:9-9 tetrameter"]


def test_aeschylus_persians():
    """The Persians whole: every line under its standard number, the Queen and Darius in tetrameters, speech in
    trimeters, no meter row on a song, and the marks of the damaged places kept."""
    work = REPO / "texts/aeschylus-persians"
    r = check.run(REPO, "aeschylus-persians")
    assert r["ok"], r["problems"]
    if sources_present(work):
        before = (work / "gen/lines.yaml").read_text()
        report = draft.run(work)
        assert (work / "gen/lines.yaml").read_text() == before, "draft output changed: review the diff, then commit the new gen"
        assert not report["failures"], report["samples"]
    lines = {l["id"]: l for l in yaml.safe_load((work / "gen/lines.yaml").read_text())["lines"]}
    assert len(lines) == 1065 and sum(len(l["tokens"]) for l in lines.values()) == 5192
    assert lines["pers.1"]["speaker"] == "Chorus" and lines["pers.155"]["metre"] == "—◡——|—◡—×|—◡—×|—◡×"
    assert "pers.1076" in lines and len({l["stanza"] for l in lines.values()}) == 8
    assert lines["pers.981b"]["gap"] and lines["pers.675"]["text"].startswith("†") and lines["pers.676"]["text"].endswith("†")
    assert list(lines).index("pers.1012") == list(lines).index("pers.1011") - 1          # as Smyth prints them
    spoken = [l for l in lines.values() if l["delivery"] == "spoken"]
    assert not any(l.get("metre") for l in lines.values() if l["delivery"] != "spoken")
    assert [sum(l["metre"].count("|") == n for l in spoken) for n in (2, 3)] == [429, 114] and len(spoken) == 543


def test_iliad_books_one_six_nine_sixteen_twenty_two_and_twenty_four():
    """The Iliad holds six whole books, each on its own page: book 1 as it was, and books 6 (529 lines), 9 (709),
    16 (867), 22 (515) and 24 (804) with every word glossed, their translations in files of their own, and the lines the scanner leaves open settled."""
    from weft.build import assemble, pages_of
    wd = REPO / "texts" / "homer-iliad"
    m = yaml.safe_load((wd / "manifest.yaml").read_text())
    assert m["pilot"]["book"] == 1
    assert m["pilot"]["also"] == [{"book": 2, "first": 1, "last": 877}, {"book": 3, "first": 1, "last": 461}, {"book": 4, "first": 1, "last": 544},
                                  {"book": 5, "first": 1, "last": 909},
                                  {"book": 6, "first": 1, "last": 529}, {"book": 7, "first": 1, "last": 482}, {"book": 8, "first": 1, "last": 565}, {"book": 9, "first": 1, "last": 713}, {"book": 10, "first": 1, "last": 579},
                                  {"book": 11, "first": 1, "last": 848}, {"book": 12, "first": 1, "last": 471}, {"book": 13, "first": 1, "last": 837}, {"book": 14, "first": 1, "last": 522},
                                  {"book": 15, "first": 1, "last": 746},
                                  {"book": 16, "first": 1, "last": 867}, {"book": 17, "first": 1, "last": 761}, {"book": 18, "first": 1, "last": 617},
                                  {"book": 19, "first": 1, "last": 424},
                                  {"book": 20, "first": 1, "last": 503}, {"book": 21, "first": 1, "last": 611},
                                  {"book": 22, "first": 1, "last": 515}, {"book": 23, "first": 1, "last": 897},
                                  {"book": 24, "first": 1, "last": 804}]
    r = check.run(REPO, "homer-iliad")
    assert r["ok"], r["problems"]
    b1 = yaml.safe_load((wd / "gen" / "book01.yaml").read_text())["lines"]
    b6 = yaml.safe_load((wd / "gen" / "book06.yaml").read_text())["lines"]
    assert len(b1) == 611 and b1[0]["text"] == "μῆνιν ἄειδε θεὰ Πηληϊάδεω Ἀχιλῆος"
    assert len(b6) == 529 and b6[145]["id"] == "il.6.146"
    assert b6[145]["text"] == "οἵη περ φύλλων γενεὴ τοίη δὲ καὶ ἀνδρῶν."       # as the generations of leaves
    b9 = yaml.safe_load((wd / "gen" / "book09.yaml").read_text())["lines"]
    nums = [int(l["id"].split(".")[2]) for l in b9]
    assert len(b9) == 709 and nums == [*range(1, 458), *range(462, 714)]    # the edition has no 9.458-461 (Plutarch quotes them)
    b16 = yaml.safe_load((wd / "gen" / "book16.yaml").read_text())["lines"]
    assert [l["id"] for l in b16] == [f"il.16.{n}" for n in range(1, 868)]
    assert b16[671]["text"] == "ὕπνῳ καὶ θανάτῳ διδυμάοσιν, οἵ ῥά μιν ὦκα"      # Sleep and Death, twins, carry Sarpedon home
    b18 = yaml.safe_load((wd / "gen" / "book18.yaml").read_text())["lines"]
    assert [l["id"] for l in b18] == [f"il.18.{n}" for n in range(1, 618)]
    assert b18[482]["text"] == "ἐν μὲν γαῖαν ἔτευξʼ, ἐν δʼ οὐρανόν, ἐν δὲ θάλασσαν,"      # the shield: earth, sky and sea
    b22 = yaml.safe_load((wd / "gen" / "book22.yaml").read_text())["lines"]
    assert [l["id"] for l in b22] == [f"il.22.{n}" for n in range(1, 516)]
    assert b22[360]["text"] == "ὣς ἄρα μιν εἰπόντα τέλος θανάτοιο κάλυψε,"      # the end of death covered him: Hector dies
    b24 = yaml.safe_load((wd / "gen" / "book24.yaml").read_text())["lines"]
    assert [l["id"] for l in b24] == [f"il.24.{n}" for n in range(1, 805)]
    assert b24[-1]["text"] == "ὣς οἵ γʼ ἀμφίεπον τάφον Ἕκτορος ἱπποδάμοιο."      # the last line of the poem
    data = assemble(wd)
    assert len(data["lines"]) == 1140 + 877 + 461 + 544 + 909 + 482 + 565 + 709 + 579 + 847 + 471 + 837 + 521 + 746 + 867 + 761 + 617 + 424 + 503 + 611 + 515 + 897 + 804
    assert r["tokens"] == 4519 + 6031 + 3249 + 3823 + 6441 + 3396 + 3755 + 4027 + 5093 + 4164 + 6020 + 3301 + 5904 + 3723 + 5328 + 6096 + 5425 + 4420 + 3047 + 3577 + 4426 + 3789 + 6352 + 5989
    by = {l["id"]: l for l in data["lines"]}
    for l in data["lines"]:                           # φάτο is the imperfect of φημί, as ἔφατʼ is, in every book
        for t in l["tokens"]:
            assert t["surface"] != "φάτο" or (t["lemma"], t["morph"]) == ("φημί", "v3siie---"), t["id"]
    # every word of books 2 to 24 has a gloss, a lemma and a whole tag; the treebank's split negatives are one word
    for l in data["lines"][611:]:
        for t in l["tokens"]:
            assert t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-", t["id"]
    t = by["il.6.383"]["tokens"][4]
    assert (t["surface"], t["lemma"], t["morph"]) == ("οὔτʼ", "οὔτε", "d--------")
    # the lines the scanner fits two ways (Ἰλίου, Ἰλίῳ with long first ι) carry the settled scansion
    assert by["il.6.96"]["metre"] == by["il.6.277"]["metre"] == "——|—◡◡|—◡◡|——|—◡◡|—×"
    assert by["il.9.413"]["text"] == "ὤλετο μέν μοι νόστος, ἀτὰρ κλέος ἄφθιτον ἔσται·"
    # ἐρέω is three syllables (9.103); ἢ οὐκ is said as one, and the scanner misses it (9.537)
    assert by["il.9.103"]["metre"] == by["il.9.314"]["metre"] == "—◡◡|—◡◡|——|—◡◡|—◡◡|—×"
    assert by["il.9.537"]["metre"] == "—◡◡|—◡◡|—◡◡|—◡◡|—◡◡|—×"
    # ἐάσομεν is four syllables and ἔασι three, each with a long α, and the scanner runs their εα together (16.60, 16.98)
    assert by["il.16.60"]["metre"] == "—◡◡|—◡◡|—◡◡|—◡◡|—◡◡|—×"
    assert by["il.16.98"]["metre"] == "—◡◡|——|—◡◡|—◡◡|—◡◡|—×"
    # the same future at 18.112 and 18.282; at 18.458 ἐμῷ and ὠκυμόρῳ share a syllable
    assert by["il.18.112"]["metre"] == by["il.18.458"]["metre"] == "—◡◡|—◡◡|—◡◡|—◡◡|—◡◡|—×"
    assert by["il.18.282"]["metre"] == "——|——|—◡◡|——|—◡◡|—×"
    # the treebank lacks seven words of 18.604-605; they are supplied, and the lines after them keep their own parses
    assert [t["lemma"] for t in by["il.18.604"]["tokens"]][-2:] == ["θεῖος", "ἀοιδός"]
    assert by["il.18.606"]["tokens"][0]["lemma"] == "μολπή"
    # the treebank has nothing for 22.297, "the gods have called me to death"; its nine words are supplied
    assert [t["lemma"] for t in by["il.22.297"]["tokens"]][6:] == ["θεός", "θάνατος", "καλέω"]
    # Ἴλιον has a long first ι (22.17); δινήεντος, with a long ι, ends the line in two spondees (22.148)
    assert by["il.22.17"]["metre"] == "—◡◡|——|——|—◡◡|—◡◡|—×"
    assert by["il.22.148"]["metre"] == "—◡◡|——|—◡◡|——|——|—×"
    # δαέρων, "of husband's brothers", is said as two syllables in Helen's lament (24.762, 24.769)
    assert by["il.24.762"]["metre"] == "—◡◡|——|——|—◡◡|—◡◡|—×"
    assert by["il.24.769"]["metre"] == "——|—◡◡|——|—◡◡|——|—×"
    # one page per book: a book is a section, read from the line id; book 1 keeps the work's address
    pages, fails = pages_of(m, data["lines"])
    assert not fails and [(p["label"], p["file"], p["sections"]) for p in pages] == [
        ("Book 1", "homer-iliad.html", ["1"]), ("Book 2", "homer-iliad-2.html", ["2"]), ("Book 3", "homer-iliad-3.html", ["3"]), ("Book 4", "homer-iliad-4.html", ["4"]), ("Book 5", "homer-iliad-5.html", ["5"]), ("Book 6", "homer-iliad-6.html", ["6"]), ("Book 7", "homer-iliad-7.html", ["7"]), ("Book 8", "homer-iliad-8.html", ["8"]),
        ("Book 9", "homer-iliad-9.html", ["9"]), ("Book 10", "homer-iliad-10.html", ["10"]), ("Book 11", "homer-iliad-11.html", ["11"]), ("Book 12", "homer-iliad-12.html", ["12"]), ("Book 13", "homer-iliad-13.html", ["13"]), ("Book 14", "homer-iliad-14.html", ["14"]), ("Book 15", "homer-iliad-15.html", ["15"]), ("Book 16", "homer-iliad-16.html", ["16"]),
        ("Book 17", "homer-iliad-17.html", ["17"]), ("Book 18", "homer-iliad-18.html", ["18"]), ("Book 19", "homer-iliad-19.html", ["19"]), ("Book 20", "homer-iliad-20.html", ["20"]),
        ("Book 21", "homer-iliad-21.html", ["21"]), ("Book 22", "homer-iliad-22.html", ["22"]),
        ("Book 23", "homer-iliad-23.html", ["23"]), ("Book 24", "homer-iliad-24.html", ["24"])]
    # a translation's spans lie in one file per book and are read as one alignment, in the order of the text
    assert sorted(s["tr"] for s in data["sense"]) == ["butler1898", "lang-leaf-myers1883"]
    for s in data["sense"]:
        firsts = [sp["lines"][0] for sp in s["spans"]]
        books = [f.split(".")[1] for f in firsts]
        assert firsts[0] == "il.1.1" and {f"il.{b}.1" for b in (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24)} <= set(firsts) and books == sorted(books, key=int)
        assert not any(a.split(".")[1] != b.split(".")[1] for a, b in (sp["lines"] for sp in s["spans"]))
        # both translations print the lines the edition leaves out; they stand under 9.457, the line before the gap
        gap = next(sp for sp in s["spans"] if sp["lines"][1] == "il.9.457")
        assert "to kill him" in gap["text"] or "to slay him" in gap["text"]
    # the file of the Lang translation lacks passages of book 16; they are put back from the printed page (16.306-351)
    lang = [sp for s in data["sense"] if s["tr"] == "lang-leaf-myers1883" for sp in s["spans"]]
    assert any(sp["lines"][0] == "il.16.306" and "man slew man" in sp["text"] for sp in lang)
    # and of book 18 (18.39-49, the names of the sea nymphs)
    assert any(sp["lines"][0] == "il.18.45" and "Galateia" in sp["text"] for sp in lang)
    for b in ("6", "9", "16", "18", "22", "24"):
        notes = [n for n in data["notes"] if n["attach"].startswith(f"il.{b}.")]
        assert len(notes) >= 50 and all(n["kind"] == "editorial" and n["status"] == "draft" for n in notes)
        assert not any("kirk" in n["id"] for n in notes)    # Kirk's and Hainsworth's commentaries are in copyright and were not used


def test_iliad_book_two():
    """Iliad 2, the lying dream, Thersites and the Catalogue of Ships: 877 lines on a page of its own, every word glossed,
    with the words that the files of the two translations lack put back from the printed books."""
    from weft.build import assemble
    data = assemble(REPO / "texts" / "homer-iliad")
    b2 = [l for l in data["lines"] if l["id"].startswith("il.2.")]
    assert [l["id"] for l in b2] == [f"il.2.{n}" for n in range(1, 878)]
    assert sum(len(l["tokens"]) for l in b2) == 6031
    assert b2[483]["text"] == "ἔσπετε νῦν μοι Μοῦσαι Ὀλύμπια δώματʼ ἔχουσαι·"      # the call to the Muses before the Catalogue
    for l in b2:
        assert l["metre"].count("|") == 5, l["id"]
        assert all(t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-" for t in l["tokens"]), l["id"]
    # ἔασιν is three syllables (2.125); Ἐνυαλίῳ ἀνδρειφόντῃ share one (2.651); πόλιος is two (2.811)
    assert b2[124]["metre"] == "——|——|—◡◡|—◡◡|—◡◡|—×" and b2[650]["metre"] == "—◡◡|—◡◡|—◡◡|—◡◡|——|—×"
    assert b2[810]["metre"] == "—◡◡|—◡◡|—◡◡|——|—◡◡|—×"
    # Nireus has a long first syllable each of the three times he is named, and never again (2.671-673)
    named = [(t["id"], t["sound"]["restored"]["ipa"]) for l in data["lines"] for t in l["tokens"] if t["lemma"] == "Νιρεύς"]
    assert [i for i, _ in named] == ["il.2.671.1", "il.2.672.1", "il.2.673.1"] and all(s.startswith("niː") for _, s in named)
    notes = [n for n in data["notes"] if n["attach"].startswith("il.2.")]
    assert len(notes) >= 80 and all(n["kind"] == "editorial" and n["status"] == "draft" and n["leans_on"] for n in notes)


def test_iliad_book_four():
    """Iliad 4, the arrow of Pandarus, Agamemnon's review and the first battle: 544 lines on a page of its own, every word glossed,
    with both translations as the printed books have them."""
    from weft.build import assemble
    data = assemble(REPO / "texts" / "homer-iliad")
    b4 = [l for l in data["lines"] if l["id"].startswith("il.4.")]
    assert [l["id"] for l in b4] == [f"il.4.{n}" for n in range(1, 545)]
    assert sum(len(l["tokens"]) for l in b4) == 3823
    assert b4[125]["text"] == "ὀξυβελὴς καθʼ ὅμιλον ἐπιπτέσθαι μενεαίνων."      # the arrow, eager to fly
    for l in b4:
        assert l["metre"].count("|") == 5, l["id"]
        assert all(t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-" for t in l["tokens"]), l["id"]
    by = {t["id"]: t for l in b4 for t in l["tokens"]}
    # Simoeisius is a name of his own, not the river; the Danaans are not Danae; Rout and Strife are persons (4.440)
    assert [by[i]["lemma"] for i in ("il.4.474.3", "il.4.477.4", "il.4.488.4", "il.4.427.4")] == ["Σιμοείσιος"] * 3 + ["Δαναοί"]
    assert [by[f"il.4.440.{n}"]["gloss"] for n in (1, 4, 6)] == ["Terror", "Rout", "Strife"]
    # one spelling, two lengths: ἰόν is an arrow with a long ι (4.94) and "going" with a short one (4.278)
    ipa = lambda i: by[i]["sound"]["restored"]["ipa"]
    assert "ː" in ipa("il.4.94.6").split(".")[0] and "ː" not in ipa("il.4.278.2")
    # misprints of the electronic texts mended from the printed books
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"] if sp["lines"][0].startswith("il.4.")) for s in data["sense"]}
    assert "Then Hera the ox-eyed queen" in text["lang-leaf-myers1883"] and "then gave ground while" in text["butler1898"]
    notes = [n for n in data["notes"] if n["attach"].startswith("il.4.")]
    assert len(notes) >= 55 and all(n["kind"] == "editorial" and n["status"] == "draft" and n["leans_on"] for n in notes)


def test_iliad_book_three():
    """Iliad 3, Helen on the wall and the duel of Paris and Menelaus: 461 lines on a page of its own, every word glossed,
    with both translations as the printed books have them."""
    from weft.build import assemble
    wd = REPO / "texts" / "homer-iliad"
    data = assemble(wd)
    b3 = [l for l in data["lines"] if l["id"].startswith("il.3.")]
    assert [l["id"] for l in b3] == [f"il.3.{n}" for n in range(1, 462)]
    assert sum(len(l["tokens"]) for l in b3) == 3249
    assert b3[243]["text"] == "ἐν Λακεδαίμονι αὖθι φίλῃ ἐν πατρίδι γαίῃ."      # Helen's brothers are already dead, at home
    for l in b3:
        assert l["metre"].count("|") == 5, l["id"]
        assert all(t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-" for t in l["tokens"]), l["id"]
    # ἵκανον has a long ι and a long α (3.145); ἔασι is three syllables, which the scanner misses (3.168, as at 16.98)
    assert b3[144]["metre"] == "—◡◡|——|—◡◡|——|—◡◡|—×"
    assert b3[167]["metre"] == "——|—◡◡|——|—◡◡|—◡◡|—×"
    # eleven words that the file of the Lang translation lacks are put back from the printed page (3.134-135)
    lang = next(s for s in data["sense"] if s["tr"] == "lang-leaf-myers1883")["spans"]
    assert any("they lean upon their shields" in sp["text"] for sp in lang if sp["lines"][0].startswith("il.3.13"))
    notes = [n for n in data["notes"] if n["attach"].startswith("il.3.")]
    assert len(notes) >= 40 and all(n["kind"] == "editorial" and n["status"] == "draft" and n["leans_on"] for n in notes)


def test_iliad_book_five():
    """Iliad 5, the day of Diomedes, who wounds two gods: 909 lines on a page of its own, every word glossed, with the
    slips in the files of the two translations mended from the printed books."""
    from weft.build import assemble
    data = assemble(REPO / "texts" / "homer-iliad")
    b5 = [l for l in data["lines"] if l["id"].startswith("il.5.")]
    assert [l["id"] for l in b5] == [f"il.5.{n}" for n in range(1, 910)]
    assert sum(len(l["tokens"]) for l in b5) == 6441
    assert b5[340]["text"] == "οὐ γὰρ σῖτον ἔδουσʼ, οὐ πίνουσʼ αἴθοπα οἶνον,"      # why the gods have no blood
    for l in b5:
        assert l["metre"].count("|") == 5, l["id"]
        assert all(t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-" for t in l["tokens"]), l["id"]
    # ἐάσετε is four syllables (5.465); ἦ οὐχ and ἦ εἰς are said as one (5.349, 5.466)
    assert b5[348]["metre"] == "—◡◡|—◡◡|—◡◡|—◡◡|—◡◡|—×" and b5[464]["metre"] == "—◡◡|——|—◡◡|—◡◡|—◡◡|—×"
    assert b5[465]["metre"] == "—◡◡|—◡◡|——|——|—◡◡|—×"
    # the last vowel of ἀντικρύ is short only at 5.130 and 5.819, and long in the other places of the book
    anti = {t["id"][5:].split(".")[0]: t["sound"]["restored"]["ipa"].endswith("ː") for l in b5 for t in l["tokens"] if t["lemma"] == "ἀντικρύ"}
    assert {k for k, long in anti.items() if not long} == {"130", "819"} and len(anti) == 6
    # a footnote that the file of the Lang translation prints inside the text is out, and a word it lacks is back
    lang = " ".join(sp["text"] for s in data["sense"] if s["tr"] == "lang-leaf-myers1883" for sp in s["spans"] if sp["lines"][0].startswith("il.5."))
    assert "best MS" not in lang and "daughter of great Kronos" in lang
    notes = [n for n in data["notes"] if n["attach"].startswith("il.5.")]
    assert len(notes) >= 80 and all(n["kind"] == "editorial" and n["status"] == "draft" and n["leans_on"] for n in notes)


def test_iliad_book_seven():
    """Iliad 7, the duel of Hector and Ajax, the truce for the dead and the wall: 482 lines on a page of its own, every word glossed,
    with both translations as the printed books have them."""
    from weft.build import assemble
    data = assemble(REPO / "texts" / "homer-iliad")
    b7 = [l for l in data["lines"] if l["id"].startswith("il.7.")]
    assert [l["id"] for l in b7] == [f"il.7.{n}" for n in range(1, 483)]
    assert sum(len(l["tokens"]) for l in b7) == 3396
    assert b7[90]["text"] == "ὥς ποτέ τις ἐρέει· τὸ δʼ ἐμὸν κλέος οὔ ποτʼ ὀλεῖται."      # Hector: my fame will never die
    for l in b7:
        assert l["metre"].count("|") == 5, l["id"]
        assert all(t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-" for t in l["tokens"]), l["id"]
    # Ἐνυαλίῳ ἀνδρειφόντῃ is said with one syllable for two (7.166); ἔασιν is three syllables (7.295)
    assert b7[165]["metre"] == "—◡◡|—◡◡|—◡◡|—◡◡|——|—×" and b7[294]["metre"] == "—◡◡|—◡◡|—◡◡|——|—◡◡|—×"
    by = {t["id"]: t for l in b7 for t in l["tokens"]}
    # the mace-man is Areithous, not Ares; Hyle, the town of the shield-maker, has a short first vowel here (7.221)
    assert {t["lemma"] for t in by.values() if t["surface"].startswith("Ἀρηϊθό") or t["surface"].startswith("Ἀρηΐθ")} == {"Ἀρηΐθοος"}
    assert "ː" not in by["il.7.221.4"]["sound"]["restored"]["ipa"].split(".")[0]
    # words the electronic text of the Lang translation lost are back, and its footnote is out; a slip in Butler's is mended
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"] if sp["lines"][0].startswith("il.7.")) for s in data["sense"]}
    assert "he of good intent made harangue to them" in text["lang-leaf-myers1883"] and "Reading" not in text["lang-leaf-myers1883"]
    assert "Sit down among your own people" in text["butler1898"] and "Eueneus" not in text["butler1898"]
    notes = [n for n in data["notes"] if n["attach"].startswith("il.7.")]
    assert len(notes) >= 45 and all(n["kind"] == "editorial" and n["status"] == "draft" and n["leans_on"] for n in notes)


def test_iliad_book_eight():
    """Iliad 8, the day Zeus lets the Trojans win: 565 lines on a page of its own, every word glossed, among them the four lines
    that no manuscript has and the treebank therefore does not parse."""
    from weft.build import assemble
    data = assemble(REPO / "texts" / "homer-iliad")
    b8 = [l for l in data["lines"] if l["id"].startswith("il.8.")]
    assert [l["id"] for l in b8] == [f"il.8.{n}" for n in range(1, 566)]
    assert sum(len(l["tokens"]) for l in b8) == 4027
    assert b8[554]["text"] == "ὡς δʼ ὅτʼ ἐν οὐρανῷ ἄστρα φαεινὴν ἀμφὶ σελήνην"      # the watch fires are like the stars
    for l in b8:
        assert l["metre"].count("|") == 5, l["id"]
        assert all(t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-" for t in l["tokens"]), l["id"]
    # the edition marks 548 and 550-552 as not Homer's, and only these: they stand in square brackets
    assert [l["id"] for l in data["lines"] if "[" in l["text"] or "]" in l["text"]] == ["il.8.548", "il.8.550", "il.8.552"]
    # lines 548 and 550-552 have parses of their own, and the lines after them keep theirs
    lem = {n: [t["lemma"] for t in b8[n - 1]["tokens"]] for n in (549, 551, 553)}
    assert lem[549][0] == "κνῖσα" and lem[551][-2] == "Ἴλιος" and lem[553][-1] == "γέφυρα"
    assert b8[263]["metre"] == "—◡◡|—◡◡|—◡◡|—◡◡|——|—×"      # Ἐνυαλίῳ ἀνδρειφόντῃ, as at 2.651 and 17.259
    # words of the printed Butler and of the printed Lang that their files lack or misspell
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"] if sp["lines"][0].startswith("il.8.")) for s in data["sense"]}
    assert "for the way in which she has mixed wine" in text["butler1898"] and "Hecktor" not in text["lang-leaf-myers1883"]
    notes = [n for n in data["notes"] if n["attach"].startswith("il.8.")]
    assert len(notes) >= 50 and all(n["kind"] == "editorial" and n["status"] == "draft" and n["leans_on"] for n in notes)
    assert any(n["attach"].startswith("il.8.548") for n in notes)


def test_iliad_book_ten():
    """Iliad 10, the night raid of Odysseus and Diomedes: 579 lines on a page of its own, every word glossed, with a note on the ancient
    doubt whether the book belongs to the poem, and both translations as the printed books have them."""
    from weft.build import assemble
    data = assemble(REPO / "texts" / "homer-iliad")
    b10 = [l for l in data["lines"] if l["id"].startswith("il.10.")]
    assert [l["id"] for l in b10] == [f"il.10.{n}" for n in range(1, 580)]
    assert sum(len(l["tokens"]) for l in b10) == 4164
    assert b10[223]["text"] == "σύν τε δύʼ ἐρχομένω καί τε πρὸ ὃ τοῦ ἐνόησεν"      # when two go together, one sees before the other
    for l in b10:
        assert l["metre"].count("|") == 5, l["id"]
        assert all(t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-" for t in l["tokens"]), l["id"]
    # ἔασι is three syllables (10.165); δὴ and οὕτως share one (10.385)
    assert b10[164]["metre"] == "—◡◡|—◡◡|—◡◡|—◡◡|—◡◡|—×" and b10[384]["metre"] == "——|—◡◡|—◡◡|—◡◡|—◡◡|—×"
    # words the two electronic texts lost are back
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"] if sp["lines"][0].startswith("il.10.")) for s in data["sense"]}
    assert "any way of saving the Achaeans" in text["butler1898"] and "But as now he awoke" in text["lang-leaf-myers1883"]
    notes = [n for n in data["notes"] if n["attach"].startswith("il.10.")]
    assert len(notes) >= 50 and all(n["kind"] == "editorial" and n["status"] == "draft" and n["leans_on"] for n in notes)
    doubt = next(n for n in notes if "Peisistratus" in n["text"] and n["attach"].startswith("il.10.1."))
    assert "scholia" in doubt["leans_on"]


def test_iliad_book_eleven():
    """Iliad 11, the day the best of the Greeks are wounded: 847 lines on a page of its own, every word glossed. The edition leaves out line
    543, which editors took from quotations and both translations print."""
    from weft.build import assemble
    data = assemble(REPO / "texts" / "homer-iliad")
    b11 = [l for l in data["lines"] if l["id"].startswith("il.11.")]
    assert [l["id"] for l in b11] == [f"il.11.{n}" for n in range(1, 849) if n != 543]
    assert sum(len(l["tokens"]) for l in b11) == 6020
    by = {l["id"]: l for l in b11}
    assert by["il.11.784"]["text"] == "αἰὲν ἀριστεύειν καὶ ὑπείροχον ἔμμεναι ἄλλων·"      # Peleus to Achilles: always be the best
    for l in b11:
        assert l["metre"].count("|") == 5, l["id"]
        assert all(t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-" for t in l["tokens"]), l["id"]
    # ἐσύλα has a long υ, which settles the third and fourth feet (11.110)
    assert by["il.11.110"]["metre"] == "—◡◡|—◡◡|—◡◡|——|—◡◡|—×"
    # the English of the line that is not there stands under the line before it
    for s in data["sense"]:
        gap = next(sp for sp in s["spans"] if sp["lines"][1] == "il.11.542")
        assert "better man than himself" in gap["text"]
    # a word missing from the file of Butler and a misprint in the file of Lang are mended from the printed books
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"] if sp["lines"][0].startswith("il.11.")) for s in data["sense"]}
    assert "when he gets into a field" in text["butler1898"]
    assert "maugre the Argives" in text["lang-leaf-myers1883"] and "Archives" not in text["lang-leaf-myers1883"]
    notes = [n for n in data["notes"] if n["attach"].startswith("il.11.")]
    assert len(notes) >= 70 and all(n["kind"] == "editorial" and n["status"] == "draft" and n["leans_on"] for n in notes)
    assert any(n["attach"].startswith("il.11.542") for n in notes)


def test_iliad_book_twelve():
    """Iliad 12, the battle at the wall: 471 lines on a page of its own, every word glossed. The lines that ancient critics rejected stand in the
    text, and a note at each place says so."""
    from weft.build import assemble
    data = assemble(REPO / "texts" / "homer-iliad")
    b12 = [l for l in data["lines"] if l["id"].startswith("il.12.")]
    assert [l["id"] for l in b12] == [f"il.12.{n}" for n in range(1, 472)]
    assert sum(len(l["tokens"]) for l in b12) == 3301
    by = {l["id"]: l for l in b12}
    assert by["il.12.243"]["text"] == "εἷς οἰωνὸς ἄριστος ἀμύνεσθαι περὶ πάτρης."      # Hector: one omen is best, to fight for one's country
    for l in b12:
        assert l["metre"].count("|") == 5, l["id"]
        assert all(t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-" for t in l["tokens"]), l["id"]
    # the herald's message is repeated line for line, and glossed alike (12.346-347 and 12.359-360)
    for a, b in ((346, 359), (347, 360), (349, 362), (350, 363)):
        assert [t["gloss"] for t in by[f"il.12.{a}"]["tokens"]] == [t["gloss"] for t in by[f"il.12.{b}"]["tokens"]]
    # words missing from the file of Butler, and one misread in the file of Lang, are mended from the printed books
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"] if sp["lines"][0].startswith("il.12.")) for s in data["sense"]}
    assert "drink the best of wine" in text["butler1898"] and "in close combat" in text["butler1898"]
    assert "all to-brake the bones" in text["lang-leaf-myers1883"]
    notes = [n for n in data["notes"] if n["attach"].startswith("il.12.")]
    assert len(notes) >= 55 and all(n["kind"] == "editorial" and n["status"] == "draft" and n["leans_on"] for n in notes)
    assert {"175", "450"} <= {n["attach"].split(".")[2] for n in notes}


def test_iliad_book_thirteen():
    """Iliad 13, Poseidon and Idomeneus hold the Trojans at the ships: 837 lines on a page of its own, every word glossed."""
    from weft.build import assemble
    data = assemble(REPO / "texts" / "homer-iliad")
    b13 = [l for l in data["lines"] if l["id"].startswith("il.13.")]
    assert [l["id"] for l in b13] == [f"il.13.{n}" for n in range(1, 838)]
    assert sum(len(l["tokens"]) for l in b13) == 5904
    by = {l["id"]: l for l in b13}
    assert by["il.13.131"]["text"] == "ἀσπὶς ἄρʼ ἀσπίδʼ ἔρειδε, κόρυς κόρυν, ἀνέρα δʼ ἀνήρ·"      # shield pressed on shield, as at 16.215
    for l in b13:
        assert l["metre"].count("|") == 5, l["id"]
        assert all(t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-" for t in l["tokens"]), l["id"]
    # ἔασιν has three syllables with a long α (13.639); the last syllable of ἐπεὶ and the first of οὐδʼ are one (13.777)
    assert by["il.13.639"]["metre"] == "—◡◡|——|—◡◡|—◡◡|—◡◡|—×" and by["il.13.777"]["metre"] == "—◡◡|—◡◡|—◡◡|—◡◡|—◡◡|—×"
    # the edition prints οἶος, but the word is οἰός, "of a sheep", as at 13.599
    assert next(t for t in by["il.13.716"]["tokens"] if t["surface"].startswith("οἶος"))["lemma"] == next(t for t in by["il.13.599"]["tokens"] if t["surface"] == "οἰὸς")["lemma"]
    # words missing from the file of Butler and misprints in the file of Lang are mended from the printed books
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"] if sp["lines"][0].startswith("il.13.")) for s in data["sense"]}
    assert "raising the cry of battle" in text["butler1898"] and "so that to save his life" in text["butler1898"]
    assert "O Thoas, now is there no man to blame" in text["lang-leaf-myers1883"] and "Telemon" not in text["lang-leaf-myers1883"]
    notes = [n for n in data["notes"] if n["attach"].startswith("il.13.")]
    assert len(notes) >= 70 and all(n["kind"] == "editorial" and n["status"] == "draft" and n["leans_on"] for n in notes)
    assert all(any(n["attach"].startswith(f"il.13.{k}") for n in notes) for k in (255, 731, 749))


def test_iliad_book_fourteen():
    """Iliad 14, Hera puts Zeus to sleep: 521 lines on a page of its own, numbered to 522 without 269, every word glossed."""
    from weft.build import assemble
    data = assemble(REPO / "texts" / "homer-iliad")
    b14 = [l for l in data["lines"] if l["id"].startswith("il.14.")]
    assert [l["id"] for l in b14] == [f"il.14.{n}" for n in range(1, 523) if n != 269]
    assert sum(len(l["tokens"]) for l in b14) == 3723
    by = {l["id"]: l for l in b14}
    assert by["il.14.214"]["text"] == "ἦ, καὶ ἀπὸ στήθεσφιν ἐλύσατο κεστὸν ἱμάντα"      # Aphrodite's embroidered strap
    for l in b14:
        assert l["metre"].count("|") == 5, l["id"]
        assert all(t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-" for t in l["tokens"]), l["id"]
    # the edition prints the name of Portheus with a small letter
    assert by["il.14.115"]["tokens"][0]["lemma"] == "Πορθεύς"
    # both translations render the line the edition leaves out; it stands under 14.268, and a note there says so
    for s in data["sense"]:
        gap = next(sp for sp in s["spans"] if sp["lines"][1] == "il.14.268")
        assert "Pasithea" in gap["text"], s["tr"]
    notes = [n for n in data["notes"] if n["attach"].startswith("il.14.")]
    assert any(n["attach"].startswith("il.14.268") for n in notes)
    assert len(notes) >= 70 and all(n["kind"] == "editorial" and n["status"] == "draft" and n["leans_on"] for n in notes)
    # words missing from the file of Butler are put back from the printed book
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"] if sp["lines"][0].startswith("il.14.")) for s in data["sense"]}
    assert "through the tops of the oaks when it is blowing its hardest" in text["butler1898"]


def test_iliad_book_fifteen():
    """Iliad 15, Zeus wakes and the Trojans reach the ships: 746 lines on a page of its own, every word glossed."""
    from weft.build import assemble
    data = assemble(REPO / "texts" / "homer-iliad")
    b15 = [l for l in data["lines"] if l["id"].startswith("il.15.")]
    assert [l["id"] for l in b15] == [f"il.15.{n}" for n in range(1, 747)]
    assert sum(len(l["tokens"]) for l in b15) == 5328
    by = {l["id"]: l for l in b15}
    assert by["il.15.741"]["text"] == "τὼ ἐν χερσὶ φόως, οὐ μειλιχίῃ πολέμοιο."      # Ajax: the light is in our hands
    for l in b15:
        assert l["metre"].count("|") == 5, l["id"]
        assert all(t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-" for t in l["tokens"]), l["id"]
    # ἦ οὐ is one syllable (15.18), and the α of χρυσάορος is long (15.256)
    assert by["il.15.18"]["metre"] == "——|—◡◡|—◡◡|—◡◡|—◡◡|—×" and by["il.15.256"]["metre"] == "—◡◡|——|——|—◡◡|—◡◡|—×"
    # πυρός at 15.350 is fire, not wheat, and αἰθήρ is feminine
    assert next(t for t in by["il.15.350"]["tokens"] if t["surface"] == "πυρὸς")["lemma"] == "πῦρ"
    assert [t["morph"][6] for l in b15 for t in l["tokens"] if t["lemma"] == "αἰθήρ"] == ["f"] * 4
    # words missing from the file of Butler and misprints in the file of Lang are mended from the printed books
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"] if sp["lines"][0].startswith("il.15.")) for s in data["sense"]}
    assert "a horned stag" in text["butler1898"] and "sprang upon him; Lampus was son of Laomedon" in text["butler1898"]
    assert "yet verily not even so" in text["lang-leaf-myers1883"] and "contempt in your hearts" in text["lang-leaf-myers1883"]
    notes = [n for n in data["notes"] if n["attach"].startswith("il.15.")]
    assert len(notes) >= 60 and all(n["kind"] == "editorial" and n["status"] == "draft" and n["leans_on"] for n in notes)
    assert all(any(n["attach"].startswith(f"il.15.{k}") for n in notes) for k in (56, 481, 610, 668))


def test_iliad_book_seventeen():
    """Iliad 17, the fight over the body of Patroclus: 761 lines on a page of its own, every word glossed, with the passages
    that the file of the Lang translation lacks put back from the printed book."""
    from weft.build import assemble
    data = assemble(REPO / "texts" / "homer-iliad")
    b17 = [l for l in data["lines"] if l["id"].startswith("il.17.")]
    assert [l["id"] for l in b17] == [f"il.17.{n}" for n in range(1, 762)]
    assert sum(len(l["tokens"]) for l in b17) == 5425
    assert b17[445]["text"].startswith("οὐ μὲν γάρ τί πού ἐστιν ὀϊζυρώτερον ἀνδρὸς")      # nothing more wretched than man
    for l in b17:
        assert l["metre"].count("|") == 5, l["id"]
        assert all(t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-" for t in l["tokens"]), l["id"]
    # two words share a syllable, which the scanner does not join: Ἐνυαλίῳ ἀνδρειφόντῃ (17.259) and ἦ οὐχ (17.450)
    assert b17[258]["metre"] == "—◡◡|—◡◡|—◡◡|—◡◡|——|—×" and b17[449]["metre"] == "—◡◡|——|—◡◡|—◡◡|—◡◡|—×"
    # passages that the file of the Lang translation lacks: the olive sapling (17.53-58), the sons of Nestor (17.377-383), the fly (17.570-573)
    lang = " ".join(sp["text"] for s in data["sense"] if s["tr"] == "lang-leaf-myers1883" for sp in s["spans"] if sp["lines"][0].startswith("il.17."))
    assert "some lusty sapling of an olive" in lang and "the boldness of the fly" in lang and "knew not yet that noble Patroklos was dead" in lang
    notes = [n for n in data["notes"] if n["attach"].startswith("il.17.")]
    assert len(notes) >= 80 and all(n["kind"] == "editorial" and n["status"] == "draft" and n["leans_on"] for n in notes)


def test_iliad_book_nineteen():
    """Iliad 19, the end of the quarrel: 424 lines on a page of its own, every word glossed, with the slips in the file of
    the Lang translation mended from the printed book."""
    from weft.build import assemble
    data = assemble(REPO / "texts" / "homer-iliad")
    b19 = [l for l in data["lines"] if l["id"].startswith("il.19.")]
    assert [l["id"] for l in b19] == [f"il.19.{n}" for n in range(1, 425)]
    assert sum(len(l["tokens"]) for l in b19) == 3047
    assert b19[301]["text"] == "Πάτροκλον πρόφασιν, σφῶν δʼ αὐτῶν κήδεʼ ἑκάστη."      # each woman for her own sorrows
    for l in b19:
        assert l["metre"].count("|") == 5, l["id"]
        assert all(t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-" for t in l["tokens"]), l["id"]
    # ἐάσομεν is four syllables with a long α, and the scanner runs its εα together (19.65); ἕωμεν is two (19.402)
    assert b19[7]["metre"] == "—◡◡|——|—◡◡|—◡◡|—◡◡|—×" and b19[64]["metre"] == "—◡◡|—◡◡|—◡◡|—◡◡|—◡◡|—×"
    assert b19[401]["metre"] == "—◡◡|—◡◡|—◡◡|——|—◡◡|—×"
    # misprints of the Lang file mended (19.115), and the translators' footnote taken out of the text (19.223)
    lang = next(s for s in data["sense"] if s["tr"] == "lang-leaf-myers1883")["spans"]
    here = " ".join(sp["text"] for sp in lang if sp["lines"][0].startswith("il.19."))
    assert "came swiftly to Achaian Argos, where she knew" in here and "pitched battle" not in here
    notes = [n for n in data["notes"] if n["attach"].startswith("il.19.")]
    assert len(notes) >= 40 and all(n["kind"] == "editorial" and n["status"] == "draft" and n["leans_on"] for n in notes)


def test_iliad_book_twenty():
    """Iliad 20, the gods come down and Achilles returns to the fight: 503 lines on a page of its own, every word glossed,
    with the passages that the file of the Lang translation lacks put back from the printed book."""
    from weft.build import assemble
    data = assemble(REPO / "texts" / "homer-iliad")
    b20 = [l for l in data["lines"] if l["id"].startswith("il.20.")]
    assert [l["id"] for l in b20] == [f"il.20.{n}" for n in range(1, 504)]
    assert sum(len(l["tokens"]) for l in b20) == 3577
    assert b20[306]["text"].startswith("νῦν δὲ δὴ Αἰνείαο βίη Τρώεσσιν ἀνάξει")      # the might of Aeneas shall rule the Trojans
    for l in b20:
        assert l["metre"].count("|") == 5, l["id"]
        assert all(t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-" for t in l["tokens"]), l["id"]
    # θεοί is two short syllables, which the scanner runs together (20.74); ἦ οὐ is said as one, and the scanner misses it (20.188)
    assert b20[73]["metre"] == "——|—◡◡|—◡◡|——|—◡◡|—×"
    assert b20[187]["metre"] == "——|—◡◡|—◡◡|—◡◡|—◡◡|—×"
    # passages that the file of the Lang translation lacks (20.252-256, 20.388-390)
    lang = [sp for s in data["sense"] if s["tr"] == "lang-leaf-myers1883" for sp in s["spans"] if sp["lines"][0].startswith("il.20.")]
    assert any("like women, who when they wax wroth" in sp["text"] for sp in lang) and any("Low liest thou" in sp["text"] for sp in lang)
    notes = [n for n in data["notes"] if n["attach"].startswith("il.20.")]
    assert len(notes) >= 45 and all(n["kind"] == "editorial" and n["status"] == "draft" and n["leans_on"] for n in notes)


def test_iliad_book_twenty_one():
    """Iliad 21, Achilles and the river: 611 lines on a page of its own, every word glossed, with the words that the file
    of the Lang translation lacks put back from the printed book."""
    from weft.build import assemble
    data = assemble(REPO / "texts" / "homer-iliad")
    b21 = [l for l in data["lines"] if l["id"].startswith("il.21.")]
    assert [l["id"] for l in b21] == [f"il.21.{n}" for n in range(1, 612)]
    assert sum(len(l["tokens"]) for l in b21) == 4426
    assert b21[105]["text"] == "ἀλλὰ φίλος θάνε καὶ σύ· τί ἦ ὀλοφύρεαι οὕτως;"      # die, friend, you also
    assert [t["gloss"] for t in b21[105]["tokens"]][1:3] == ["friend", "die"]
    for l in b21:
        assert l["metre"].count("|") == 5, l["id"]
        assert all(t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-" for t in l["tokens"]), l["id"]
    # ἔασον and ἐάσω are three syllables with a long α (21.221, 21.556); ἦ οὐ is said as one, and the scanner misses it (21.396)
    assert b21[220]["metre"] == "—◡◡|—◡◡|—◡◡|—◡◡|—◡◡|—×"
    assert b21[395]["metre"] == "——|—◡◡|—◡◡|—◡◡|—◡◡|—×"
    assert b21[555]["metre"] == "—◡◡|——|—◡◡|—◡◡|—◡◡|—×"
    # words that the file of the Lang translation lacks (21.143), and a word of Butler's that it has wrong (21.301)
    lang = next(s for s in data["sense"] if s["tr"] == "lang-leaf-myers1883")["spans"]
    assert any("for with her lay that deep-eddying River" in sp["text"] for sp in lang if sp["lines"][-1] == "il.21.143")
    butler = next(s for s in data["sense"] if s["tr"] == "butler1898")["spans"]
    assert any("drifting about" in sp["text"] for sp in butler if sp["lines"][0].startswith("il.21.30"))
    notes = [n for n in data["notes"] if n["attach"].startswith("il.21.")]
    assert len(notes) >= 45 and all(n["kind"] == "editorial" and n["status"] == "draft" and n["leans_on"] for n in notes)


def test_iliad_book_twenty_three():
    """Iliad 23, the funeral of Patroclus and the games: 897 lines on a page of its own, every word glossed, with the
    lines that the file of the Lang translation lacks put back from the printed book."""
    from weft.build import assemble
    data = assemble(REPO / "texts" / "homer-iliad")
    b23 = [l for l in data["lines"] if l["id"].startswith("il.23.")]
    assert [l["id"] for l in b23] == [f"il.23.{n}" for n in range(1, 898)]
    assert sum(len(l["tokens"]) for l in b23) == 6352
    assert b23[175]["text"] == "χαλκῷ δηϊόων· κακὰ δὲ φρεσὶ μήδετο ἔργα·"      # the poem's word on the killing of the twelve Trojans
    for l in b23:
        assert l["metre"].count("|") == 5, l["id"]
        assert all(t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-" for t in l["tokens"]), l["id"]
    # ἔασι is three syllables (23.480); ἦ οὐχ is said as one, and the scanner misses it (23.670); ἐνίκα has a long final α (23.680)
    assert b23[479]["metre"] == "——|—◡◡|—◡◡|—◡◡|—◡◡|—×"
    assert b23[669]["metre"] == "—◡◡|—◡◡|—◡◡|—◡◡|—◡◡|—×"
    assert b23[679]["metre"] == "—◡◡|—◡◡|—◡◡|——|——|—×"
    # an enslaved woman is never a maid in a gloss
    assert [t["gloss"] for t in b23[549]["tokens"] if t["lemma"] == "δμωή"] == ["slave-women"]
    # the file of the Lang translation lacks 23.798-883, the fight in armor, the iron and the archery
    lang = next(s for s in data["sense"] if s["tr"] == "lang-leaf-myers1883")["spans"]
    assert any("unwrought metal mass" in sp["text"] for sp in lang if sp["lines"][0].startswith("il.23.82"))
    butler = next(s for s in data["sense"] if s["tr"] == "butler1898")["spans"]
    assert any("leaves all to his horses" in sp["text"] for sp in butler if sp["lines"][0].startswith("il.23.3"))
    notes = [n for n in data["notes"] if n["attach"].startswith("il.23.")]
    assert len(notes) >= 70 and all(n["kind"] == "editorial" and n["status"] == "draft" and n["leans_on"] for n in notes)


def test_odyssey_books_one_and_nine():
    """The Odyssey holds two whole books, each on its own page: book 1 as it was, and book 9 (566 lines), with the
    words the treebank lacks supplied and the lines the scanner cannot read scanned."""
    from weft.build import assemble, pages_of
    m = yaml.safe_load((WORK / "manifest.yaml").read_text())
    assert m["pilot"]["book"] == 1 and {"book": 9, "first": 1, "last": 566} in m["pilot"]["also"]
    r = check.run(REPO, "homer-odyssey")
    assert r["ok"], r["problems"]
    b1 = yaml.safe_load((WORK / "gen" / "book01.yaml").read_text())["lines"]
    b9 = yaml.safe_load((WORK / "gen" / "book09.yaml").read_text())["lines"]
    assert len(b1) == 444 and len(b9) == 566 and b9[365]["id"] == "od.9.366"
    assert b9[365]["text"] == "Οὖτις ἐμοί γʼ ὄνομα· Οὖτιν δέ με κικλήσκουσι"        # Nobody is my name
    data = assemble(WORK)
    assert len(data["lines"]) == 444 + 434 + 497 + 847 + 493 + 331 + 347 + 586 + 566 + 573 + 640 + 453 + 440 + 533 + 557 + 480 + 606 + 428 + 604 + 394 + 434 + 501 + 371 + 548
    assert r["tokens"] == 3175 + 3183 + 3584 + 6107 + 3624 + 2418 + 2473 + 4208 + 4041 + 4145 + 4533 + 3256 + 3157 + 3875 + 4024 + 3478 + 4381 + 3097 + 4368 + 2805 + 3117 + 3555 + 2683 + 3906
    by = {l["id"]: l for l in data["lines"]}
    # every word of book 9 has a gloss, a lemma and a whole tag, also in 9.521-535 and 9.566, which the treebank lacks
    for l in data["lines"][444:]:
        for t in l["tokens"]:
            assert t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-", t["id"]
    t = by["od.9.528"]["tokens"][0]                   # hear, Poseidon: the curse begins
    assert (t["surface"], t["lemma"], t["morph"]) == ("κλῦθι", "κλύω", "v2sama---")
    # the trick: the name Οὖτις, its double μή τις, and μῆτις, cunning, are three different words
    assert by["od.9.366"]["tokens"][0]["lemma"] == by["od.9.408"]["tokens"][2]["lemma"] == "Οὖτις"
    assert [t["lemma"] for t in by["od.9.410"]["tokens"][3:5]] == ["μή", "τις"]
    assert next(t for t in by["od.9.414"]["tokens"] if t["surface"] == "μῆτις")["lemma"] == "μῆτις"
    # the lines ruled on in curated/ carry that scansion; the scanner still cannot fit 9.311 and 9.344
    assert by["od.9.311"]["metre"] == by["od.9.344"]["metre"] == "—◡◡|—◡◡|——|——|—◡◡|—×"
    assert by["od.9.394"]["metre"] == "——|——|—◡◡|—◡◡|—◡◡|—×"
    assert by["od.9.365"]["metre"] == "—◡◡|—◡◡|——|—◡◡|—◡◡|—×"      # ἐξερέω is a verb of four syllables, no genitive in -εω
    # one page per book; book 1 keeps the work's address, and book 9's is fixed by its number
    pages, fails = pages_of(m, data["lines"])
    assert not fails and [(p["label"], p["file"], p["sections"]) for p in pages] == [
        ("Book 1", "homer-odyssey.html", ["1"]), ("Book 2", "homer-odyssey-2.html", ["2"]), ("Book 3", "homer-odyssey-3.html", ["3"]), ("Book 4", "homer-odyssey-4.html", ["4"]), ("Book 5", "homer-odyssey-5.html", ["5"]),
        ("Book 6", "homer-odyssey-6.html", ["6"]),
        ("Book 7", "homer-odyssey-7.html", ["7"]), ("Book 8", "homer-odyssey-8.html", ["8"]),
        ("Book 9", "homer-odyssey-9.html", ["9"]),
        ("Book 10", "homer-odyssey-10.html", ["10"]), ("Book 11", "homer-odyssey-11.html", ["11"]),
        ("Book 12", "homer-odyssey-12.html", ["12"]), ("Book 13", "homer-odyssey-13.html", ["13"]), ("Book 14", "homer-odyssey-14.html", ["14"]),
        ("Book 15", "homer-odyssey-15.html", ["15"]), ("Book 16", "homer-odyssey-16.html", ["16"]), ("Book 17", "homer-odyssey-17.html", ["17"]),
        ("Book 18", "homer-odyssey-18.html", ["18"]), ("Book 19", "homer-odyssey-19.html", ["19"]),
        ("Book 20", "homer-odyssey-20.html", ["20"]), ("Book 21", "homer-odyssey-21.html", ["21"]),
        ("Book 22", "homer-odyssey-22.html", ["22"]), ("Book 23", "homer-odyssey-23.html", ["23"]),
        ("Book 24", "homer-odyssey-24.html", ["24"])]
    assert sorted(s["tr"] for s in data["sense"]) == ["butcher-lang1879", "butler1900"]
    for s in data["sense"]:
        books = [sp["lines"][0].split(".")[1] for sp in s["spans"]]
        assert s["spans"][0]["lines"][0] == "od.1.1" and "od.9.1" in [sp["lines"][0] for sp in s["spans"]] and books == sorted(books, key=int)
        assert not any(a.split(".")[1] != b.split(".")[1] for a, b in (sp["lines"] for sp in s["spans"]))
    # Butler's printed footnote numbers ("one another.76") stay out of the text
    assert not [sp["text"] for s in data["sense"] for sp in s["spans"] if any(c.isdigit() for c in sp["text"])]
    notes9 = [n for n in data["notes"] if n["attach"].startswith("od.9.")]
    assert len(notes9) >= 50 and all(n["kind"] == "editorial" and n["status"] == "draft" for n in notes9)


def test_odyssey_book_two():
    """Odyssey 2, the assembly in Ithaca and the night departure, whole on its own page (434 lines): every word glossed and parsed
    (also 434, whose words the treebank lacks), both translations under every line, and the slips of the two files mended."""
    from weft.build import assemble
    m = yaml.safe_load((WORK / "manifest.yaml").read_text())
    assert {"book": 2, "first": 1, "last": 434} in m["pilot"]["also"]
    data = assemble(WORK)
    b2 = [l for l in data["lines"] if l["id"].startswith("od.2.")]
    assert [l["id"] for l in b2] == [f"od.2.{n}" for n in range(1, 435)]
    by = {l["id"]: l for l in data["lines"]}
    assert by["od.2.94"]["text"] == "στησαμένη μέγαν ἱστὸν ἐνὶ μεγάροισιν ὕφαινε,"      # Penelope's web
    for l in b2:
        for t in l["tokens"]:
            assert t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-", t["id"]
    # the treebank cites words of these lines to the line beside them: each word has its own lemma
    assert [t["lemma"] for t in by["od.2.282"]["tokens"]] == ["ἀφραδής", "ἐπεί", "οὐ", "τις", "νοήμων", "οὐδέ", "δίκαιος"]
    # Mycene is a woman here and no city, and Aegyptius a man of Ithaca; slaves are called slaves
    glosses = {t["id"]: t["gloss"] for l in b2 for t in l["tokens"]}
    assert glosses["od.2.120.7"] == "Mycene" and glosses["od.2.15.5"] == "Aegyptius"
    assert all("slave" in t["gloss"] for l in b2 for t in l["tokens"] if t["lemma"] in ("δμώς", "δμωή", "οἰκεύς"))
    notes = [n for n in data["notes"] if n["attach"].startswith("od.2.")]
    assert not [n["attach"] for n in notes for w in ("servant", "retainer", " maid") if w in n["text"].lower()]
    # the web is told here first; Penelope and a dead suitor tell it again in the same words
    words = lambda i: [(t["surface"], t["lemma"], t["morph"], t["gloss"]) for t in by[i]["tokens"]]
    assert words("od.2.104") == words("od.24.139")
    # ἦ οὐχ is said as one syllable in 312
    assert by["od.2.312"]["metre"] == "—◡◡|—◡◡|—◡◡|—◡◡|—◡◡|—×"
    for s in data["sense"]:
        spans = [sp for sp in s["spans"] if sp["lines"][0].startswith("od.2.")]
        n = [i for sp in spans for i in range(int(sp["lines"][0].split(".")[2]), int(sp["lines"][1].split(".")[2]) + 1)]
        assert n == list(range(1, 435)), s["tr"]
        assert not any(c.isdigit() or c == "_" for sp in spans for c in sp["text"])        # no footnote numbers, no marks for italics
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"] if sp["lines"][0].startswith("od.2.")) for s in data["sense"]}
    assert "were kept in oaken chests" in text["butler1900"] and "she has been driving us out of our minds" in text["butler1900"]
    assert "of the far-borne voice" in text["butcher-lang1879"] and "Were ye so to devour them" in text["butcher-lang1879"]
    assert len(notes) >= 40 and all(n["kind"] == "editorial" and n["status"] == "draft" and n["leans_on"] for n in notes)


def test_odyssey_book_three():
    """Odyssey 3, Telemachus visits Nestor at Pylos, whole on its own page (497 lines): every word glossed and parsed (also 139, 166, 305-309
    and 497, where the treebank lacks words or sets them under another line), both translations under every line, and the slips of the two files mended."""
    from weft.build import assemble
    m = yaml.safe_load((WORK / "manifest.yaml").read_text())
    assert {"book": 3, "first": 1, "last": 497} in m["pilot"]["also"]
    data = assemble(WORK)
    b3 = [l for l in data["lines"] if l["id"].startswith("od.3.")]
    assert [l["id"] for l in b3] == [f"od.3.{n}" for n in range(1, 498)]
    by = {l["id"]: l for l in b3}
    assert by["od.3.48"]["text"] == "εὔχεσθαι· πάντες δὲ θεῶν χατέουσʼ ἄνθρωποι."      # all men have need of the gods
    for l in b3:
        for t in l["tokens"]:
            assert t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-", t["id"]
    # the treebank gives the words of 305-309 under other lines; each stands with its own word here
    word = lambda i, form: next(t for t in by[i]["tokens"] if t["surface"].rstrip("ʼ") == form)
    assert word("od.3.306", "Ὀρέστης")["lemma"] == "Ὀρέστης" and word("od.3.307", "ἔκτανε")["lemma"] == "κτείνω" and word("od.3.309", "τάφον")["lemma"] == "τάφος"
    assert word("od.3.187", "κεύσω")["lemma"] == "κεύθω"                       # the treebank read δεύσω
    # slaves are called slaves: δμωή; ἀμφίπολος is handmaid
    slaves = [t["gloss"] for l in b3 for t in l["tokens"] if t["lemma"] in ("δμώς", "δμωή", "οἰκεύς")]
    assert len(slaves) == 1 and all("slave" in g for g in slaves)
    notes = [n for n in data["notes"] if n["attach"].startswith("od.3.")]
    assert not [n["attach"] for n in notes for w in ("servant", "retainer", " maid") if w in n["text"].lower()]
    # ἱππότα is an old nominative with a short last vowel, in all its places; ἐνίκα has a long ι and α
    horse = [t for l in b3 for t in l["tokens"] if t["surface"] == "ἱππότα"]
    assert len(horse) == 9 and all(t["morph"] == "n-s---mn-" and t["sound"]["restored"]["ipa"].endswith("ta") for t in horse)
    assert by["od.3.121"]["metre"] == "—◡◡|—◡◡|—◡◡|——|—◡◡|—×"
    for s in data["sense"]:
        spans = [sp for sp in s["spans"] if sp["lines"][0].startswith("od.3.")]
        n = [i for sp in spans for i in range(int(sp["lines"][0].split(".")[2]), int(sp["lines"][1].split(".")[2]) + 1)]
        assert n == list(range(1, 498)), s["tr"]
        assert not any(c.isdigit() for sp in spans for c in sp["text"])        # no printed footnote numbers
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"] if sp["lines"][0].startswith("od.3.")) for s in data["sense"]}
    assert "so few cloaks and rugs as to be unable" in text["butler1900"] and "Be pleased also to provide him" in text["butler1900"]
    assert "thou needest not now be abashed" in text["butcher-lang1879"] and "flew toward the plain" in text["butcher-lang1879"]
    assert len(notes) >= 50 and all(n["kind"] == "editorial" and n["status"] == "draft" and n["leans_on"] for n in notes)


def test_odyssey_book_four():
    """Odyssey 4, Telemachus at Sparta and the suitors' ambush, the longest book, whole on its own page (847 lines): every word glossed and
    parsed (also 847, whose words the treebank lacks), both translations under every line, and the slips of the two files mended."""
    from weft.build import assemble
    m = yaml.safe_load((WORK / "manifest.yaml").read_text())
    assert {"book": 4, "first": 1, "last": 847} in m["pilot"]["also"]
    data = assemble(WORK)
    b4 = [l for l in data["lines"] if l["id"].startswith("od.4.")]
    assert [l["id"] for l in b4] == [f"od.4.{n}" for n in range(1, 848)]
    by = {l["id"]: l for l in data["lines"]}
    assert by["od.4.221"]["text"] == "νηπενθές τʼ ἄχολόν τε, κακῶν ἐπίληθον ἁπάντων."      # the drug against grief
    for l in b4:
        for t in l["tokens"]:
            assert t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-", t["id"]
    # the treebank numbers 76-79 one line lower: each word has its own lemma
    assert [t["lemma"] for t in by["od.4.79"]["tokens"]] == ["ἀθάνατος", "γάρ", "ὁ", "γε", "δόμος", "καί", "κτῆμα", "εἰμί"]
    # λέκτο is "he counted" in 451 and "he lay down" in 453
    lekto = [next(t for t in by[i]["tokens"] if t["surface"] == "λέκτο") for i in ("od.4.451", "od.4.453")]
    assert lekto[0]["lemma"] != lekto[1]["lemma"] and "count" in lekto[0]["gloss"] and "lay" in lekto[1]["gloss"]
    # slaves are called slaves: δμώς, δμωή, δούλη, οἰκεύς; ἀμφίπολος is handmaid
    slaves = [t["gloss"] for l in b4 for t in l["tokens"] if t["lemma"] in ("δμώς", "δμωή", "δούλη", "οἰκεύς")]
    assert len(slaves) == 8 and all("slave" in g for g in slaves)
    assert all("handmaid" in t["gloss"] for l in b4 for t in l["tokens"] if t["lemma"] == "ἀμφίπολος")
    notes = [n for n in data["notes"] if n["attach"].startswith("od.4.")]
    assert not [n["attach"] for n in notes for w in ("servant", "retainer", " maid") if w in n["text"].lower()]
    # what Menelaus says of the suitors Telemachus repeats to his mother word for word (17.124-141)
    words = lambda i: [(t["surface"], t["lemma"], t["gloss"]) for t in by[i]["tokens"]]
    assert all(words(f"od.4.{n}") == words(f"od.17.{n - 209}") for n in (335, 336, 338, 339, 340, 344))
    # two words share a syllable in 165 (μὴ ἄλλοι), 352 (ἐπεὶ οὔ) and 682 (ἦ εἰπέμεναι)
    assert by["od.4.165"]["metre"] == "—◡◡|——|—◡◡|——|—◡◡|—×" and by["od.4.352"]["metre"] == "—◡◡|—◡◡|—◡◡|——|—◡◡|—×"
    assert by["od.4.682"]["metre"] == "—◡◡|——|—◡◡|——|——|—×"
    for s in data["sense"]:
        spans = [sp for sp in s["spans"] if sp["lines"][0].startswith("od.4.")]
        n = [i for sp in spans for i in range(int(sp["lines"][0].split(".")[2]), int(sp["lines"][1].split(".")[2]) + 1)]
        assert n == list(range(1, 848)), s["tr"]
        assert not any(c.isdigit() for sp in spans for c in sp["text"])        # no printed footnote numbers
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"] if sp["lines"][0].startswith("od.4.")) for s in data["sense"]}
    assert "my little girl" in text["butler1900"] and "finding himself again in his own country" in text["butler1900"]
    assert "where of old Thyestes dwelt" in text["butcher-lang1879"] and "and ten talents of gold" in text["butcher-lang1879"]
    assert len(notes) >= 70 and all(n["kind"] == "editorial" and n["status"] == "draft" and n["leans_on"] for n in notes)


def test_odyssey_book_five():
    """Odyssey 5, Calypso and the raft, whole on its own page (493 lines): every word glossed and parsed (also 312 and 493, where
    the treebank lacks words), both translations under every line, and the nine slips of the two files mended."""
    from weft.build import assemble
    m = yaml.safe_load((WORK / "manifest.yaml").read_text())
    assert {"book": 5, "first": 1, "last": 493} in m["pilot"]["also"]
    data = assemble(WORK)
    b5 = [l for l in data["lines"] if l["id"].startswith("od.5.")]
    assert [l["id"] for l in b5] == [f"od.5.{n}" for n in range(1, 494)]
    by = {l["id"]: l for l in b5}
    assert by["od.5.151"]["text"].startswith("τὸν δʼ ἄρʼ ἐπʼ ἀκτῆς")      # Calypso finds Odysseus weeping on the shore
    for l in b5:
        for t in l["tokens"]:
            assert t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-", t["id"]
    # the enslaved women of the house are called so
    slaves = [t["gloss"] for l in b5 for t in l["tokens"] if t["lemma"] in ("δμώς", "δμωή", "δμῳή")]
    assert slaves and all("slave" in g for g in slaves)
    # Ino has a long first vowel; the last vowel of τρηχεῖαν is short, as its accent shows
    sound = lambda i, form: next(t for t in by[i]["tokens"] if t["surface"] == form)["sound"]["restored"]["ipa"]
    assert sound("od.5.333", "Ἰνώ").startswith("iː") and sound("od.5.425", "τρηχεῖαν").endswith(".an")
    for s in data["sense"]:
        spans = [sp for sp in s["spans"] if sp["lines"][0].startswith("od.5.")]
        n = [i for sp in spans for i in range(int(sp["lines"][0].split(".")[2]), int(sp["lines"][1].split(".")[2]) + 1)]
        assert n == list(range(1, 494)), s["tr"]
        assert not any(c.isdigit() for sp in spans for c in sp["text"])        # no printed footnote numbers
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"] if sp["lines"][0].startswith("od.5.")) for s in data["sense"]}
    assert "all my troubles" in text["butler1900"] and "watch in the river bed" in text["butcher-lang1879"]
    notes = [n for n in data["notes"] if n["attach"].startswith("od.5.")]
    assert len(notes) >= 36 and all(n["kind"] == "editorial" and n["status"] == "draft" for n in notes)


def test_odyssey_book_six():
    """Odyssey 6, Nausicaa, whole on its own page (331 lines): every word glossed and parsed (also 331, whose words the
    treebank lacks), both translations under every line, and the two slips of the Butler file mended."""
    from weft.build import assemble
    m = yaml.safe_load((WORK / "manifest.yaml").read_text())
    assert {"book": 6, "first": 1, "last": 331} in m["pilot"]["also"]
    data = assemble(WORK)
    b6 = [l for l in data["lines"] if l["id"].startswith("od.6.")]
    assert [l["id"] for l in b6] == [f"od.6.{n}" for n in range(1, 332)]
    by = {l["id"]: l for l in b6}
    assert by["od.6.149"]["text"].startswith("γουνοῦμαί σε, ἄνασσα")      # the speech to Nausicaa
    for l in b6:
        for t in l["tokens"]:
            assert t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-", t["id"]
    # the enslaved people of the house are called so
    slaves = [t["gloss"] for l in b6 for t in l["tokens"] if t["lemma"] in ("δμώς", "δμωή", "δμῳή")]
    assert slaves and all("slave" in g for g in slaves)
    # papa, a vocative with a short last vowel, as the meter wants
    assert by["od.6.57"]["tokens"][0]["sound"]["restored"]["ipa"] == "páp.pa"
    for s in data["sense"]:
        spans = [sp for sp in s["spans"] if sp["lines"][0].startswith("od.6.")]
        n = [i for sp in spans for i in range(int(sp["lines"][0].split(".")[2]), int(sp["lines"][1].split(".")[2]) + 1)]
        assert n == list(range(1, 332)), s["tr"]
        assert not any(c.isdigit() for sp in spans for c in sp["text"])        # no printed footnote numbers
    butler = " ".join(sp["text"] for s in data["sense"] if s["tr"] == "butler1900" for sp in s["spans"])
    assert "have been tossing" in butler and "endeavours" in butler
    notes = [n for n in data["notes"] if n["attach"].startswith("od.6.")]
    assert len(notes) >= 30 and all(n["kind"] == "editorial" and n["status"] == "draft" for n in notes)


def test_odyssey_book_seven():
    """Odyssey 7, the palace of Alcinous, whole on its own page (347 lines): every word glossed and parsed (also 117 and 347, where
    the treebank lacks words), both translations under every line, and the five slips of the two files mended."""
    from weft.build import assemble
    m = yaml.safe_load((WORK / "manifest.yaml").read_text())
    assert {"book": 7, "first": 1, "last": 347} in m["pilot"]["also"]
    data = assemble(WORK)
    b7 = [l for l in data["lines"] if l["id"].startswith("od.7.")]
    assert [l["id"] for l in b7] == [f"od.7.{n}" for n in range(1, 348)]
    by = {l["id"]: l for l in b7}
    assert by["od.7.100"]["text"].startswith("χρύσειοι δʼ ἄρα κοῦροι")      # the young men of gold with torches
    for l in b7:
        for t in l["tokens"]:
            assert t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-", t["id"]
    # the enslaved women of the house are called so
    slaves = [t["gloss"] for l in b7 for t in l["tokens"] if t["lemma"] in ("δμώς", "δμωή", "δμῳή")]
    assert slaves and all("slave" in g for g in slaves)
    # δὴ and the first vowel of ὀγδόατον are one syllable, which the scanner does not model
    assert by["od.7.261"]["metre"] == "—◡◡|—◡◡|—◡◡|—◡◡|—◡◡|—×"
    # λύει has a long first vowel here, though mostly a short one in Homer
    assert next(t for t in by["od.7.74"]["tokens"] if t["surface"] == "λύει")["sound"]["restored"]["ipa"].split(".")[0].endswith("ː")
    for s in data["sense"]:
        spans = [sp for sp in s["spans"] if sp["lines"][0].startswith("od.7.")]
        n = [i for sp in spans for i in range(int(sp["lines"][0].split(".")[2]), int(sp["lines"][1].split(".")[2]) + 1)]
        assert n == list(range(1, 348)), s["tr"]
        assert not any(c.isdigit() for sp in spans for c in sp["text"])        # no printed footnote numbers
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"] if sp["lines"][0].startswith("od.7.")) for s in data["sense"]}
    assert "faint outlines" in text["butler1900"] and "of four ploughgates" in text["butcher-lang1879"]
    notes = [n for n in data["notes"] if n["attach"].startswith("od.7.")]
    assert len(notes) >= 30 and all(n["kind"] == "editorial" and n["status"] == "draft" for n in notes)


def test_odyssey_book_eight():
    """Odyssey 8, the songs of Demodocus and the games, whole on its own page (586 lines): every word glossed and parsed (also 586,
    which the treebank lacks), both translations under every line, and the slips of the two files mended."""
    from weft.build import assemble
    m = yaml.safe_load((WORK / "manifest.yaml").read_text())
    assert {"book": 8, "first": 1, "last": 586} in m["pilot"]["also"]
    data = assemble(WORK)
    b8 = [l for l in data["lines"] if l["id"].startswith("od.8.")]
    assert [l["id"] for l in b8] == [f"od.8.{n}" for n in range(1, 587)]
    by = {l["id"]: l for l in b8}
    assert by["od.8.329"]["text"].startswith("οὐκ ἀρετᾷ κακὰ ἔργα")      # the slow one catches the swift
    for l in b8:
        for t in l["tokens"]:
            assert t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-", t["id"]
    # the enslaved women of the house are called so
    slaves = [t["gloss"] for l in b8 for t in l["tokens"] if t["lemma"] in ("δμώς", "δμωή", "δμῳή")]
    assert slaves and all("slave" in g for g in slaves)
    # πόλιας has two syllables in both places, which the scanner does not model
    assert by["od.8.560"]["metre"] == "——|——|—◡◡|——|—◡◡|—×" and by["od.8.574"]["metre"] == "——|——|—◡◡|—◡◡|—◡◡|—×"
    for s in data["sense"]:
        spans = [sp for sp in s["spans"] if sp["lines"][0].startswith("od.8.")]
        n = [i for sp in spans for i in range(int(sp["lines"][0].split(".")[2]), int(sp["lines"][1].split(".")[2]) + 1)]
        assert n == list(range(1, 587)), s["tr"]
        assert not any(c.isdigit() for sp in spans for c in sp["text"])        # no printed footnote numbers
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"] if sp["lines"][0].startswith("od.8.")) for s in data["sense"]}
    assert "He had hardly done so" in text["butler1900"] and "and led him forth from the hall" in text["butcher-lang1879"]
    notes = [n for n in data["notes"] if n["attach"].startswith("od.8.")]
    assert len(notes) >= 40 and all(n["kind"] == "editorial" and n["status"] == "draft" for n in notes)


def test_odyssey_book_ten():
    """Odyssey 10, Aeolus, the Laestrygonians and Circe, whole on its own page. The edition leaves out line 456, so the
    numbers run to 574 over 573 lines; every word is glossed and parsed and both translations stand under every line."""
    from weft.build import assemble
    m = yaml.safe_load((WORK / "manifest.yaml").read_text())
    assert {"book": 10, "first": 1, "last": 574} in m["pilot"]["also"]
    data = assemble(WORK)
    b10 = [l for l in data["lines"] if l["id"].startswith("od.10.")]
    numbers = [n for n in range(1, 575) if n != 456]
    assert [l["id"] for l in b10] == [f"od.10.{n}" for n in numbers]
    by = {l["id"]: l for l in b10}
    assert by["od.10.305"]["text"] == "μῶλυ δέ μιν καλέουσι θεοί· χαλεπὸν δέ τʼ ὀρύσσειν"        # moly, the gods call it
    for l in b10:
        for t in l["tokens"]:
            assert t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-", t["id"]
    # three lines the scanner cannot read or misreads: ἤιομεν of three syllables, δὴ αὖτʼ run together, ἔασι of three
    assert by["od.10.251"]["metre"] == "—◡◡|—◡◡|—◡◡|—◡◡|—◡◡|—×"
    assert by["od.10.281"]["metre"] == "——|——|—◡◡|—◡◡|—◡◡|—×"
    assert by["od.10.349"]["metre"] == "—◡◡|——|—◡◡|——|—◡◡|—×"
    # LSJ gives δρῡμός, but the plural in Homer has a short upsilon, as the meter of the line shows
    assert next(t for t in by["od.10.150"]["tokens"] if t["surface"] == "δρυμὰ")["sound"]["restored"]["ipa"].startswith("dry.")
    for s in data["sense"]:
        spans = [sp for sp in s["spans"] if sp["lines"][0].startswith("od.10.")]
        n = [i for sp in spans for i in range(int(sp["lines"][0].split(".")[2]), int(sp["lines"][1].split(".")[2]) + 1)]
        assert [i for i in n if i != 456] == numbers, s["tr"]
        assert not any(c.isdigit() for sp in spans for c in sp["text"])        # no printed footnote numbers
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"]) for s in data["sense"]}
    assert "offered me many good things of what there was" in text["butler1900"]        # "good" put back from the print
    assert "Hear my words, my fellows" in text["butcher-lang1879"]                      # the file had "works"
    notes = [n for n in data["notes"] if n["attach"].startswith("od.10.")]
    assert len(notes) >= 55 and all(n["kind"] == "editorial" and n["status"] == "draft" for n in notes)


def test_odyssey_book_eleven():
    """Odyssey 11, the visit to the dead, whole (640 lines) on its own page: every word glossed and parsed, both translations
    under every line, and the notes that a line was doubted in antiquity hang on that line."""
    from weft.build import assemble
    m = yaml.safe_load((WORK / "manifest.yaml").read_text())
    assert {"book": 11, "first": 1, "last": 640} in m["pilot"]["also"]
    data = assemble(WORK)
    b11 = [l for l in data["lines"] if l["id"].startswith("od.11.")]
    assert [l["id"] for l in b11] == [f"od.11.{n}" for n in range(1, 641)]
    by = {l["id"]: l for l in b11}
    assert by["od.11.489"]["text"] == "βουλοίμην κʼ ἐπάρουρος ἐὼν θητευέμεν ἄλλῳ,"        # Achilles: rather a hired man on the land
    for l in b11:
        for t in l["tokens"]:
            assert t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-", t["id"]
    # Hades has one headword in the book, beside the adverb "to Hades"
    assert {t["lemma"] for l in b11 for t in l["tokens"] if t["gloss"].endswith("Hades")} == {"Ἀΐδης", "Ἀϊδόσδε"}
    # the line where two words share a syllable (ἐπεὶ οὐκ), and the one the length of ι in ἰθύω settles
    assert by["od.11.249"]["metre"] == "——|—◡◡|—◡◡|—◡◡|—◡◡|—×"
    assert by["od.11.591"]["metre"] == "—◡◡|——|—◡◡|—◡◡|—◡◡|—×"
    for s in data["sense"]:
        n = [i for sp in s["spans"] if sp["lines"][0].startswith("od.11.")
             for i in range(int(sp["lines"][0].split(".")[2]), int(sp["lines"][1].split(".")[2]) + 1)]
        assert n == list(range(1, 641)), s["tr"]
    notes = [n for n in data["notes"] if n["attach"].startswith("od.11.")]
    assert len(notes) >= 100 and all(n["kind"] == "editorial" and n["status"] == "draft" for n in notes)


def test_odyssey_book_twelve():
    """Odyssey 12, the Sirens, Scylla and Charybdis and the cattle of the Sun, whole on its own page (453 lines): every word
    glossed and parsed, both translations under every line, with the slips of the files mended from the printed page."""
    from weft.build import assemble
    m = yaml.safe_load((WORK / "manifest.yaml").read_text())
    assert {"book": 12, "first": 1, "last": 453} in m["pilot"]["also"]
    data = assemble(WORK)
    b12 = [l for l in data["lines"] if l["id"].startswith("od.12.")]
    assert [l["id"] for l in b12] == [f"od.12.{n}" for n in range(1, 454)]
    by = {l["id"]: l for l in b12}
    assert by["od.12.184"]["text"] == "δεῦρʼ ἄγʼ ἰών, πολύαινʼ Ὀδυσεῦ, μέγα κῦδος Ἀχαιῶν,"        # the song of the Sirens
    for l in b12:
        for t in l["tokens"]:
            assert t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-", t["id"]
    # the treebank has nothing for the last line; its four words are supplied
    assert [t["lemma"] for t in by["od.12.453"]["tokens"]][0] == "αὖθις"
    # two lines the scanner cannot fit: δὴ runs together with the vowel that follows it
    assert by["od.12.116"]["metre"] == "—◡◡|——|—◡◡|—◡◡|—◡◡|—×"
    assert by["od.12.399"]["metre"] == "—◡◡|—◡◡|—◡◡|——|—◡◡|—×"
    # "winged things" is a neuter plural, so its last vowel is short
    t = next(t for t in by["od.12.62"]["tokens"] if t["surface"] == "ποτητὰ")
    assert t["morph"] == "a-p---nn-" and "aː" not in t["sound"]["restored"]["ipa"]
    for s in data["sense"]:
        spans = [sp for sp in s["spans"] if sp["lines"][0].startswith("od.12.")]
        n = [i for sp in spans for i in range(int(sp["lines"][0].split(".")[2]), int(sp["lines"][1].split(".")[2]) + 1)]
        assert n == list(range(1, 454)), s["tr"]
        assert not any(c.isdigit() for sp in spans for c in sp["text"])        # no printed footnote numbers
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"]) for s in data["sense"]}
    assert "I took a large wheel of wax" in text["butler1900"]                  # the file had "look"
    assert "if thou thyself art minded to hear" in text["butcher-lang1879"]     # the file had "myself"
    notes = [n for n in data["notes"] if n["attach"].startswith("od.12.")]
    assert len(notes) >= 30 and all(n["kind"] == "editorial" and n["status"] == "draft" for n in notes)


def test_odyssey_book_thirteen():
    """Odyssey 13, the voyage home and Athena on the shore of Ithaca, whole on its own page (440 lines): every word glossed and parsed,
    both translations under every line, and the slips of the two files mended."""
    from weft.build import assemble
    m = yaml.safe_load((WORK / "manifest.yaml").read_text())
    assert {"book": 13, "first": 1, "last": 440} in m["pilot"]["also"]
    data = assemble(WORK)
    b13 = [l for l in data["lines"] if l["id"].startswith("od.13.")]
    assert [l["id"] for l in b13] == [f"od.13.{n}" for n in range(1, 441)]
    assert sum(len(l["tokens"]) for l in b13) == 3157
    by = {l["id"]: l for l in b13}
    assert by["od.13.80"]["text"] == "νήγρετος, ἥδιστος, θανάτῳ ἄγχιστα ἐοικώς."      # the sleep on the ship, very like death
    for l in b13:
        assert l["metre"].count("|") == 5, l["id"]
        for t in l["tokens"]:
            assert t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-", t["id"]
    # the enslaved women of the house are called so
    slaves = [t["gloss"] for l in b13 for t in l["tokens"] if t["lemma"] == "δμωή"]
    assert slaves and all("slave" in g for g in slaves)
    # the ι of ὁδίτης is long (13.123); ἀλλοειδέα has three long syllables, which the scanner does not model (13.194)
    assert by["od.13.123"]["metre"] == "—◡◡|——|—◡◡|——|——|—×" and by["od.13.194"]["metre"] == "—◡◡|——|——|—◡◡|—◡◡|—×"
    for s in data["sense"]:
        spans = [sp for sp in s["spans"] if sp["lines"][0].startswith("od.13.")]
        n = [i for sp in spans for i in range(int(sp["lines"][0].split(".")[2]), int(sp["lines"][1].split(".")[2]) + 1)]
        assert n == list(range(1, 441)), s["tr"]
        assert not any(c.isdigit() for sp in spans for c in sp["text"])        # no printed footnote numbers
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"] if sp["lines"][0].startswith("od.13.")) for s in data["sense"]}
    assert "everybody knows it both East and West" in text["butler1900"] and "sacred to the Naiads;]" in text["butler1900"]
    assert "sent in his train" in text["butcher-lang1879"] and "threatened godlike Odysseus" in text["butcher-lang1879"]
    notes = [n for n in data["notes"] if n["attach"].startswith("od.13.")]
    assert len(notes) >= 40 and all(n["kind"] == "editorial" and n["status"] == "draft" and n["leans_on"] for n in notes)
    assert all(any(n["attach"].startswith(f"od.13.{k}") for n in notes) for k in (320, 333, 347))        # the lines that were doubted


def test_odyssey_book_fourteen():
    """Odyssey 14, the beggar in the swineherd's hut, whole on its own page (533 lines): every word glossed and parsed (also 325 and 533,
    where the treebank lacks words), both translations under every line, and the slips of the two files mended."""
    from weft.build import assemble
    m = yaml.safe_load((WORK / "manifest.yaml").read_text())
    assert {"book": 14, "first": 1, "last": 533} in m["pilot"]["also"]
    data = assemble(WORK)
    b14 = [l for l in data["lines"] if l["id"].startswith("od.14.")]
    assert [l["id"] for l in b14] == [f"od.14.{n}" for n in range(1, 534)]
    by = {l["id"]: l for l in b14}
    assert by["od.14.55"]["text"] == "τὸν δʼ ἀπαμειβόμενος προσέφης, Εὔμαιε συβῶτα·"      # the poet speaks to the swineherd
    for l in b14:
        for t in l["tokens"]:
            assert t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-", t["id"]
    # slaves are called slaves: δμώς, οἰκεύς, and the bought mother of the false tale; Eumaeus himself was bought
    slaves = [t["gloss"] for l in b14 for t in l["tokens"] if t["lemma"] in ("δμώς", "οἰκεύς")]
    assert len(slaves) == 5 and all("slave" in g for g in slaves)
    assert by["od.14.202"]["tokens"][5]["gloss"] == by["od.14.115"]["tokens"][5]["gloss"] == "bought"
    notes = [n for n in data["notes"] if n["attach"].startswith("od.14.")]
    assert not [n["attach"] for n in notes for w in ("servant", "retainer", "maid") if w in n["text"].lower()]
    # Αἰγυπτίων has three syllables, and δὴ ὄγδοον one too many as printed: the scanner reads neither
    assert by["od.14.263"]["metre"] == by["od.14.286"]["metre"] == "—◡◡|——|——|—◡◡|—◡◡|—×" and by["od.14.287"]["metre"] == "—◡◡|——|—◡◡|—◡◡|—◡◡|—×"
    for s in data["sense"]:
        spans = [sp for sp in s["spans"] if sp["lines"][0].startswith("od.14.")]
        n = [i for sp in spans for i in range(int(sp["lines"][0].split(".")[2]), int(sp["lines"][1].split(".")[2]) + 1)]
        assert n == list(range(1, 534)), s["tr"]
        assert not any(c.isdigit() for sp in spans for c in sp["text"])        # no printed footnote numbers
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"] if sp["lines"][0].startswith("od.14.")) for s in data["sense"]}
    assert "treasure of gold, bronze, and wrought iron" in text["butler1900"] and "he runs eleven large flocks" in text["butler1900"]
    assert "a man so exceeding rich" in text["butcher-lang1879"] and "Now he at that time got worship" in text["butcher-lang1879"]
    assert len(notes) >= 60 and all(n["kind"] == "editorial" and n["status"] == "draft" and n["leans_on"] for n in notes)


def test_odyssey_book_fifteen():
    """Odyssey 15, Telemachus leaves Sparta and Eumaeus tells how he was stolen, whole on its own page (557 lines): every word glossed and
    parsed (also 557, whose words the treebank lacks), both translations under every line, and the slips of the two files mended."""
    from weft.build import assemble
    m = yaml.safe_load((WORK / "manifest.yaml").read_text())
    assert {"book": 15, "first": 1, "last": 557} in m["pilot"]["also"]
    data = assemble(WORK)
    b15 = [l for l in data["lines"] if l["id"].startswith("od.15.")]
    assert [l["id"] for l in b15] == [f"od.15.{n}" for n in range(1, 558)]
    by = {l["id"]: l for l in b15}
    assert by["od.15.483"]["text"] == "ἔνθα με Λαέρτης πρίατο κτεάτεσσιν ἑοῖσιν."      # there Laertes bought me
    for l in b15:
        for t in l["tokens"]:
            assert t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-", t["id"]
    # slaves are called slaves, and what was done to the child is called buying
    slaves = [t["gloss"] for l in b15 for t in l["tokens"] if t["lemma"] in ("δμώς", "δμωή")]
    assert len(slaves) == 5 and all("slave" in g for g in slaves)
    assert by["od.15.483"]["tokens"][3]["gloss"] == "bought"
    notes = [n for n in data["notes"] if n["attach"].startswith("od.15.")]
    assert not [n["attach"] for n in notes for w in ("servant", "retainer", "maidservant") if w in n["text"].lower()]
    # 15.477 is the line 12.399 and is scanned alike; ἔασιν at 15.336 has three syllables
    twin = next(l for l in data["lines"] if l["id"] == "od.12.399")
    assert by["od.15.477"]["metre"] == twin["metre"] and by["od.15.336"]["metre"] == "—◡◡|—◡◡|—◡◡|——|—◡◡|—×"
    for s in data["sense"]:
        spans = [sp for sp in s["spans"] if sp["lines"][0].startswith("od.15.")]
        n = [i for sp in spans for i in range(int(sp["lines"][0].split(".")[2]), int(sp["lines"][1].split(".")[2]) + 1)]
        assert n == list(range(1, 558)), s["tr"]
        assert not any(c.isdigit() for sp in spans for c in sp["text"])        # no printed footnote numbers
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"] if sp["lines"][0].startswith("od.15.")) for s in data["sense"]}
    assert "yoked their horses and took their places" in text["butler1900"] and "I will carry him off to your ship" in text["butler1900"]
    assert "and the son of Nestor communed" in text["butcher-lang1879"] and "a land rich in bronze" in text["butcher-lang1879"]
    assert len(notes) >= 60 and all(n["kind"] == "editorial" and n["status"] == "draft" and n["leans_on"] for n in notes)


def test_odyssey_book_sixteen():
    """Odyssey 16, Odysseus makes himself known to his son, whole on its own page. The edition leaves out line 101, so the numbers run to 481
    over 480 lines; every word is glossed and parsed (also 481, whose words the treebank lacks) and both translations stand under every line."""
    from weft.build import assemble
    m = yaml.safe_load((WORK / "manifest.yaml").read_text())
    assert {"book": 16, "first": 1, "last": 481} in m["pilot"]["also"]
    data = assemble(WORK)
    b16 = [l for l in data["lines"] if l["id"].startswith("od.16.")]
    numbers = [n for n in range(1, 482) if n != 101]
    assert [l["id"] for l in b16] == [f"od.16.{n}" for n in numbers]
    by = {l["id"]: l for l in b16}
    assert by["od.16.188"]["text"] == "ἀλλὰ πατὴρ τεός εἰμι, τοῦ εἵνεκα σὺ στεναχίζων"      # I am your father
    for l in b16:
        for t in l["tokens"]:
            assert t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-", t["id"]
    # slaves are called slaves: δμώς, δμωή, οἰκεύς; ἀμφίπολος is handmaid
    slaves = [t["gloss"] for l in b16 for t in l["tokens"] if t["lemma"] in ("δμώς", "δμωή", "οἰκεύς")]
    assert len(slaves) == 5 and all("slave" in g for g in slaves)
    notes = [n for n in data["notes"] if n["attach"].startswith("od.16.")]
    assert not [n["attach"] for n in notes for w in ("servant", "retainer", " maid") if w in n["text"].lower()]
    assert any(n["attach"] == "od.16.100" and "100 to 102" in n["text"] for n in notes)      # a reader is told why the number jumps
    # ἔασιν has three syllables, and ἐπιθύω a long ι and υ
    assert by["od.16.250"]["metre"] == "—◡◡|—◡◡|—◡◡|—◡◡|—◡◡|—×" and by["od.16.297"]["metre"] == "—◡◡|——|—◡◡|—◡◡|—◡◡|—×"
    for s in data["sense"]:
        spans = [sp for sp in s["spans"] if sp["lines"][0].startswith("od.16.")]
        n = [i for sp in spans for i in range(int(sp["lines"][0].split(".")[2]), int(sp["lines"][1].split(".")[2]) + 1)]
        assert [i for i in n if i != 101] == numbers, s["tr"]
        assert not any(c.isdigit() for sp in spans for c in sp["text"])        # no printed footnote numbers
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"] if sp["lines"][0].startswith("od.16.")) for s in data["sense"]}
    assert "were were" not in text["butler1900"] and "I am much shocked by what you have said" in text["butler1900"]
    assert "no grudge and hatred borne me by the whole people" in text["butcher-lang1879"] and "heart to make an end;" in text["butcher-lang1879"]
    assert len(notes) >= 55 and all(n["kind"] == "editorial" and n["status"] == "draft" and n["leans_on"] for n in notes)


def test_odyssey_book_seventeen():
    """Odyssey 17, Odysseus goes to his own house as a beggar, whole on its own page (606 lines): every word glossed and parsed
    (also 606, whose words the treebank lacks), both translations under every line, and the slips of the two files mended."""
    from weft.build import assemble
    m = yaml.safe_load((WORK / "manifest.yaml").read_text())
    assert {"book": 17, "first": 1, "last": 606} in m["pilot"]["also"]
    data = assemble(WORK)
    b17 = [l for l in data["lines"] if l["id"].startswith("od.17.")]
    assert [l["id"] for l in b17] == [f"od.17.{n}" for n in range(1, 607)]
    by = {l["id"]: l for l in b17}
    assert by["od.17.292"]["text"] == "Ἄργος, Ὀδυσσῆος ταλασίφρονος, ὅν ῥά ποτʼ αὐτὸς"      # the dog Argos
    for l in b17:
        for t in l["tokens"]:
            assert t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-", t["id"]
    # slaves are called slaves: δμώς, δμωή, οἰκεύς; ἀμφίπολος is handmaid
    slaves = [t["gloss"] for l in b17 for t in l["tokens"] if t["lemma"] in ("δμώς", "δμωή", "οἰκεύς")]
    assert len(slaves) == 10 and all("slave" in g for g in slaves)
    notes = [n for n in data["notes"] if n["attach"].startswith("od.17.")]
    assert not [n["attach"] for n in notes for w in ("servant", "retainer", " maid") if w in n["text"].lower()]
    # 17.432 is the line 14.263 and is scanned alike; ἦ οὐχ in 376 is one syllable, and ἔασι in 383 has three
    twin = next(l for l in data["lines"] if l["id"] == "od.14.263")
    assert by["od.17.432"]["metre"] == twin["metre"]
    assert by["od.17.376"]["metre"] == "—◡◡|—◡◡|—◡◡|—◡◡|—◡◡|—×" and by["od.17.383"]["metre"] == "——|——|——|—◡◡|—◡◡|—×"
    for s in data["sense"]:
        spans = [sp for sp in s["spans"] if sp["lines"][0].startswith("od.17.")]
        n = [i for sp in spans for i in range(int(sp["lines"][0].split(".")[2]), int(sp["lines"][1].split(".")[2]) + 1)]
        assert n == list(range(1, 607)), s["tr"]
        assert not any(c.isdigit() for sp in spans for c in sp["text"])        # no printed footnote numbers
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"] if sp["lines"][0].startswith("od.17.")) for s in data["sense"]}
    assert "I will tell you the truth" in text["butler1900"] and "the flocks of sheep and goats" in text["butler1900"]
    assert "or a shipwright, or even a godlike minstrel" in text["butcher-lang1879"]
    assert len(notes) >= 60 and all(n["kind"] == "editorial" and n["status"] == "draft" and n["leans_on"] for n in notes)


def test_odyssey_book_eighteen():
    """Odyssey 18, the fight with Irus and the suitors' gifts to Penelope, whole on its own page (428 lines): every word glossed and parsed
    (also 428, whose words the treebank lacks), both translations under every line, and the slips of the two files mended."""
    from weft.build import assemble
    m = yaml.safe_load((WORK / "manifest.yaml").read_text())
    assert {"book": 18, "first": 1, "last": 428} in m["pilot"]["also"]
    data = assemble(WORK)
    b18 = [l for l in data["lines"] if l["id"].startswith("od.18.")]
    assert [l["id"] for l in b18] == [f"od.18.{n}" for n in range(1, 429)]
    by = {l["id"]: l for l in b18}
    assert by["od.18.130"]["text"] == "οὐδὲν ἀκιδνότερον γαῖα τρέφει ἀνθρώποιο,"      # nothing feebler than man
    for l in b18:
        for t in l["tokens"]:
            assert t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-", t["id"]
    # slaves are called slaves: δμώς, δμωή; ἀμφίπολος is handmaid
    slaves = [t["gloss"] for l in b18 for t in l["tokens"] if t["lemma"] in ("δμώς", "δμωή")]
    assert len(slaves) == 3 and all("slave" in g for g in slaves)
    assert all("handmaid" in t["gloss"] for l in b18 for t in l["tokens"] if t["lemma"] == "ἀμφίπολος")
    notes = [n for n in data["notes"] if n["attach"].startswith("od.18.")]
    assert not [n["attach"] for n in notes for w in ("servant", "retainer", " maid") if w in n["text"].lower()]
    # ἐάσομεν has four syllables, and ἐπιχρίσασα a long ι and α
    assert by["od.18.49"]["metre"] == "—◡◡|——|—◡◡|—◡◡|——|—×" and by["od.18.172"]["metre"] == "—◡◡|—◡◡|—◡◡|——|—◡◡|—×"
    # five lines she says to the suitor here and to the beggar in book 19, glossed alike
    words = lambda i: [t["gloss"] for l in data["lines"] if l["id"] == i for t in l["tokens"]]
    assert all(words(f"od.18.{n}") == words(f"od.19.{n - 127}") for n in range(252, 257))
    for s in data["sense"]:
        spans = [sp for sp in s["spans"] if sp["lines"][0].startswith("od.18.")]
        n = [i for sp in spans for i in range(int(sp["lines"][0].split(".")[2]), int(sp["lines"][1].split(".")[2]) + 1)]
        assert n == list(range(1, 429)), s["tr"]
        assert not any(c.isdigit() for sp in spans for c in sp["text"])        # no printed footnote numbers
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"] if sp["lines"][0].startswith("od.18.")) for s in data["sense"]}
    assert "which will fast the longer" in text["butler1900"] and "public gossip, instead" in text["butler1900"]
    assert "So she laughed an idle laugh" in text["butcher-lang1879"] and "son of Laertes.”" in text["butcher-lang1879"]
    assert len(notes) >= 50 and all(n["kind"] == "editorial" and n["status"] == "draft" and n["leans_on"] for n in notes)


def test_odyssey_book_nineteen():
    """Odyssey 19, Penelope and the beggar, whole on its own page (604 lines): every word glossed and parsed (also 604,
    whose words the treebank lacks), both translations under every line, and the slips of both files mended."""
    from weft.build import assemble
    m = yaml.safe_load((WORK / "manifest.yaml").read_text())
    assert {"book": 19, "first": 1, "last": 604} in m["pilot"]["also"]
    data = assemble(WORK)
    b19 = [l for l in data["lines"] if l["id"].startswith("od.19.")]
    assert [l["id"] for l in b19] == [f"od.19.{n}" for n in range(1, 605)]
    by = {l["id"]: l for l in b19}
    assert by["od.19.203"]["text"] == "ἴσκε ψεύδεα πολλὰ λέγων ἐτύμοισιν ὁμοῖα·"      # many lies like true things
    for l in b19:
        for t in l["tokens"]:
            assert t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-", t["id"]
    assert by["od.19.604"]["tokens"][-1]["lemma"] == "Ἀθήνη"
    # the enslaved women of the house are called so
    slaves = [t["gloss"] for l in b19 for t in l["tokens"] if t["lemma"] in ("δμώς", "δμωή", "δμῳή")]
    assert slaves and all("slave" in g for g in slaves)
    for s in data["sense"]:
        spans = [sp for sp in s["spans"] if sp["lines"][0].startswith("od.19.")]
        n = [i for sp in spans for i in range(int(sp["lines"][0].split(".")[2]), int(sp["lines"][1].split(".")[2]) + 1)]
        assert n == list(range(1, 605)), s["tr"]
        assert not any(c.isdigit() for sp in spans for c in sp["text"])        # no printed footnote numbers
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"]) for s in data["sense"]}
    assert "grow up to take your place after you" in text["butler1900"]        # the file lacked "your place"
    assert "For thou knewest right well" in text["butcher-lang1879"]           # the file had "Four"
    notes = [n for n in data["notes"] if n["attach"].startswith("od.19.")]
    assert len(notes) >= 40 and all(n["kind"] == "editorial" and n["status"] == "draft" for n in notes)
    # the open question whether Penelope suspects has its note
    assert any(n["attach"].startswith("od.19.594") for n in notes)


def test_odyssey_book_twenty():
    """Odyssey 20, the night and the morning before the killing, whole on its own page (394 lines): every word glossed
    and parsed (also 394, whose words the treebank lacks), both translations under every line, and their slips mended."""
    from weft.build import assemble
    m = yaml.safe_load((WORK / "manifest.yaml").read_text())
    assert {"book": 20, "first": 1, "last": 394} in m["pilot"]["also"]
    data = assemble(WORK)
    b20 = [l for l in data["lines"] if l["id"].startswith("od.20.")]
    assert [l["id"] for l in b20] == [f"od.20.{n}" for n in range(1, 395)]
    by = {l["id"]: l for l in b20}
    assert by["od.20.18"]["text"] == "τέτλαθι δή, κραδίη· καὶ κύντερον ἄλλο ποτʼ ἔτλης."      # bear up, my heart
    for l in b20:
        for t in l["tokens"]:
            assert t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-", t["id"]
    assert by["od.20.394"]["tokens"][0]["lemma"] == "τίθημι"
    assert by["od.20.227"]["metre"] == "—◡◡|—◡◡|——|—◡◡|—◡◡|—×"      # ἐπεὶ οὔτε shares a syllable
    # the enslaved women and men of the house are called so
    slaves = [t["gloss"] for l in b20 for t in l["tokens"] if t["lemma"] in ("δμώς", "δμωή", "δμῳή")]
    assert slaves and all("slave" in g for g in slaves)
    for s in data["sense"]:
        spans = [sp for sp in s["spans"] if sp["lines"][0].startswith("od.20.")]
        n = [i for sp in spans for i in range(int(sp["lines"][0].split(".")[2]), int(sp["lines"][1].split(".")[2]) + 1)]
        assert n == list(range(1, 395)), s["tr"]
        assert not any(c.isdigit() for sp in spans for c in sp["text"])        # no printed footnote numbers
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"]) for s in data["sense"]}
    assert "worn me out with the labour of grinding meal" in text["butler1900"]      # the file lacked "the"
    assert "fair-tressed Artemis would strike me" in text["butcher-lang1879"]        # the file had "fair-stressed"
    notes = [n for n in data["notes"] if n["attach"].startswith("od.20.")]
    assert len(notes) >= 30 and all(n["kind"] == "editorial" and n["status"] == "draft" for n in notes)
    # the lost sun, and the eclipse some have looked for in it, has its note
    assert any(n["attach"].startswith("od.20.35") and "eclipse" in n["text"] for n in notes)


def test_odyssey_book_twenty_one():
    """Odyssey 21, the contest of the bow, whole on its own page: 434 lines, every word glossed and parsed (also 21.108-117 and
    434, which the treebank lacks), both translations under every line."""
    from weft.build import assemble
    m = yaml.safe_load((WORK / "manifest.yaml").read_text())
    assert {"book": 21, "first": 1, "last": 434} in m["pilot"]["also"]
    data = assemble(WORK)
    b21 = [l for l in data["lines"] if l["id"].startswith("od.21.")]
    assert [l["id"] for l in b21] == [f"od.21.{n}" for n in range(1, 435)]
    by = {l["id"]: l for l in b21}
    assert by["od.21.411"]["text"] == "ἡ δʼ ὑπὸ καλὸν ἄεισε, χελιδόνι εἰκέλη αὐδήν."      # the string sings like a swallow
    for l in b21:
        for t in l["tokens"]:
            assert t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-", t["id"]
    # the lines after the words the treebank lacks keep their own parses
    assert [by[f"od.21.{n}"]["tokens"][k]["lemma"] for n, k in ((108, 1), (118, 4), (249, 4), (434, 2))] == ["Πύλος", "χλαῖνα", "ἄχος", "ἵστημι"]
    for s in data["sense"]:
        spans = [sp for sp in s["spans"] if sp["lines"][0].startswith("od.21.")]
        n = [i for sp in spans for i in range(int(sp["lines"][0].split(".")[2]), int(sp["lines"][1].split(".")[2]) + 1)]
        assert n == list(range(1, 435)), s["tr"]
        assert not any(c.isdigit() for sp in spans for c in sp["text"])        # no printed footnote numbers
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"]) for s in data["sense"]}
    assert "must not expect others to speak well of them" in text["butler1900"]      # the file had "think"
    notes = [n for n in data["notes"] if n["attach"].startswith("od.21.")]
    assert len(notes) >= 30 and all(n["kind"] == "editorial" and n["status"] == "draft" for n in notes)
    assert any(n["attach"].startswith("od.21.120") for n in notes)              # the axes, and that nobody has settled the shot


def test_odyssey_book_twenty_two():
    """Odyssey 22, the killing of the suitors, whole on its own page (501 lines): every word glossed and parsed, one word
    for the enslaved women throughout, both translations under every line, and the slips of Butler's file mended."""
    from weft.build import assemble
    m = yaml.safe_load((WORK / "manifest.yaml").read_text())
    assert {"book": 22, "first": 1, "last": 501} in m["pilot"]["also"]
    data = assemble(WORK)
    b22 = [l for l in data["lines"] if l["id"].startswith("od.22.")]
    assert [l["id"] for l in b22] == [f"od.22.{n}" for n in range(1, 502)]
    by = {l["id"]: l for l in b22}
    assert by["od.22.1"]["text"] == "αὐτὰρ ὁ γυμνώθη ῥακέων πολύμητις Ὀδυσσεύς,"       # he throws off his rags
    for l in b22:
        for t in l["tokens"]:
            assert t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-", t["id"]
    # the treebank lacks the word μή in 22.349 and the whole of 22.501; their words are supplied, and 22.350 stands in place
    assert [t["surface"] for t in by["od.22.349"]["tokens"] if t["lemma"] == "μή"] == ["μή"]
    assert by["od.22.350"]["tokens"][2]["lemma"] == "Τηλέμαχος" and by["od.22.501"]["tokens"][0]["lemma"] == "κλαυθμός"
    # the women who are hanged are slaves of the house, and the gloss says so
    slaves = [t["gloss"] for l in b22 for t in l["tokens"] if t["lemma"] in ("δμωή", "δμῳή")]
    assert len(slaves) == 8 and all("slave" in g for g in slaves)
    for s in data["sense"]:
        spans = [sp for sp in s["spans"] if sp["lines"][0].startswith("od.22.")]
        n = [i for sp in spans for i in range(int(sp["lines"][0].split(".")[2]), int(sp["lines"][1].split(".")[2]) + 1)]
        assert n == list(range(1, 502)), s["tr"]
        assert not any(c.isdigit() for sp in spans for c in sp["text"])        # no printed footnote numbers
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"]) for s in data["sense"]}
    assert "he has only lately grown up, and his mother" in text["butler1900"]  # the file lacked "up"
    notes = [n for n in data["notes"] if n["attach"].startswith("od.22.")]
    assert len(notes) >= 30 and all(n["kind"] == "editorial" and n["status"] == "draft" for n in notes)


def test_odyssey_book_twenty_three():
    """Odyssey 23, Penelope and the bed, whole on its own page: 371 lines numbered to 372, every word glossed and
    parsed (372 too, whose words the treebank lacks), both translations under every line."""
    from weft.build import assemble
    m = yaml.safe_load((WORK / "manifest.yaml").read_text())
    assert {"book": 23, "first": 1, "last": 372} in m["pilot"]["also"]
    data = assemble(WORK)
    b23 = [l for l in data["lines"] if l["id"].startswith("od.23.")]
    nums = [n for n in range(1, 373) if n != 49]                 # the edition leaves out a line and skips the number 49
    assert [l["id"] for l in b23] == [f"od.23.{n}" for n in nums]
    by = {l["id"]: l for l in b23}
    assert by["od.23.296"]["text"] == "ἀσπάσιοι λέκτροιο παλαιοῦ θεσμὸν ἵκοντο·"      # where two ancient scholars put the end
    for l in b23:
        for t in l["tokens"]:
            assert t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-", t["id"]
    assert by["od.23.372"]["tokens"][-1]["lemma"] == "πόλις"
    # Penelope's word for the bed test, and the name she gives Troy
    assert [t["lemma"] for t in by["od.23.181"]["tokens"] if t["gloss"] == "making-trial"] == ["πειράω"]
    assert by["od.23.19"]["tokens"][2]["gloss"] == "Evil-Ilios"
    for s in data["sense"]:
        spans = [sp for sp in s["spans"] if sp["lines"][0].startswith("od.23.")]
        n = [i for sp in spans for i in range(int(sp["lines"][0].split(".")[2]), int(sp["lines"][1].split(".")[2]) + 1) if i != 49]
        assert n == nums, s["tr"]
        assert not any(c.isdigit() for sp in spans for c in sp["text"])        # no printed footnote numbers
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"]) for s in data["sense"]}
    assert "Ulysses had had enough both of his wife and of repose" in text["butler1900"]      # the file lacked "enough"
    notes = [n for n in data["notes"] if n["attach"].startswith("od.23.")]
    assert len(notes) >= 25 and all(n["kind"] == "editorial" and n["status"] == "draft" for n in notes)
    assert any(n["attach"].startswith("od.23.296") for n in notes)


def test_odyssey_book_twenty_four():
    """Odyssey 24, the last book, whole on its own page (548 lines): every word glossed and parsed (also 24.530, where the
    treebank lacks δʼ), both translations under every line, and nothing of the translators' notes or
    closing sonnet read as part of the poem."""
    from weft.build import assemble
    m = yaml.safe_load((WORK / "manifest.yaml").read_text())
    assert {"book": 24, "first": 1, "last": 548} in m["pilot"]["also"]
    data = assemble(WORK)
    b24 = [l for l in data["lines"] if l["id"].startswith("od.24.")]
    assert [l["id"] for l in b24] == [f"od.24.{n}" for n in range(1, 549)] and data["lines"][-1]["id"] == "od.24.548"
    by = {l["id"]: l for l in b24}
    assert by["od.24.340"]["text"] == "ὄγχνας μοι δῶκας τρισκαίδεκα καὶ δέκα μηλέας,"      # the trees Laertes gave his son
    for l in b24:
        for t in l["tokens"]:
            assert t["gloss"] and t["lemma"] and len(t["morph"]) == 9 and t["morph"][0] != "-", t["id"]
    # the line where the treebank lacks a word, and the lines after it, keep their own parses
    assert [by[f"od.24.{n}"]["tokens"][k]["lemma"] for n, k in ((530, 3), (531, 0), (548, 0))] == ["δέ", "ἴσχω", "Μέντωρ"]
    # Laertes' farm is worked by slaves, and the gloss says so
    slaves = [t["gloss"] for l in b24 for t in l["tokens"] if t["lemma"] in ("δμώς", "δμωή", "δμῳή")]
    assert slaves and all("slave" in g for g in slaves)
    for s in data["sense"]:
        spans = [sp for sp in s["spans"] if sp["lines"][0].startswith("od.24.")]
        n = [i for sp in spans for i in range(int(sp["lines"][0].split(".")[2]), int(sp["lines"][1].split(".")[2]) + 1)]
        assert n == list(range(1, 549)), s["tr"]
        assert not any(c.isdigit() for sp in spans for c in sp["text"])        # no printed footnote numbers
    end = {s["tr"]: s["spans"][-1]["text"] for s in data["sense"]}
    assert end["butler1900"].endswith("between the two contending parties.") and end["butcher-lang1879"].endswith("both in fashion and in voice.")
    text = {s["tr"]: " ".join(sp["text"] for sp in s["spans"]) for s in data["sense"]}
    assert "to thee shall there be a fair renown" in text["butcher-lang1879"] and "Out of his good will he made harangue" in text["butcher-lang1879"]
    notes = [n for n in data["notes"] if n["attach"].startswith("od.24.")]
    assert len(notes) >= 30 and all(n["kind"] == "editorial" and n["status"] == "draft" for n in notes)


def test_treebank_lines_read_past_a_sentence_with_no_citation(tmp_path):
    """The AGDT's Odyssey 9 holds a sentence that is only a stray mark (after 9.408) and sentences whose words cite
    no line (9.521-535). The reader passes over them; it once stopped there and lost the rest of the book."""
    from weft.treebank import load_lines
    w = lambda form, tag, cite: f'<word id="1" form="{form}" lemma="{form}" postag="{tag}" cite="{cite and "urn:x:" + cite}"/>'
    f = tmp_path / "tb.xml"
    f.write_text("<treebank>" + "".join(f"<sentence id='{i}'>{x}</sentence>" for i, x in enumerate([
        w("α", "n--------", "9.1"), w("̓", "u--------", "9.1"), w("β", "n--------", ""), w("γ", "n--------", "9.2"),
        w("δ", "n--------", "9.3"), w("ε", "n--------", "9.1")])) + "</treebank>")
    got = load_lines(f, 9, 1, 2)
    assert [[x["form"] for x in got[k]] for k in ("9.1", "9.2")] == [["α"], ["γ"]]      # and still stops after the last line


def test_passio_perpetuae_checks():
    """The Passion passes its check, its lines carry the standard sentence numbers, and the chapter titles say whose words they are."""
    r = check.run(REPO, "passio-perpetuae")
    assert r["ok"], r["problems"]
    work = REPO / "texts/passio-perpetuae"
    lines = yaml.safe_load((work / "gen/sections.yaml").read_text())["lines"]
    assert len(lines) == 152 and sum(len(l["tokens"]) for l in lines) == 3455
    by = {l["id"]: l for l in lines}
    assert by["perp.4.3"]["text"].startswith("uideo scalam aeream mirae magnitudinis")
    titles = [s["title"].split(":")[0] for s in yaml.safe_load((work / "edition.yaml").read_text())["sections"]]
    assert titles == ["Editor"] * 2 + ["Perpetua's diary"] * 8 + ["Saturus's vision"] * 3 + ["Editor"] * 8
    # one spelling, two forms: "non in nostra esse potestate" is ablative, "libertas nostra" nominative
    say = lambda line, word: [t["sound"]["classical"]["ipa"] for t in by[line]["tokens"] if t["surface"] == word]
    assert say("perp.5.6", "nostra") == ["ˈnɔs.traː"] and say("perp.18.5", "nostra") == ["ˈnɔs.tra"]


def test_vindolanda_letters():
    """Seven ink tablets: the lines on the wood, the editors' brackets and dots kept in the text, the change of
    hand named above Severa's own lines, a word broken over two lines whole on the first, gaps not guessed."""
    r = check.run(REPO, "vindolanda-letters")
    assert r["ok"], r["problems"]
    lines = yaml.safe_load((REPO / "texts/vindolanda-letters/gen/sections.yaml").read_text())["lines"]
    assert len(lines) == 117 and sum(len(l["tokens"]) for l in lines) == 380
    by = {l["id"]: l for l in lines}
    assert by["vin.291.11"]["text"] == "sperabo te soror"
    assert by["vin.291.2"]["text"].startswith("[sa]") and by["vin.291.2"]["tokens"][0]["norm"] == "salūtem"
    assert by["vin.310.2"]["tokens"][2]["surface"] == "plurimam"
    cur = yaml.safe_load((REPO / "texts/vindolanda-letters/curated/letters.yaml").read_text())[0]["set"]
    assert "Severa's own hand" in cur["vin.291.11"]["speaker"]
    assert cur["vin.291.8.1"]["gloss"] == "damaged" and cur["vin.164.5.1"]["lemma"] == "Brittunculus"


def test_pompeii_graffiti():
    """Sixty graffiti and painted notices: the counts, the writers' own spellings kept and sounded, abbreviations
    and prices sounded in full, a change of hand named, and meter only where a verse scans."""
    r = check.run(REPO, "pompeii-graffiti")
    assert r["ok"], r["problems"]
    work = REPO / "texts" / "pompeii-graffiti"
    lines = yaml.safe_load((work / "gen" / "sections.yaml").read_text())["lines"]
    by = {l["id"]: l for l in lines}
    assert len({l["id"].split(".")[1] for l in lines}) == 60
    assert len(lines) == 279 and sum(len(l["tokens"]) for l in lines) == 1066
    assert by["pom.1234.1"]["text"] == "pupa que bela is, tibi"
    bela = by["pom.1234.1"]["tokens"][2]
    assert bela["surface"] == "bela" and bela["sound"]["classical"]["ipa"].count("l") == 1
    aed = next(t for t in by["pom.576.1"]["tokens"] if t["surface"] == "aed(ilem)")
    assert aed["norm"] == "aedīlem" and by["pom.4592.2"]["tokens"][2]["norm"] == "duōbus"
    cur = yaml.safe_load((work / "curated" / "graffiti.yaml").read_text())[0]["set"]
    assert cur["pom.1234.1.3"]["lemma"] == "bellus"
    assert cur["pom.1842.1"]["speaker"] == "CIL IV 1842. In the basilica" and "second hand" in cur["pom.1837.6"]["speaker"]
    ed = {s["id"]: s for s in yaml.safe_load((work / "edition.yaml").read_text())["sections"]}
    assert ed["1904"]["metre"] == "elegiac" and ed["3948"]["metre"] == ["hexameter", None] and "metre" not in ed["5092"]


def test_papyri_letters():
    """Five private letters from Roman Egypt: the counts, the writers' own spelling kept beside the usual one,
    and the sound read from the usual one, which in the badly spelt letters is mostly the same sound."""
    r = check.run(REPO, "papyri-letters")
    assert r["ok"], r["problems"]
    lines = yaml.safe_load((REPO / "texts/papyri-letters/gen/sections.yaml").read_text())["lines"]
    by = {l["id"]: l for l in lines}
    assert len(lines) == 75 and sum(len(l["tokens"]) for l in lines) == 555
    assert by["pap.theon.14"]["text"] == "ἂμ μὴ πέμψῃς, οὐ μὴ φάγω, οὐ μὴ πείνω. ταῦτα."
    assert by["pap.hilarion.6"]["text"].endswith("ἐὰν ἦν θήλεα, ἔκβαλε.")
    slips = [t for l in lines for t in l["tokens"] if t.get("norm")]
    ipa = lambda w: greek.phonemize(w, "koine")["ipa"]
    assert all(t["sound"]["koine"]["ipa"] == ipa(t["norm"]) for t in slips)
    assert len(slips) == 74 and sum(ipa(t["surface"]) == ipa(t["norm"]) for t in slips) == 33
    # vowel length, too, comes from the usual spelling: ἡμαίραν is said as ἡμέραν
    day = by["pap.longus.3"]["tokens"][6]
    assert (day["surface"], day["norm"]) == ("ἡμαίραν", "ἡμέραν") and "ai" not in day["sound"]["erasmian"]["ipa"]


def test_birchbark_letters_and_novgorod_sounds():
    """Nine Novgorod birchbark documents: the text and grammar of the treebank word for word, the gaps
    marked, and the novgorod scheme (one ts for ц and ч; the jers sounded about 1100, silent after 1200)."""
    from weft import oldeastslavic as orv
    say = lambda n, d, s="novgorod": orv.phonemize(n, s, dialect=d)["ipa"]
    assert say("посъла́лъ", "early") == "po.sŭ.ˈla.lŭ" and say("посъла́лъ", "late") == "pos.ˈlal"
    assert say("чему́", "early") == "tsʲɛ.ˈmu" and say("до́церь", "late") == "ˈdo.tsʲɛrʲ"
    assert say("възъмъ́лъви", "late") == "voz.ˈmol.vi"             # strong jers before a weak one and before л
    assert say("мълви́", "early", "ru") == "mɐl.ˈvʲi" and say("помози́", "late", "ru") == "pə.mɐ.ˈzʲi"
    with pytest.raises(ValueError):
        say("покло́нъ", None)
    # the spelling sensor lets о stand for ъ only where the edition declares the everyday spelling
    tok = [{"t": "поклоно", "n": "покло́нъ"}]
    assert orv.line_checks("", tok, {"everyday_spelling": True}) == []
    assert orv.line_checks("", tok, {}) == [("reading-not-spelling", "поклоно / покло́нъ")]
    work = REPO / "texts" / "birchbark-letters"
    lines = yaml.safe_load((work / "gen" / "sections.yaml").read_text())["lines"]
    assert len(lines) == 68 and sum(len(l["tokens"]) for l in lines) == 475
    by = {l["id"]: l for l in lines}
    assert by["bbl.199.10"]["text"] == "ѧ звѣре" and by["bbl.605.12"]["text"] == "тꙑ еси мои а ѧ твои"
    assert by["bbl.752.8"]["text"].startswith("… …") and by["bbl.752.1"]["text"].startswith("--------------")
    r = check.run(REPO, "birchbark-letters")
    assert r["ok"], r["problems"]
    if not sources_present(work):
        pytest.skip("sources not acquired")
    # every word the treebank gives for the nine letters stands in the edition once, in its order
    spec = yaml.safe_load((work / "manifest.yaml").read_text())["treebank"]
    tb = orv.load_treebank(work / spec["file"], spec)
    for num in ("605", "752", "531", "199", "200", "202", "203", "377", "49"):
        want = [k for k, w in tb.items() if k.split("-")[0] == num.zfill(3) and (w["postag"] != "PUNCT")]
        got = [t["tb"] for l in lines if l["id"].split(".")[1] == num for t in l["tokens"] if t["surface"] != "…"]
        assert got == want, num


def test_tale_of_sinuhe():
    """Five passages of papyrus Berlin P 3022, one Weft line for one line of the papyrus and numbered as it is;
    the Middle Egyptian scheme reads z as s, and a word the scribe left out says so."""
    from weft import egyptian as egy
    # z is s in Middle Egyptian and stays z in Old Egyptian; the marks of the TLA are put in words
    assert egy.phonemize("zā́z", "middle-egyptian")["ipa"] == "ˈsaːs" and egy.phonemize("zā́z", "old-egyptian")["ipa"] == "ˈzaːz"
    assert egy.editorial_state("sḏm.n") == [] and egy.editorial_state("jm,(j)t") == []
    assert "left it out" in egy.editorial_state("\u2329nn\u232a")[0] and "slip" in egy.editorial_state("={j}")[0]
    assert egy.letters("wḥ{w}y,t") == "wḥyt" and egy.letters("wršu̯.w") == "wršww"
    work = REPO / "texts" / "sinuhe"
    lines = yaml.safe_load((work / "gen" / "sections.yaml").read_text())["lines"]
    assert len(lines) == 104 and sum(len(l["tokens"]) for l in lines) == 1018
    want = [("flight", 1, 28), ("abroad", 28, 43), ("prayer", 147, 173), ("letter", 173, 199), ("joy", 199, 204)]
    assert [l["id"] for l in lines] == [f"sn.{s}.{n}" for s, a, b in want for n in range(a, b + 1)]
    by = {l["id"]: l for l in lines}
    assert by["sn.flight.23"]["text"].startswith("ḏd.n =j dp,t m(w)t nn")          # "I said: this is the taste of death"
    assert [t["lemma"] for t in by["sn.flight.23"]["tokens"][:5]] == ["ḏd", "=j", "dp.t", "mwt", "nn"]
    # a word without hieroglyphs says why
    assert all(t.get("script") or t["prov"].get("text") for l in lines for t in l["tokens"])
    r = check.run(REPO, "sinuhe")
    assert r["ok"], r["problems"]


def test_man_weary_of_life_songs():
    """The man's four songs and the ba's answer in papyrus Berlin P 3024: whole stanzas, each opening with its refrain,
    in verses that cross the lines of the papyrus and leave out no word of it."""
    from weft import egyptian as egy
    work = REPO / "texts" / "man-weary-of-life"
    lines = yaml.safe_load((work / "gen" / "sections.yaml").read_text())["lines"]
    assert len(lines) == 110 and sum(len(l["tokens"]) for l in lines) == 571
    by = {l["id"]: l for l in lines}
    # eight, sixteen, six and three stanzas of three verses
    for song, stanzas, refrain in (("name", 8, "m =k bꜥḥ rn =j m-ꜥ =k"), ("today", 16, "ḏd =j n m mjn"),
                                   ("death", 6, "jw m(w)t m ḥr =j mjn"), ("yonder", 3, "wnn ms n,tj-jm")):
        verses = [l for l in lines if l["stanza"] == song]
        assert len(verses) == 3 * stanzas
        # the scribe left one refrain out, and the TLA's marks stand round what its editor supplied
        assert {re.sub(r"[()\u2329\u232a\u3008\u3009]", "", l["text"]) for l in verses[::3]} == {re.sub(r"[()]", "", refrain)}
    assert [t.get("script") for t in by["mw.today.7"]["tokens"]] == [None] * 5
    assert by["mw.death.5"]["text"].startswith("mj st(j)") and [t["lemma"] for t in by["mw.death.5"]["tokens"]] == ["mj", "sṯj", "ꜥnt.w"]
    assert by["mw.name.1"]["ref"] == "87" and by["mw.ba.5"]["text"].startswith("dmj =k ḥr ꜥnḫ")     # "hold fast to life"
    # a verse that skips a word of the papyrus is reported; one that runs over two of its lines is not
    ed = yaml.safe_load((work / "edition.yaml").read_text()) | {"work": "man-weary-of-life"}
    toks = ed["sections"][1]["lines"][0]["tokens"]
    if (work / "sources" / "aes_sawlit.json").exists():
        assert egy.line_checks("", toks, ed) == []
        assert egy.line_checks("", toks[:2] + toks[3:], ed)[0][0] == "verse-not-continuous"
        assert egy.line_checks("", toks, {**ed, "line_unit": None})[0][0] == "column-split"
    r = check.run(REPO, "man-weary-of-life")
    assert r["ok"], r["problems"]


def test_margery_brews_valentines_and_norfolk_sounds():
    """Four letters of February 1477, each whole: the counts, the verses set apart, the page's own Margrery, and the
    1477 sounds made by rule from the Chaucer lexicon, which leave Chaucer's own scheme as it was."""
    from weft import middleenglish as me
    r = check.run(REPO, "paston-margery-brews")
    assert r["ok"], r["problems"]
    work = REPO / "texts" / "paston-margery-brews"
    lines = yaml.safe_load((work / "gen" / "sections.yaml").read_text())["lines"]
    by = {l["id"]: l for l in lines}
    assert len(lines) == 138 and sum(len(l["tokens"]) for l in lines) == 1057
    assert by["pmb.897.3"]["text"] == "Ryght reverent and wurschypfull,"
    assert by["pmb.896.8"]["tokens"][-1]["surface"] == "Margrery"
    assert sum(bool(l.get("verse")) for l in lines) == 14 and by["pmb.897.12"]["verse"]
    say = lambda w, scheme="norfolk-1477": me.phonemize(w, scheme)["ipa"]
    assert [say(w) for w in ("tyme", "me", "good", "down", "ryght", "lady")] == ["teim", "miː", "guːd", "doun", "reit", "ˈlæː.di"]
    assert say("tyme", "london-1390") == "ˈtiː.mə" and say("almyghty") == "al.ˈmei.ti"
    # to hear, spelled here and her, and God spelled Good, take their own sounds
    ear = {t["surface"]: t["sound"]["norfolk-1477"]["ipa"] for i in ("pmb.897.9", "pmb.897.11") for t in by[i]["tokens"]}
    assert ear["here"] == ear["her"] == "hiːr"
    assert [t["sound"]["norfolk-1477"]["ipa"] for t in by["pmb.898.25"]["tokens"] if t["surface"] == "Good"] == ["gɔd"]


def test_ashoka_rock_edict_13():
    """Ashoka's thirteenth edict from Shahbazgarhi: the script row is made from the transliteration, and the fuller form
    behind the sound may only add length, a doubled consonant or a nasal, each on a stated ground."""
    from weft import ashokan as a
    say = lambda w: a.phonemize(w)["ipa"]
    assert [say(w) for w in ("dhrama", "laddhā", "Kaliṁgeshu", "taṁ")] == ["dʱɾɐ.mɐ", "lɐd.dʱaː", "kɐ.liŋ.ɡeː.ʂu", "tɐ̃"]
    assert say("meññati") == "meɲ.ɲɐ.ti" and say("Yona") == "joː.nɐ"          # e and o are short before two consonants
    assert say("ajja") == "ɐd.dʑɐ" and say("nikkramaṇaṁ") == "nik.kɾɐ.mɐ.ɳɐ̃"      # a held j; r goes with the stop before it
    # the script row: a group of consonants is joined, a vowel at the start has its carrier, 4 is four strokes
    assert a.to_kharoshthi("dhrama")[0] == "\U00010A22\U00010A3F\U00010A2A\U00010A28"
    assert a.to_kharoshthi("ayi")[0] == "\U00010A00\U00010A29\U00010A01" and a.to_kharoshthi("4")[0] == "\U00010A40" * 4
    # the sensors: length, doubling and a nasal may be added; a letter may not be moved or changed
    assert a.fits("ladha", "laddhā") and a.fits("ichhati", "ichchhati") and a.fits("kaliga", "kaliṁgā")
    assert not a.fits("dhrama", "dharma") and not a.fits("taṁ", "ta")
    grp = {"vocalization": {"laddho": "a ground"}}
    assert a.token_fields("ladho", {"n": "laddho"}, grp)[1] == []
    assert [f[0] for f in a.token_fields("ladho", {"n": "laddhō"}, grp)[1]] == ["vocalization-letters-differ", "vocalization-without-basis"]
    lines = yaml.safe_load((REPO / "texts/ashoka-rock-edict-13/gen/sections.yaml").read_text())["lines"]
    toks = [t for l in lines for t in l["tokens"]]
    by = {l["id"]: l for l in lines}
    assert len(lines) == 46 and len(toks) == 376 and all(t["script"] for t in toks)
    assert by["re13.war.1"]["text"].startswith("[aṭha]-vasha-a[bhis]ita[sa] [Devana]pri[a]sa")
    assert [t["surface"] for t in by["re13.conquest.29"]["tokens"][::2]] == ["Turamaye", "Aṁtikini", "Maka", "Alikasudaro"]
    assert [l["ref"] for l in lines if l.get("ref")] == [f"rock line {n}" for n in range(1, 13)]
    assert {t["conf"]["sound"] for t in toks} == {0.3, 0.5}
    r = check.run(REPO, "ashoka-rock-edict-13")
    assert r["ok"], r["problems"]


def test_readme_counts_the_works():
    """The README's totals are those of the manifests, so a new work cannot leave them stale."""
    ones = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
    tens = dict(zip(range(2, 10), "twenty thirty forty fifty sixty seventy eighty ninety".split()))
    say = lambda n: ones[n] if n < 20 else tens[n // 10] + (f"-{ones[n % 10]}" if n % 10 else "")
    is_ = [yaml.safe_load(p.read_text())["extent"]["is"] for p in (REPO / "texts").glob("*/manifest.yaml")]
    readme = " ".join((REPO / "README.md").read_text().split())
    n = len(is_)
    assert 100 < n < 200 and f"One hundred and {say(n - 100)} works built" in readme, n
    pill = re.search(r"complete work \((\d+) works.*?a hymn: (\d+) works\) or excerpt \((\d+) works", readme)
    assert [int(x) for x in pill.groups()] == [is_.count("whole"), is_.count("section"), is_.count("excerpt")]


def test_changelog_entries_are_whole():
    """A merge once left the tail of one entry under another: no line that starts in mid-sentence may
    follow the end of a sentence, every heading follows a blank line, and no conflict mark is left."""
    text = (REPO / "CHANGELOG.md").read_text()
    lines = text.split("## Unreleased", 1)[1].split("\n## ", 1)[0].splitlines()
    assert [b for a, b in zip(lines, lines[1:]) if (a.endswith(".") or not a.strip()) and b[:1].islower()] == []
    assert not re.search(r"[^\n]\n### ", text) and not re.search(r"^(<{7}|={7}|>{7})", text, re.M)


def test_latin_vowels_are_long_before_nct_ns_and_nf():
    """A vowel is long in classical Latin before nct, ns and nf (sānctus, mōns, īnferus), so no table of lengths has a short one there."""
    import re
    short = [(f.name, k, v) for f in sorted((REPO / "pipeline" / "weft" / "data").glob("lat_quantities*.yaml"))
             for k, v in (yaml.safe_load(f.read_text()) or {}).items() if isinstance(v, str) and re.search(r"[aeiouy](nct|ns|nf)", v.lower())]
    assert not short, short


def test_rashomon_text_ending_and_tokyo_1915():
    """Akutagawa's Rashōmon is whole, in the text of the 1917 book with its own last sentence; Tokyo speech of about 1915
    has a nasal g inside a word and whispered i and u, and leaves the modern scheme as it was."""
    from weft import japanese
    r = check.run(REPO, "akutagawa-rashomon")
    assert r["ok"], r["problems"]
    d = REPO / "texts" / "akutagawa-rashomon"
    g = yaml.safe_load((d / "gen" / "sections.yaml").read_text())
    text = {l["id"]: "".join(l["text"].split()) for l in g["lines"]}
    assert len(text) == 212 and sum(len(l["tokens"]) for l in g["lines"]) == 2690
    assert text["rash.1.1"] == "或日の暮方の事である。"
    assert text["rash.5.26"] == "下人は、既に、雨を冒して、京都の町へ强盜を働きに急いでゐた。――四年九月――"
    assert "默つてゐた。" in text["rash.3.9"] and "かう罵つた" in text["rash.4.6"]      # slips of the transcription, mended from the scan
    assert not any("silent" in s["respell"] for l in g["lines"] for t in l["tokens"] for s in t["sound"].values())
    assert sum(1 for l in g["lines"] if l.get("ref")) == 17                              # the pages of the book
    # Shaw's English stands whole, each sentence once and in order, and the last line has its own
    shaw = yaml.safe_load((d / "sense" / "shaw1930.yaml").read_text())["spans"]
    assert shaw[-1]["lines"][1] == "rash.5.26" and shaw[-1]["text"].endswith("into the streets of Kyōto to rob.")
    say = lambda kana, scheme: japanese.phonemize(kana, scheme)["respell"]
    for kana, tokyo, now in (("が", "nga", "ga"), ("ながい", "na-nga-i", "na-ga-i"), ("がいこく", "ga-i-ko-ku", "ga-i-ko-ku"),
                             ("ごろ・ごろ", "go-ro-go-ro", "go-ro-go-ro"), ("した", "shĭ-ta", "shi-ta"), ("きる", "ki-ru", "ki-ru"),
                             ("しって", "shĭt-te", "shit-te"), ("ひきとり", "hĭ-ki-to-ri", "hi-ki-to-ri"), ("くゎじ", "ka-ji", "ka-ji"),
                             ("つう", "tsū", "tsū"), ("きょう・ふ", "kyō-fu", "kyō-fu")):
        assert (say(kana, "tokyo-1915"), say(kana, "hepburn")) == (tokyo, now), kana
    assert japanese.phonemize("ながい", "tokyo-1915")["ipa"] == "na.ŋa.i"


def test_kafka_betrachtung_whole_and_prague_1912():
    """Kafka's first book is whole, in the text of the first printing; the Prague sound of about 1912 has a stop for g at the end
    of a syllable, a voiceless s at the start of a word and no murmured vowel, and leaves the other German schemes as they were."""
    from weft import german
    r = check.run(REPO, "kafka-betrachtung")
    assert r["ok"], r["problems"]
    d = REPO / "texts" / "kafka-betrachtung"
    g = yaml.safe_load((d / "gen" / "sections.yaml").read_text())
    text = {l["id"]: l["text"] for l in g["lines"]}
    assert len(text) == 436 and sum(len(l["tokens"]) for l in g["lines"]) == 5868
    assert {i.split(".")[1] for i in text} == {str(n) for n in range(19)}                  # the title page and eighteen pieces
    assert text["kb.16.3"] == "denn es gab keine Sporen, bis man die Zügel wegwarf, denn es gab keine Zügel,"
    assert text["kb.5.2"] == "„Ich weiß nicht“, rief ich ohne Klang „ich weiß ja nicht."       # no comma after Klang, as printed
    assert text["kb.1.30"].endswith("wenn Du nicht mitwillst“. —")
    assert sum(1 for l in g["lines"] if l.get("ref")) > 80                                  # the printed pages
    # the sentence of 228 words has one English sentence under its last line
    spans = yaml.safe_load((d / "sense" / "weft-editorial.yaml").read_text())["spans"]
    walk = next(s for s in spans if s["lines"] == ["kb.3.2", "kb.3.12"])
    assert walk["text"].count(".") == 1
    say = lambda w, scheme: german.word_ipa(w, scheme)[0]
    for w, prague, north in (("wenig", "ˈveː.nɪk", "ˈveː.nɪç"), ("Tag", "ˈtaːk", "ˈtaːx"), ("sie", "siː", "ziː"), ("Hause", "ˈhaʊ.zɛ", "ˈhaʊ.zə"),
                             ("leben", "ˈleː.bm\u0329", "ˈleː.bən"), ("Abend", "ˈaː.bn\u0329t", "ˈaː.bənt"), ("kommen", "ˈkɔ.mɛn", "ˈkɔ.mən"),
                             ("unser", "ˈʊn.zr\u0329", "ˈʊn.zər"), ("gesagt", "gɛ.ˈsaːkt", "gə.ˈzaːxt")):
        assert (say(w, "prague1912"), say(w, "northern")) == (prague, north), w


def test_japanese_particle_he_is_said_e():
    """The particle written へ, "to", is said e (ye in Edo about 1700), and fe only before the h row changed inside words."""
    from weft import japanese
    says = {s: japanese.phonemize("へ", s)["respell"] for s in ("hepburn", "genroku-1703", "heian-1008")}
    assert says == {"hepburn": "e", "genroku-1703": "ye", "heian-1008": "fe"}


def test_modern_greek_of_1911():
    """The scheme alexandria-1911, rule by rule, in single words; ι̯ is an ι that makes no syllable."""
    want = {"Ἰθάκη": "i.ˈθa.ci", "βγεῖς": "ˈvʝis", "εὔχεσαι": "ˈef.çe.se", "πνεῦμα": "ˈpnev.ma", "Κύκλωπας": "ˈci.klo.pas", "ἐμπορεῖα": "em.bo.ˈri.a",
            "μπαίνεις": "ˈbe.nis", "πάντα": "ˈpan.da", "συγκίνησις": "siɲ.ˈɟi.ni.sis", "σπουδασμένους": "spu.ða.ˈzme.nus", "περιπέτειες": "pe.ri.ˈpe.ti.es",
            "πραγμάτει̯ες": "praɣ.ˈma.tjes", "χρόνι̯α": "ˈxro.ɲa", "κοράλλι̯α": "ko.ˈra.ʎa", "γι̯ὰ": "ʝa", "πρωϊ̯ὰ": "pro.ˈʝa", "πτωχικὴ": "pto.çi.ˈci", "τὸν": "ton"}
    assert {w: greek.phonemize(w, greek.MODERN)["ipa"] for w in want} == want
    say = lambda line: greek.connected_modern([{"surface": w, "sound": {greek.MODERN: greek.phonemize(w, greek.MODERN)}} for w in line.split()])[0][greek.MODERN]["ipa"]
    assert say("στὸν πηγαιμὸ") == "stom‿bi.ʝe.ˈmo" and say("στὴν ψυχή σου") == "stim‿bzi.ˈçi‿su" and say("δὲν τοὺς κουβανεῖς") == "ðen‿dus‿ku.va.ˈnis"
    assert say("τοὺς Λαιστρυγόνας") == "tuz‿le.stri.ˈɣo.nas" and say("κ’ ἔβενους") == "c‿ˈe.ve.nus" and say("στὸν δρόμο") == "ston‿ˈðro.mo"


def test_cavafy_ithaka_and_its_links_to_homer():
    """The whole poem, as the page of 1911 prints it, and every link to a line of the Odyssey lands on the line that names what the note speaks of."""
    from weft.build import assemble
    r = check.run(REPO, "cavafy-ithaka")
    assert r["ok"], r["problems"]
    d = assemble(REPO / "texts" / "cavafy-ithaka")
    by = {l["id"]: l for l in d["lines"]}
    assert len(by) == 36 and sum(len(l["tokens"]) for l in by.values()) == 237
    assert by["ith.4.31"]["text"] == "Ἡ Ἰθάκη σ’ ἔδωσε τ’ ὡραῖο ταξεῖδι." and by["ith.5.36"]["text"] == "ἤδη θὰ τὸ κατάλαβες ἡ Ἰθάκες τὶ σημαίνουν."
    links = {l["href"].split("#")[1]: l for n in d["notes"] for l in n.get("see_links", [])}
    assert all(l["href"].startswith("homer-odyssey.html#od.") for l in links.values()) and links["od.9.106"]["title"] == "Odyssey 9.106"
    homer = {}
    for k in {i.split(".")[1] for i in links}:
        homer.update(re.findall(r"(?m)^- id: (\S+)\n(?:  .*\n)*?  text: (.*)$", (REPO / f"texts/homer-odyssey/gen/book{int(k):02}.yaml").read_text()))
    names = {"od.1.18": "Ἰθάκην", "od.10.82": "Λαιστρυγονίην", "od.9.106": "Κυκλώπων", "od.1.20": "Ποσειδάωνος", "od.9.528": "Ποσείδαον", "od.15.415": "Φοίνικες", "od.13.272": "Φοίνικας",
             "od.14.288": "Φοῖνιξ", "od.15.460": "ἠλέκτροισιν", "od.18.296": "ἠλέκτροισιν", "od.14.286": "Αἰγυπτίους", "od.4.127": "Αἰγυπτίῃς", "od.9.27": "τρηχεῖʼ"}
    assert set(names) <= set(links) and [i for i, w in names.items() if w not in homer[i]] == []


def test_german_vowel_lengths_that_were_wrong():
    """Words whose vowel length or ch was wrong in the shared word list until January 2027; the rest of the list is still to be compared with a dictionary."""
    from weft import german
    for word, ipa in {"machen": "ˈmax.ən", "solche": "ˈzɔlç.ə", "werde": "ˈveːɐ.də", "natürlich": "na.ˈtyːɐ.lɪç", "Mädchen": "ˈmɛːt.çən",
                      "Energie": "e.nɛʁ.ˈɡiː", "Prinzip": "pʁɪn.ˈtsiːp", "Tatsache": "ˈtaːt.zax.ə", "Relativität": "ʁe.la.ti.vi.ˈtɛːt"}.items():
        assert german.word_ipa(word, "modern")[0].replace("g", "ɡ") == ipa


def test_quiroga_tortuga_and_the_river_plate_of_1918():
    """Quiroga's La tortuga gigante is whole, in the text of the 1918 book with its own slip on page 8; the River Plate scheme has seseo, the s of
    measure for y and ll and a breath for s before a consonant, and the older Spanish schemes stay as they were."""
    from weft import spanish
    r = check.run(REPO, "quiroga-selva")
    assert r["ok"], r["problems"]
    d = REPO / "texts" / "quiroga-selva"
    g = yaml.safe_load((d / "gen" / "sections.yaml").read_text())
    by = {l["id"]: l for l in g["lines"]}
    assert len(by) == 168 and sum(len(l["tokens"]) for l in by.values()) == 1709
    assert by["tort.1.1"]["text"] == "Había una vez un hombre que vivía en Buenos Aires,"
    slip = by["tort.3.6"]["tokens"][-1]
    assert slip["surface"] == "enfermó" and slip["sound"]["rioplata-1918"]["ipa"] == "enˈfeɾ.mo"     # printed so, sounded as it was meant
    assert [l["ref"] for l in g["lines"] if l.get("ref")] == [f"p. {n}" for n in range(5, 16)]
    liv = yaml.safe_load((d / "sense" / "livingston1922.yaml").read_text())["spans"]
    assert liv[0]["lines"][0] == "tort.1.1" and liv[-1]["lines"][1] == "tort.6.21" and liv[-1]["text"].endswith("and that’s the man!")

    def say(word, scheme, nxt="p"):
        return spanish.phonemize(word, scheme, etok={"n": word, "next": nxt})["ipa"]
    want = {("lluvia", "c"): "ˈʒu.bja", ("yuyitos", "c"): "ʒuˈʒi.toh", ("yuyitos", "v"): "ʒuˈʒi.tos", ("luz", "p"): "ˈlus", ("luz", "c"): "ˈluh",
            ("estaba", "c"): "ehˈta.ba", ("trescientas", "p"): "tɾeˈsjen.tas", ("gigante", "p"): "xiˈgan.te", ("solamente", "c"): "ˈso.laˈmen.te"}
    assert {k: say(k[0], "rioplata-1918", k[1]) for k in want} == want
    assert say("caballo", "modern") == "kaˈba.ʝo" and say("luz", "modern", "c") == "ˈluθ"


def test_lorca_cante_jondo_first_edition_and_granada_1931():
    """Two parts of Poema del cante jondo as the first edition of 1931 prints them, with its line breaks and its slip on page 25; the scheme of Granada
    has seseo, a breath for j and for s at the end of a syllable, and leaves the other Spanish schemes as they were."""
    from weft import spanish
    r = check.run(REPO, "lorca-cante-jondo")
    assert r["ok"], r["problems"]
    g = yaml.safe_load((REPO / "texts" / "lorca-cante-jondo" / "gen" / "sections.yaml").read_text())
    by = {l["id"]: l for l in g["lines"]}
    assert len(by) == 150 and sum(len(l["tokens"]) for l in by.values()) == 512
    assert by["lor.1.8"]["text"] == "que se fué y no vino!" and by["lor.9.15"]["text"] == "Sólo queda"
    assert (by["lor.4.8"]["text"], by["lor.4.9"]["text"]) == ("Es inútil", "callarla.")              # two lines in 1931
    slip = by["lor.7.15"]["tokens"][2]
    assert by["lor.7.15"]["text"] == "tu dolor del cal y adelfa?" and slip["norm"] == "de"

    def say(word, scheme, nxt="p"):
        return spanish.phonemize(word, scheme, etok={"n": word, "next": nxt})["ipa"]
    want = {("los", "c"): "loh", ("los", "v"): "los", ("ríos", "p"): "ˈri.oh", ("naranjos", "v"): "naˈɾan.hos", ("gitana", "p"): "hiˈta.na", ("luz", "p"): "ˈluh",
            ("corazón", "p"): "ko.ɾaˈson", ("ascienden", "p"): "ahˈsjen.den", ("lluvia", "v"): "ˈʝu.bja"}
    assert {k: say(k[0], "granada-1931", k[1]) for k in want} == want
    assert say("naranjos", "rioplata-1918", "c") == "naˈɾan.xoh" and say("luz", "modern") == "ˈluθ"
