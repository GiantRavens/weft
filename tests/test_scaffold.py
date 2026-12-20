"""weft scaffold / pin / image / overlay: the building tools (docs/building.md)."""
from pathlib import Path

import pytest
import yaml

from weft import scaffold

REPO = Path(__file__).resolve().parents[1]


def test_expand_code_matches_the_havamal_grammar():
    e = scaffold.expand_code
    assert e("N.afp") == "NOUN|Case=Acc|Gender=Fem|Number=Plur"
    assert e("PN.gms") == "PROPN|Case=Gen|Gender=Masc|Number=Sing"
    assert e("A.nms.c") == "ADJ|Case=Nom|Degree=Cmp|Gender=Masc|Number=Sing"
    assert e("V.i3s.pr.neg") == "VERB|Mood=Ind|Number=Sing|Person=3|Polarity=Neg|Tense=Pres"
    assert e("AUX.i3s.pr") == "AUX|Mood=Ind|Number=Sing|Person=3|Tense=Pres"
    assert e("V.pp.nms") == "VERB|Case=Nom|Gender=Masc|Number=Sing|Tense=Past|VerbForm=Part"
    assert e("V.inf") == "VERB|VerbForm=Inf"
    assert e("V.imp2s") == "VERB|Mood=Imp|Number=Sing|Person=2|Tense=Pres"
    assert e("V.i1s.pr.m") == "VERB|Mood=Ind|Number=Sing|Person=1|Tense=Pres|Voice=Mid"
    assert e("P.ns1") == "PRON|Case=Nom|Number=Sing|Person=1"
    assert e("P.as3m") == "PRON|Case=Acc|Gender=Masc|Number=Sing|Person=3"
    assert e("P.ds3") == "PRON|Case=Dat|Person=3|Reflex=Yes"
    assert e("DEM.nms") == "PRON|Case=Nom|Gender=Masc|Number=Sing|PronType=Dem"
    assert e("POSS.ams") == "DET|Case=Acc|Gender=Masc|Number=Sing|Poss=Yes"
    assert e("D.fs") == "DET|Definite=Def|Gender=Fem|Number=Sing|PronType=Art"
    assert e("CC") == "CCONJ" and e("ADP") == "ADP"
    assert e("NOUN|Case=Nom") == "NOUN|Case=Nom"          # already UD: passed through
    assert e("ADP + PRON") == "ADP + PRON"
    with pytest.raises(ValueError):
        e("N.xyz")
    with pytest.raises(ValueError):
        e("Q.nms")


def test_expand_code_reproduces_a_committed_overlay():
    """Every morph string in the Hávamál 81-110 overlay is reachable from the compact grammar
    (the overlay was produced by it); spot-check a sample against the file."""
    text = (REPO / "texts/edda-havamal/curated/stanzas-81-110.yaml").read_text()
    assert 'hav.81.1.2: {lemma: "kveld", morph: "NOUN|Case=Dat|Gender=Neut|Number=Sing"' in text
    assert scaffold.expand_code("N.dns") == "NOUN|Case=Dat|Gender=Neut|Number=Sing"
    assert 'hav.81.2.3: {lemma: "brenna", morph: "VERB|Case=Nom|Gender=Fem|Number=Sing|Tense=Past|VerbForm=Part"' in text
    assert scaffold.expand_code("V.pp.nfs") == "VERB|Case=Nom|Gender=Fem|Number=Sing|Tense=Past|VerbForm=Part"


def test_parse_line_spec_metre_staves_and_note():
    metre, toks, note = scaffold.parse_line_spec("a g :: *Gáttir|doorways|gátt|N.nfp ;; allar,|all|allr|A.nfp | irregular")
    assert metre == "long line, a-verse · stave g · irregular" and note is None   # a verse note joins the metre
    assert [t["surface"] for t in toks] == ["Gáttir", "allar"]        # the print's punctuation is dropped: gen surfaces are bare
    assert toks[0]["stave"] and not toks[1]["stave"]
    assert toks[0]["morph"] == "NOUN|Case=Nom|Gender=Fem|Number=Plur"
    metre, toks, _ = scaffold.parse_line_spec("f sk :: skal|shall|skulu|AUX.i3s.pr")
    assert metre == "full line · staves sk"
    metre, toks, note = scaffold.parse_line_spec("Die|the|der|D.fs")        # prose: no metre
    assert metre is None and toks[0]["lemma"] == "der" and note is None
    metre, toks, note = scaffold.parse_line_spec("Die|the|der|D.fs | article, not the relative")
    assert metre is None and note == "article, not the relative"    # a prose note comes back for the caller to keep
    with pytest.raises(ValueError):
        scaffold.parse_line_spec("Die|the|der")


def _fake_work(tmp_path: Path, surfaces) -> Path:
    wd = tmp_path / "texts" / "fake-work"
    (wd / "gen").mkdir(parents=True)
    (wd / "manifest.yaml").write_text("work: fake-work\n")
    lines = [{"id": "fk.1.1", "tokens": [{"id": f"fk.1.1.{i}", "surface": s} for i, s in enumerate(surfaces, 1)]}]
    (wd / "gen" / "lines.yaml").write_text(yaml.dump({"work": "fake-work", "lines": lines}, allow_unicode=True))
    (wd / "gen" / "lines.run.yaml").write_text("run: {}\n")
    return wd


def test_overlay_expands_a_spec_and_refuses_a_mismatch(tmp_path, monkeypatch):
    from weft import paths
    monkeypatch.setattr(paths, "work_dir", lambda repo, work: tmp_path / "texts" / work)
    _fake_work(tmp_path, ["Gáttir", "allar"])
    spec = tmp_path / "spec.yaml"
    spec.write_text(yaml.dump({"by": "test", "date": "2026-10-05", "why": "test", "status": "draft",
                               "lines": {"fk.1.1": "a g :: *Gáttir|doorways|gátt|N.nfp ;; allar,|all|allr|A.nfp"}}, allow_unicode=True))
    r = scaffold.overlay(tmp_path, "fake-work", spec, "stanzas-1.yaml")
    assert r == {"wrote": "texts/fake-work/curated/stanzas-1.yaml", "lines": 1, "tokens": 2}
    out = yaml.safe_load((tmp_path / "texts/fake-work/curated/stanzas-1.yaml").read_text())
    assert out[0]["status"] == "draft" and out[0]["by"] == "test"
    s = out[0]["set"]
    assert s["fk.1.1"] == {"metre": "long line, a-verse · stave g"}
    assert s["fk.1.1.1"] == {"lemma": "gátt", "morph": "NOUN|Case=Nom|Gender=Fem|Number=Plur", "gloss": "doorways", "stave": True}
    assert s["fk.1.1.2"] == {"lemma": "allr", "morph": "ADJ|Case=Nom|Gender=Fem|Number=Plur", "gloss": "all"}
    # a prose line's note survives as a comment in the overlay, for the reviewer
    spec.write_text(yaml.dump({"lines": {"fk.1.1": "Gáttir|doorways|gátt|N.nfp ;; allar|all|allr|A.nfp | allr, not the noun"}}, allow_unicode=True))
    scaffold.overlay(tmp_path, "fake-work", spec, "prose.yaml")
    text = (tmp_path / "texts/fake-work/curated/prose.yaml").read_text()
    assert "    # fk.1.1: allr, not the noun\n" in text and "fk.1.1" not in yaml.safe_load(text)[0]["set"]
    # a surface that is not the text's: refused, nothing written
    spec.write_text(yaml.dump({"lines": {"fk.1.1": "Gáttir|doorways|gátt|N.nfp ;; allir|all|allr|A.nmp"}}, allow_unicode=True))
    with pytest.raises(SystemExit, match="does not match"):
        scaffold.overlay(tmp_path, "fake-work", spec, "bad.yaml")
    assert not (tmp_path / "texts/fake-work/curated/bad.yaml").exists()
    spec.write_text(yaml.dump({"lines": {"fk.9.9": "x|x|x|N"}}))
    with pytest.raises(SystemExit, match="not in gen"):
        scaffold.overlay(tmp_path, "fake-work", spec, "bad.yaml")


def test_reuse_map_reads_the_library_overlays():
    m = scaffold.reuse_map(REPO, ["edda-havamal"])
    assert m["ek"][0][:2] == ["ek", "PRON|Case=Nom|Number=Sing|Person=1"]
    assert all(len(v) <= 3 for v in m.values())


def test_scaffold_writes_manifest_and_edition_skeletons(tmp_path):
    files = scaffold.scaffold(tmp_path, "test-work", "non", title="A test", author="Nobody", unit="stanza")
    assert [f.name for f in files] == ["manifest.yaml", "edition.yaml"]
    m = yaml.safe_load(files[0].read_text())
    assert m["work"] == "test-work" and m["language"] == "non" and m["unit"] == "stanza-line"
    assert m["schemes"][0] == "old-norse"                       # the module's first scheme is the default (rule 8)
    assert m["treebank"] is None and m["edition"]["format"] == "weft-edition"
    assert m["predicted_gaps"] and m["sources_extra"] == []
    e = yaml.safe_load(files[1].read_text())
    assert e["work"] == "test-work" and e["sections"][0]["lines"][0]["tokens"] == [{"t": "TODO"}]
    for d in ("curated", "sense", "notes", "sources"):
        assert (tmp_path / "texts/test-work" / d).is_dir()
    with pytest.raises(SystemExit, match="exists"):
        scaffold.scaffold(tmp_path, "test-work", "non")
    with pytest.raises(SystemExit, match="no language module"):
        scaffold.scaffold(tmp_path, "other-work", "xx")


def test_resolve_wikisource_without_network():
    """A URL that already names a revision is pinned as it is; a non-Wikisource URL passes through."""
    raw, name, rev, title = scaffold.resolve_wikisource("https://fr.wikisource.org/w/index.php?title=Page:X.djvu/26&oldid=9467932")
    assert raw == "https://fr.wikisource.org/w/index.php?oldid=9467932&action=raw" and rev == 9467932 and title == "Page:X.djvu/26"
    raw, name, rev, title = scaffold.resolve_wikisource("https://archive.org/download/x/x_djvu.txt")
    assert raw == "https://archive.org/download/x/x_djvu.txt" and rev is None


def test_pin_records_a_source_in_the_manifest(tmp_path, monkeypatch):
    from weft import paths
    monkeypatch.setattr(paths, "work_dir", lambda repo, work: tmp_path / "texts" / work)
    monkeypatch.setattr(scaffold, "fetch", lambda url, timeout=60: b"Gattir allar\n")
    wd = tmp_path / "texts" / "fake-work"; wd.mkdir(parents=True)
    (wd / "manifest.yaml").write_text("work: fake-work\nedition: {format: weft-edition, file: edition.yaml}\n")
    r = scaffold.pin(tmp_path, "fake-work", "https://non.wikisource.org/w/index.php?title=Havamal&oldid=42", sid="ws-hav")
    assert r["saved"] == "texts/fake-work/sources/ws-hav.txt" and r["revision"] == 42 and r["manifest"] == "sources_extra"
    m = yaml.safe_load((wd / "manifest.yaml").read_text())
    assert m["sources_extra"][0]["url"] == "https://non.wikisource.org/w/index.php?oldid=42&action=raw"
    assert m["sources_extra"][0]["sha256"] == scaffold.sha256(b"Gattir allar\n")
    # pinning the same id again replaces the record rather than duplicating it
    scaffold.pin(tmp_path, "fake-work", "https://non.wikisource.org/w/index.php?title=Havamal&oldid=42", sid="ws-hav")
    assert len(yaml.safe_load((wd / "manifest.yaml").read_text())["sources_extra"]) == 1
    # --edition sets the edition record instead
    r = scaffold.pin(tmp_path, "fake-work", "https://example.org/text.txt", sid="ed", edition=True)
    m = yaml.safe_load((wd / "manifest.yaml").read_text())
    assert r["manifest"] == "edition" and m["edition"]["file"] == "sources/ed.txt" and m["edition"]["sha256"] == r["sha256"]


def test_heimskringla_wikitext_to_stanza_text_and_speakers(tmp_path):
    from weft.draft import stanza_blocks, stanza_lines, stanza_speakers
    wikitext = ("{| table |}\n<center>'''Vafþrúðnismál'''</center>\n\n\nÓðinn kvað:\n\n::1.\n::\"Ráð þú mér nú, Frigg,\n::alls mik fara tíðir\n::&nbsp;\n"
                "Frigg kvað:\n\n::2.\n::\"Heima letja\n::ek mynda Herjaföðr\n::&nbsp;\n\n::3.\n::Fór þá Óðinn\n\n{{DEFAULTSORT:Vaftrudnismal}}\n[[Kategori:Den eldre Edda]]\n")
    env = '{"parse": {"wikitext": {"*": ' + __import__("json").dumps(wikitext) + '}}}'
    txt = scaffold.wikitext_to_stanza_text(env.encode()).decode()
    assert txt == 'Óðinn kvað:\n1.\n"Ráð þú mér nú, Frigg,\nalls mik fara tíðir\n\nFrigg kvað:\n\n2.\n"Heima letja\nek mynda Herjaföðr\n\n3.\nFór þá Óðinn\n'
    assert scaffold.wikitext_to_stanza_text(wikitext.encode()) == txt.encode()      # bare wikitext too
    p = tmp_path / "s.txt"; p.write_text(txt)
    assert stanza_lines(p, [1, 2, 3]) == {1: ['"Ráð þú mér nú, Frigg,', "alls mik fara tíðir"], 2: ['"Heima letja', "ek mynda Herjaföðr"], 3: ["Fór þá Óðinn"]}
    assert stanza_speakers(p) == {1: "Óðinn kvað", 2: "Frigg kvað"}                # stanza 3 is narrative: no speaker
    # a stanza split by a blank line keeps its second half (Lokasenna 23, 33: pin 72); a speaker label,
    # a prose line leading into speech and a separator end the stanza and are returned as loose text
    p.write_text('1.\n"Veiztu, ef ek gaf,\nátta vetr\n\nkýr mólkandi ok kona,\nok hugða ek þat args aðal."\n\n'
                 'Hann tók við horni ok drakk af:\n\n2.\nFór þá Óðinn\n\n---------\n\nLoki kvað:\n\n3.\nein lína\n')
    st, loose = stanza_blocks(p)
    assert st[1] == ['"Veiztu, ef ek gaf,', "átta vetr", "kýr mólkandi ok kona,", 'ok hugða ek þat args aðal."']
    assert st[2] == ["Fór þá Óðinn"] and st[3] == ["ein lína"]
    assert loose == ["Hann tók við horni ok drakk af:", "---------", "Loki kvað:"]
    with pytest.raises(SystemExit, match="stanza marker"):
        scaffold.wikitext_to_stanza_text(b"no poem here")


def test_resolve_heimskringla_offline():
    api, name, rev, title, page = scaffold.resolve_heimskringla("https://heimskringla.no/index.php?title=Vaf%C3%BEr%C3%BA%C3%B0nism%C3%A1l&oldid=65548")
    assert api == "https://heimskringla.no/api.php?action=parse&oldid=65548&prop=wikitext&format=json" and rev == 65548
    assert page.endswith("oldid=65548") and name.endswith("revision 65548")
    assert scaffold.resolve_heimskringla("https://archive.org/x.txt")[2] is None


def test_parse_line_spec_refuses_a_lemma_with_punctuation():
    """A template slip (replace hitting the lemma field) is the known class; the parser is its sensor."""
    with pytest.raises(ValueError, match="carries punctuation"):
        scaffold.parse_line_spec('logi?"|flame|logi?"|N.nms')
    with pytest.raises(ValueError, match="carries punctuation"):
        scaffold.parse_line_spec("logi,|flame|logi,|N.nms")
    assert scaffold.parse_line_spec("verðr-at|comes-not|verða|V.i3s.pr.neg")[1][0]["lemma"] == "verða"


def test_pin_stem_keeps_the_page_number_of_a_long_title():
    """Wikisource Page: titles of one book differ only after the slash; a cut at 40 characters lost it (2026-10-30)."""
    s = scaffold._stem
    a, b = s("Page:De Gouges - Les Droits de la femme, 1791.djvu/14"), s("Page:De Gouges - Les Droits de la femme, 1791.djvu/15")
    assert a.endswith("-14") and b.endswith("-15") and len(a) <= 40
    assert s("Hávamál") == "h-vam-l" and s("Short/title") == "short-title"


def test_strip_tags_drops_hidden_commons_markup():
    # Commons repeats the artist in a hidden span and hides Wikidata markup in a div; neither is text
    assert scaffold.strip_tags('Unknown author<span style="display: none;">Unknown author</span>') == "Unknown author"
    assert scaffold.strip_tags('8<sup>th</sup> century<div style="display: none;">date QS:P,+750-00-00T00:00:00Z/7</div>') == "8th century"


def test_resolve_wikisource_multilingual_host_offline():
    # multilingual Wikisource (Old Irish) has no language subdomain; it was once fetched as an HTML page
    raw, name, rev, _ = scaffold.resolve_wikisource("https://wikisource.org/w/index.php?title=Page:X.djvu/1&oldid=848297")
    assert raw == "https://wikisource.org/w/index.php?oldid=848297&action=raw" and rev == 848297
    assert scaffold.resolve_wikisource("https://fr.wikisource.org/w/index.php?oldid=5")[0] == "https://fr.wikisource.org/w/index.php?oldid=5&action=raw"


def test_scaffold_stanza_without_a_metre_source_is_a_section_of_stanzas(tmp_path):
    """pin 232: Dutch has no line_metre, so a stanza work is unit: section, section_noun: stanza."""
    files = scaffold.scaffold(tmp_path, "dutch-work", "nl", title="T", author="A", unit="stanza")
    m = yaml.safe_load(files[0].read_text())
    assert m["unit"] == "section" and m["section_noun"] == "stanza"
    m2 = yaml.safe_load(scaffold.scaffold(tmp_path, "it-work", "it", unit="stanza")[0].read_text())
    assert m2["unit"] == "stanza-line" and "section_noun" not in m2     # Italian computes metre


def test_one_broken_manifest_leaves_the_rest_of_the_library(tmp_path, capsys):
    """pin 234: an unparseable manifest is named with its line and left out; the others order."""
    from weft.build import library_order
    for w, y in (("good-a", 900), ("good-b", 100)):
        (tmp_path / "texts" / w).mkdir(parents=True)
        (tmp_path / "texts" / w / "manifest.yaml").write_text(f"work: {w}\nwritten:\n  year: {y}\n")
    (tmp_path / "texts" / "broken").mkdir()
    (tmp_path / "texts" / "broken" / "manifest.yaml").write_text("work: broken\ntitle: a: b: c\n")
    assert [m["work"] for m in library_order(tmp_path)] == ["good-b", "good-a"]
    err = capsys.readouterr().err
    assert "broken: manifest-unparseable: line 2" in err
