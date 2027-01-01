<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="art/weft-lockup-reverse.svg">
    <img alt="Weft" src="art/weft-lockup.svg" width="320">
  </picture>
</h1>

<p align="center"><strong><a href="https://weftlibrary.org/">Read the library</a></strong> · <a href="docs/about.md">About Weft, for readers and scholars</a> · <a href="docs/languages.md">Languages and pronunciation</a></p>

Living interlinear editions of classical texts. Every line of the source is stitched to
its sound, its literal word-for-word gloss, and one or more published translations,
with scholarly notes attached to the words themselves.

    Ἄνδρα     μοι      ἔννεπε,   Μοῦσα,   πολύτροπον,        ὃς     μάλα    πολλὰ
    AN-dra    moy      EN-ne-pe  MOO-sa   po-LÜ-tro-pon      hos    MA-la   pol-la
    man       for-me   tell      Muse     of-many-turns      who    very    many-things

    Tell me, O Muse, of that ingenious hero who traveled far and wide   (Butler, 1900)

The name: the weft is the thread carried back and forth across the warp. The source text is the warp;
sound, gloss and sense are the weft that turns it into cloth. Dedicated to Neith, goddess of the loom,
and to my mother.

## The four layers

| Layer   | What it is                                                | Source of truth              |
|---------|-----------------------------------------------------------|------------------------------|
| source  | the text in its own script, pinned to one edition         | Perseus / PROIEL / Menota    |
| sound   | pronunciation respelling, derived from IPA per scheme      | rules over the orthography   |
| gloss   | one English cell per source word, order preserved         | treebank lemma + lexicon     |
| sense   | published translations, any number, each attributed       | public domain editions       |

Later layers: metre, notes, audio. Layers are named, never numbered.

## Principles

- **Text as code.** Every passage is a YAML file under `texts/`, addressed by CTS URN, versioned in git.
- **Generated and curated never share a file.** `gen/` is regenerable by the pipeline. `curated/` is a sparse human overlay that wins on conflict and carries attribution.
- **Provenance on every field.** Each value says what produced it and how confident it is.
- **Translations are a list, not a slot.** Adding one costs one alignment pass.
- **Public and private builds from one codebase.** Your own material lives in `private/` (gitignored): licensed translations, your own annotations and notes, and whole private works. It appears only in your own build (`weft build all --private`); see `private/README.md`.
- **No framework.** The site is static HTML, CSS and JS that works offline and prints.

## Layout

    texts/<work>/manifest.yaml   what, from where, which schemes, predicted gaps
    texts/<work>/sources/        raw fetched files, hashed, never edited, never in git (weft acquire)
    texts/<work>/gen/            machine output, fully regenerable
    texts/<work>/curated/        human overlay, sparse, wins on conflict
    texts/<work>/notes/          harvested and authored commentary
    texts/<work>/about.yaml      what the work is: Wikipedia lead and Wikidata subjects (weft about)
    texts/<work>/curated/about.yaml  the same, by hand, where no article fits
        private/                     your own layer: licensed material and private works, never committed
    pipeline/                    the lifecycle steps as CLI commands
    site/                        renderer
    docs/                        about (for readers), languages, lifecycle, schema; about and languages
                                 are also built into the site as about.html and languages.html

## Viewing

The library is published to GitHub Pages on every push to `main`, at its own domain:
<https://weftlibrary.org/> (the older address giantravens.github.io/weft redirects there). The workflow in `.github/workflows/pages.yml` runs the
tests, builds every work with `weft build all`, and deploys `site/build/`. It needs no source
files, because the build reads only what is committed.

The library is searchable at `search.html`: a word in any of its languages or in English, a name, or a
subject. An English word lists the source words glossed by it across the languages ("god" finds
אֱלֹהִים, θεός, deus, Gott and nṯr), a source word is found without its accents, and every result
links to its line.

Each page is also a single self-contained file. `site/build/<work>.html` opens from disk with no
server, so a page or the whole folder can be sent as an attachment.

## Downloads

Each finished major work, and two collections, can be downloaded as an EPUB from its page on
[weftlibrary.org](https://weftlibrary.org/). The books are built at deploy time by `weft epub`
([docs/building.md](docs/building.md)); they are not stored in this repository.

## Quickstart

    uv venv && uv pip install -e .
    .venv/bin/weft acquire homer-odyssey    # lists each source and its license; nothing downloads yet
    .venv/bin/weft acquire homer-odyssey --accept-licenses   # fetch, verify sha256 against the manifest
    .venv/bin/weft draft homer-odyssey      # text, lemma, morph, sound -> gen/, telemetry -> gen/*.run.yaml
    .venv/bin/weft check homer-odyssey      # selftest: every token has every layer, every reference resolves
    .venv/bin/weft build homer-odyssey      # -> site/build/homer-odyssey.html, opens from file://
    .venv/bin/weft build homer-odyssey --private   # adds licensed translations from private/
    .venv/bin/weft say πολύτροπον ψυχὴν      # phonemize words in every scheme

## Status

One hundred and fifty-two works built across thirty-four languages, oldest first in the library:

| Work | Passage | Schemes | Translations |
|---|---|---|---|
| Pyramid Texts of Unas, PT 273 | columns 496-509, the opening of the 'Cannibal Hymn' | Old Egyptian (conjectural), Egyptological convention; hieroglyphs generated | Breasted 1912, Topmann (TLA, German), Weft editorial; Faulkner 1969 and Allen 2005 cited |
| Enheduanna, Temple Hymn 5 | the E-šumeša of Ninurta at Nippur, 19 lines | Sumerian (conjectural, after Jagersma), Assyriological convention; cuneiform generated | Weft editorial; Sjöberg and Bergmann 1969, ETCSL, Meador 2009, Helle 2023 cited |
| The Tale of Sinuhe | five passages of papyrus Berlin P 3022, 104 lines: the flight, his welcome in Retenu, his prayer, the king's letter and its arrival; gloss and corrections to the TLA's grammar by one model pass, checked by another (draft) | Middle Egyptian (conjectural), Egyptological convention; hieroglyphs generated | Gardiner 1916, Feder (TLA, German) |
| The Man Weary of Life, his four songs | lines 85 to 155 of papyrus Berlin P 3024: the four songs whole, every stanza of a song opening with the same line, and the ba's answer; 110 verses; gloss by one model pass, checked by another (draft) | Middle Egyptian (conjectural), Egyptological convention; hieroglyphs generated | Erman 1927 in Blackman's English, Dils (TLA, German) |
| Laws of Hammurabi, prologue | column I, lines 1-53 | Old Babylonian (reconstructed), classroom Akkadian; cuneiform row generated | Harper 1904, King 1910 |
| Rigveda 1.1, Hymn to Agni | 9 verses | Vedic (with the pitch accent), modern Indian | Griffith 1896, Wilson 1850 |
| Homer, Iliad | the whole poem, all 24 books (611, 877, 461, 544, 909, 529, 482, 565, 709, 579, 847, 471, 837, 521, 746, 867, 761, 617, 424, 503, 611, 515, 897 and 804 lines), a page for each; the edition leaves out six of the numbered lines (9.458-461, 11.543 and 14.269); meter generated by a hexameter scanner | restored, Erasmian | Butler 1898, Lang, Leaf and Myers 1883 |
| Homer, Odyssey | the whole poem, all 24 books (444, 434, 497, 847, 493, 331, 347, 586, 566, 573, 640, 453, 440, 533, 557, 480, 606, 428, 604, 394, 434, 501, 371 and 548 lines), a page for each; the edition leaves out three of the numbered lines (10.456, 16.101 and 23.49); meter generated by a hexameter scanner | restored, Erasmian | Butler 1900, Butcher and Lang 1879 |
| Tyrtaeus, Elegies | the three long war elegies whole and five shorter fragments, 143 lines; meter generated by a hexameter and pentameter scanner; lemma, grammar and gloss hand-annotated (draft) | restored, Erasmian | Banks 1853 (prose) |
| Sappho, Poems and fragments | 32 fragments, 135 lines, in Wharton's text of 1908; meter for the Sapphic stanzas and the hexameters; lemma, grammar and gloss hand-annotated (draft) | restored, Erasmian | Wharton 1885 (prose) |
| Aeschylus, Persians | the whole play, 1,065 lines under the standard line numbers to 1076; spoken verses scanned, trimeters and trochaic tetrameters; grammar from the Perseus treebank; gloss, corrections and notes by one model pass, checked by another (draft) | restored, Erasmian | Smyth 1922 |
| Sophocles, Ajax | the whole play, 1,376 verses under the standard line numbers to 1420; spoken verses scanned by an iambic trimeter scanner; gloss and notes by hand (draft) | restored, Erasmian | Jebb 1904 |
| Sophocles, Antigone | the whole play, 1,257 verses under the standard line numbers to 1353; spoken verses scanned by an iambic trimeter scanner; gloss and notes by one model pass, checked by another (draft) | restored, Erasmian | Jebb 1904 |
| Sophocles, Philoctetes | the whole play, 1,474 printed lines under the standard line numbers to 1471; spoken verses scanned; grammar from an automatic parse, with every word read and corrected; gloss, corrections and notes by one model pass, checked by others (draft) | restored, Erasmian | Jebb 1904 |
| Herodotus, Thermopylae | Histories 7.101-105 and 7.201-233, a section of a longer work: Xerxes and Demaratus on the Spartans, then the whole battle; meter on the oracle and the epitaphs; lemma, grammar, gloss and notes by one model pass, checked by another, without a treebank (draft) | restored without h (Ionic), Erasmian | Macaulay 1890 |
| Thucydides, History | 2.34-46, Pericles' Funeral Oration, and 5.84-116, the Melian Dialogue, each whole: two sections of a longer work, with the standard chapter and section numbers and the speakers named as in the print; lemma, grammar, gloss and notes by one model pass, checked by another, without a treebank (draft) | restored, Erasmian | Smith 1919, Jowett 1900 |
| Aristotle, Metaphysics | the whole of A.1, 980a21-982a3 | restored, Erasmian | Taylor 1801, M'Mahon 1857 |
| Aristotle, Nicomachean Ethics | the whole of 1.1-2, 1094a1-b11 | restored, Erasmian | Chase 1847, Peters 1881 |
| Aristotle, Politics | the whole of 1.2, 1252a24-1253a39, the 'political animal' chapter | restored, Erasmian | Jowett 1885, Ellis 1776 |
| Plato, Apology of Socrates | the whole work, 17a-42a: the defense, the speech on the penalty and the last words to the court, with the Stephanus numbers beside the lines and the speakers named in the talk with Meletus; lemma, grammar, gloss and notes by one model pass, checked by another, without a treebank (draft) | restored, Erasmian | Fowler 1914, Jowett 1892 |
| Plato, Republic | book 7, 514a-541b: the cave and the education of the rulers | restored, Erasmian | Jowett 1888, Davies and Vaughan 1852 |
| Genesis (Bereshit) | 1:1-2:3, the creation account | Tiberian, modern Israeli | JPS 1917, Geneva 1599, King James 1611 |
| The Shema (Deuteronomy 6:4-9) | the first paragraph, 'Hear, O Israel' | Tiberian, modern Israeli | JPS 1917, Geneva 1599, King James 1611 |
| Daniel 5: Belshazzar's feast | the whole chapter (Hebrew numbering, 30 verses), in Biblical Aramaic | Tiberian, modern reading | JPS 1917, Geneva 1599, King James 1611 |
| The Elephantine petition (407 BC) | the whole petition and the memorandum of the answer (Cowley 30 and 32, 41 papyrus lines), in Official Aramaic | reconstructed 5th c. BC (vowels supplied, conjectural) | Cowley 1923 |
| The Cyrus Cylinder (soon after 539 BC) | all that survives, 45 lines and a scribe's note, with the breaks marked; lemma from Oracc, corrected; grammar and gloss by one model pass, checked by another (draft) | Babylonian of the 6th century BC (approximate), classroom Akkadian; cuneiform row generated | Rogers 1912 (lines 1 to 36 and a few words), Novotny (ARIo) |
| Ashoka, Rock Edict 13 (about 256 BC) | the whole edict as it stands on the rock at Shahbazgarhi, 12 lines on the rock in 46 numbered clauses, in the Prakrit of the north-west, with a generated Kharoshthi row; lemma, grammar, gloss and notes by one model pass, checked by another, without a treebank (draft) | reconstructed 3rd c. BC (long vowels and doubled consonants supplied, conjectural) | Hultzsch 1925 |
| Gospel of John | 1:1-18, the prologue | Koine, Erasmian | Tyndale 1534, Geneva 1599, King James 1611 |
| The Beatitudes (Matthew 5:3-12) | 10 verses | Koine, Erasmian | Tyndale 1534, Geneva 1599, King James 1611 |
| 1 Corinthians 13 | the whole chapter | Koine, Erasmian | Tyndale 1534, Geneva 1599, King James 1611 |
| Private letters from Roman Egypt | five letters on papyrus, each whole as it survives: Theon to his father (P. Oxy. 119), Apion to his father (BGU 423), Antonius Longus to his mother (BGU 846), Hilarion to Alis (P. Oxy. 744), Irene to friends in mourning (P. Oxy. 115), from Milligan's edition of 1910; lemma, grammar and gloss annotated by a model (draft) | Koine, Erasmian | Milligan 1910 |
| The Nicene-Constantinopolitan Creed | the exposition of the 150 fathers (381), the conciliar text in the plural | Koine of 381, Erasmian | Schaff 1877 |
| The Kaddish (Mourner's Kaddish) | the whole prayer, Ashkenazi weekday text, in Jewish Aramaic with closing lines in Hebrew | Tiberian values (approximate), modern Israeli | Singer 1904 |
| Catullus, Poems | 25 whole poems, 324 lines, in the order of the manuscripts: hendecasyllables, limping iambics, Sapphic stanzas and elegiac couplets | classical, ecclesiastical | Cornish 1913, Weft editorial (16 and 58) |
| Sulpicia, Elegies ([Tibullus] 3.13-18) | complete: all six elegies, 40 lines, in elegiac couplets | classical, ecclesiastical | Postgate 1913 |
| Virgil, Aeneid | books 1 to 6, whole, 4,755 lines: the storm, Carthage and Dido; the fall of Troy; the wanderings; the love and death of Dido; the funeral games; the world of the dead; meter generated by a hexameter scanner, with every vowel length checked against the verse; grammar from the Harrington Trees treebank, corrected, and new for all 718 lines of book 3 and all 871 of book 5 and for the 646 of book 2, the 496 of book 4 and the 739 of book 6 that the treebank leaves out; gloss, corrections and notes by one model pass, checked by another (draft) | classical, ecclesiastical | Mackail 1885, Williams 1910 |
| Ovid, Metamorphoses | the whole of book 1, 779 lines | classical, ecclesiastical | Golding 1567, More 1922 |
| Res Gestae Divi Augusti | complete: the heading and all 35 chapters | classical (Rome under Augustus), ecclesiastical | Fairley 1898, Shipley 1924 |
| Yijing (I Ching), the Zhouyi | all 64 hexagrams: names, judgments and line statements; a three-coin casting panel | Old Chinese (Baxter-Sagart), Tang, Mandarin | Legge 1882; Wilhelm and Baynes 1950 cited |
| Sunzi, The Art of War | complete: all 13 chapters | Old Chinese (Baxter-Sagart), Tang, Mandarin | Giles 1910, Calthrop 1908 |
| Daodejing (Laozi) | complete: all 81 chapters | Old Chinese (Baxter-Sagart), Tang, Mandarin | Legge 1891, Chalmers 1868 |
| Writing on the walls of Pompeii | 60 graffiti and painted notices from *Corpus Inscriptionum Latinarum* IV, 279 lines, each whole as far as it can be read: greetings, love, quarrels, elections, inns, games, work, school and the last days; lemma, grammar, gloss and notes by one model pass, checked by another, without a treebank (draft) | classical (approximate for the everyday speech of Pompeii) | Weft translation (a model's draft) |
| Letters from Vindolanda | seven ink tablets from the Roman fort (Tab. Vindol. 291, 292, 310, 311, 344, 164 and 346), written about 100, among them Claudia Severa's birthday invitation; lemma, grammar and gloss annotated here without a treebank (draft) | classical (approximate for soldiers from the Low Countries in Britain) | Weft translation (a model's draft) |
| The Gospel of Mark in Sahidic Coptic | 1:1-20 | Sahidic (approximate, 4th-5th c.), Bohairic church reading | Horner 1911 (from the Coptic), King James 1611 |
| Epictetus, Enchiridion | complete: all 53 chapters | Koine, restored, Erasmian | Long 1877, Higginson 1865 |
| Marcus Aurelius, Meditations | complete: all 12 books | Koine, restored, Erasmian | Long 1862, Casaubon 1634 |
| The Passion of Perpetua and Felicity | complete: all 21 chapters, with the prison diary Vibia Perpetua wrote at Carthage about 203; lemma, grammar and gloss annotated here without a treebank (draft) | classical (approximate for Carthage), ecclesiastical | Wallis 1885, Bindley 1900 (shortened) |
| Völuspá (Poetic Edda) | complete, stanzas 1-66 | Old Norse, modern Icelandic | Bellows 1923, Thorpe 1866 |
| Hávamál (Poetic Edda) | all 164 stanzas: the guest's wisdom, Odin's loves, the counsels to Loddfáfnir, the Rúnatal and the eighteen charms | Old Norse, modern Icelandic | Bellows 1923, Thorpe 1866 |
| Vafþrúðnismál (Poetic Edda) | all 55 stanzas: Odin's contest of knowledge with the giant Vafþrúðnir, from the making of the world from Ymir to the question no one but Odin can answer | Old Norse, modern Icelandic | Bellows 1923, Thorpe 1866 |
| Grímnismál (Poetic Edda) | all 54 stanzas: Odin between the fires in Geirröðr's hall names the halls of the gods, Valhöll, the world tree and himself | Old Norse, modern Icelandic | Bellows 1923, Thorpe 1866 |
| Lokasenna (Poetic Edda) | all 65 stanzas: Loki's flyting of the gods at Ægir's feast, each god answered in turn until Thor arrives | Old Norse, modern Icelandic | Bellows 1923, Thorpe 1866 |
| Þrymskviða (Poetic Edda) | complete, stanzas 1-32 | Old Norse, modern Icelandic | Bellows 1923, Thorpe 1866 |
| Fáfnismál (Poetic Edda) | complete, 44 stanzas and the prose links | Old Norse, modern Icelandic | Bellows 1923, Thorpe 1866 |
| Snorri, Gylfaginning (Prose Edda) | the whole text, 54 chapters with the verse Snorri quotes; lemma and morphology hand-annotated (draft) | Old Norse (about 1220), modern Icelandic | Brodeur 1916, Anderson 1880 |
| Li Bai, Quiet Night Thought | 4 lines | Tang, Mandarin, Cantonese | Cranmer-Byng 1909 |
| Tirukkural | chapter 1, kurals 1-10 | Old Tamil (reconstructed), modern | Pope 1886, Drew 1840 |
| The Kylver stone (G 88) | the earliest complete futhark, about 400 | Proto-Norse | Weft editorial reading |
| The golden horn of Gallehus (DR 12) | the maker's inscription, about 400 | Proto-Norse | Stephens 1884; Weft editorial reading |
| The Rök runestone (Ög 136) | the opening, about 800 | Old East Norse | Stephens 1884; Weft editorial reading |
| Beowulf | the whole poem, 3,184 lines in Harrison and Sharp's numbering, with their 43 section titles; lemma and morphology hand-annotated (draft) | late West Saxon | Gummere 1910, Morris and Wyatt 1895 |
| Cædmon's Hymn | complete, in two copies: the Northumbrian of the Moore Bede (about 737) and the West Saxon of Tanner 10 (10th century) | Old English, each copy in its own dialect | Brooke 1898 (Northumbrian copy), Weft editorial (draft) |
| Pangur Bán | complete, eight quatrains: the scholar and his cat (Reichenau Primer, 9th century) | Old Irish (reconstructed, approximate) | Flower 1912, Meyer 1911, Stokes and Strachan 1903 |
| Y Gododdin | 4 stanzas: I, VIII and X, and the Arthur stanza | Middle Welsh of the manuscript (approximate) | Evans 1868 |
| Pa gur yv y porthaur | complete as it survives, 88 lines: Arthur, Cai and the gatekeeper | Middle Welsh (approximate) | Evans 1868 |
| Preiddeu Annwn | complete, 60 lines: Arthur's raid on the otherworld | Middle Welsh (approximate) | Williams 1868 |
| The Pillow Book of Sei Shōnagon | six passages, 82 lines, 1,027 words: the four seasons, hateful things, things that make the heart beat faster, two scenes with Empress Teishi, and how the book was written | the Kyoto court about 1008 (approximate), modern | Aston 1899 (parts), Waley 1928 (one passage; public domain in the US only), Weft editorial |
| The Diary of Murasaki Shikibu | the judgment of Izumi Shikibu, Akazome Emon and Sei Shōnagon, and what she says of herself after it: 11 paragraphs, 976 words, with one cut | the Kyoto court about 1008 (approximate), modern | Omori and Doi 1920, Weft editorial |
| Rubaiyat, quatrains attributed to Omar Khayyam | 6 quatrains | Early New Persian (about 1100), modern Persian | FitzGerald 1889, Heron-Allen 1899 |
| Marco Polo, on Cipangu (Japan) | the whole chapter, F text | Franco-Italian: French of about 1300, and an Italian reader's reading | Yule 1903, Marsden 1818 |
| Bede, Ecclesiastical History of the English People, book I, chapter 15 | the whole chapter: the coming of the Saxons in 449, the three peoples (Saxons, Angles, Jutes) and the turn against the Britons (731), in Plummer's text | Latin of 8th-century Northumbria, read with the classical values (approximate); ecclesiastical | Sellar 1907 |
| Bayeux Tapestry, the embroidered captions | complete: every caption, scenes 1 to 58; a picture of each scene | Anglo-Norman Latin (about 1070), classical | Fowke 1898, Bruce 1856 (partial) |
| The Rus' Primary Chronicle: the calling of the Varangians | annals 859-862 | Old East Slavic about 1100 (approximate), modern Russian reading | Cross 1930; Cross and Sherbowitz-Wetzor 1953 cited |
| The charters of Saer de Quincy, earl of Winchester | two grants: Gask to Brackley Hospital (1218-19) and Duglyn to Cambuskenneth (c. 1207-14) | Anglo-Latin (England, early 13th c.), classical | the 1908 and 1872 editors' English abstracts, Weft editorial |
| Birchbark letters from Novgorod | nine documents, about 1100 to 1420, each whole as far as it survives: Efrem, a woman to a man who did not come (752), Anna (531), the boy Onfim (199, 200, 202, 203), Mikita's proposal (377), Nastasya (49) | Old Novgorod (approximate), modern Russian reading | Weft editorial (draft) |
| Hebban olla vogala (about 1100) | the two Old Dutch lines of the pen trial in Bodley 340, fol. 169v, with the Latin beside it | odt1100 (first), classroom | Weft editorial (draft) |
| Charter of Liberties of Henry I | complete: the Worcestershire copy's address, fourteen chapters, witnesses (1100) | Anglo-Latin (England, 1100), classical | Cheyney 1901 (chapters 1-14), Weft editorial (address and witnesses) |
| Magna Carta | chapters 39-40 | Anglo-Latin (England, 1215), classical | McKechnie 1905, Bell 1910 |
| The Secret History of the Mongols | sections 1-10, the wolf and the doe to Alan Qo'a's sons; Ming transcription with its own word glosses | Middle Mongolian about 1250 (reconstructed) | Weft editorial, the Ming summary translation; de Rachewiltz 2015 cited |
| Willem, Van den vos Reynaerde | the prologue and the opening of the court, lines 1 to 97 | Middle Dutch of Flanders about 1260, classroom reading | Caxton 1481 (from line 41), editorial |
| Dante, Inferno 1 | the whole canto, 136 lines | Florentine (about 1307), modern Italian; lemma and form from UD Italian-Old | Longfellow 1867, Cary 1814 |
| Pero Vaz de Caminha, letter on the finding of Brazil | folios 1r-3r (1 May 1500): the salutation, the sighting of Monte Pascoal, the first men on the beach, the reef harbor, and the description of the people, with their lip-plugs and feather head-dress; the manuscript's spelling | Lisbon about 1500-1540, modern European, modern Brazilian | Weft editorial (draft); Greenlee 1938 cited |
| Columbus, letter of 1493 | the landfall and first description | Castilian of about 1492, modern Spanish | Major 1870, Quaritch 1893 |
| Quiroga, La tortuga gigante | the whole story, the first of the eight in Cuentos de la selva (Buenos Aires, 1918): 168 lines, 1,709 words | the River Plate about 1918 (Buenos Aires and Montevideo), modern Castilian | Weft editorial (draft); Livingston 1922 |
| García Lorca, Poema del cante jondo | the opening ballad of the three rivers and the whole Poema de la siguiriya gitana, seven poems, from the first edition (Madrid, 1931): 150 lines, 512 words | Granada about 1931 (approximate), modern Castilian | Weft editorial (draft) |
| Petrarch, Canzoniere 1 | sonnet, 14 lines | Florentine (about 1350), modern Italian | Nott in Bohn 1859, Higginson 1903; Auslander 1931 cited |
| Chaucer, The Canterbury Tales: General Prologue | the whole Prologue, 858 lines, from Skeat's text of 1894; lemma, grammar and gloss hand-annotated (draft) | London English (about 1390), with each line's syllable count | Tatlock and MacKaye 1912 (prose) |
| Chaucer, The Canterbury Tales: The Knight's Tale | the whole tale in its four parts, 2,250 lines (A 859-3108), from Skeat's text of 1894; lemma, grammar and gloss annotated by a model (draft); with the Prologue above and the Miller below, lines 1 to 3854 of Fragment A | London English (about 1390), with each line's syllable count | Tatlock and MacKaye 1912 (prose, a few lines left out or softened; the places are noted) |
| Chaucer, The Canterbury Tales: The Miller's Prologue and Tale | the whole prologue and tale, 746 lines (A 3109-3854), from Skeat's text of 1894; lemma, grammar and gloss hand-annotated (draft); the bawdy words glossed plainly | London English (about 1390), with each line's syllable count | Tatlock and MacKaye 1912 (prose, expurgated; the gaps are noted) |
| Chaucer, The Canterbury Tales: The Reeve's Prologue and Tale | the whole prologue and tale, 470 lines (A 3855-4324), from Skeat's text of 1894; lemma, grammar and gloss annotated by a model (draft); the two students' northern English sounded as northern; the coarse words glossed plainly | London English (about 1390), with northern forms, and with each line's syllable count | Tatlock and MacKaye 1912 (prose, expurgated; the gaps are noted) |
| Chaucer, The Canterbury Tales: The Cook's Prologue and Tale | the whole prologue and all that Chaucer wrote of the tale, 98 lines (A 4325-4422), from Skeat's text of 1894; lemma, grammar and gloss annotated by a model (draft); with the four pages above, the whole of Fragment A, the first 4,422 lines of the poem | London English (about 1390), with each line's syllable count | Tatlock and MacKaye 1912 (prose, softened in places; the places are noted) |
| Chaucer, The Canterbury Tales: The Wife of Bath's Prologue and Tale | the whole prologue and tale, 1,264 lines (D 1-1264), from Skeat's text of 1894; lemma, grammar and gloss annotated by a model (draft); the bawdy words glossed plainly | London English (about 1390), with each line's syllable count | Tatlock and MacKaye 1912 (prose, expurgated; the gaps are noted) |
| Chaucer, The Canterbury Tales: The Friar's Prologue and Tale | the whole prologue and tale, 400 lines (D 1265-1664), from Skeat's text of 1894; it follows the Wife of Bath's Prologue and Tale in Fragment III; lemma, grammar and gloss annotated by a model (draft) | London English (about 1390), with each line's syllable count | Tatlock and MacKaye 1912 (prose, one line left out and a few softened or changed); Weft editorial (draft), a plain translation of those lines |
| Chaucer, The Canterbury Tales: The Summoner's Prologue and Tale | the whole prologue and tale, 630 lines (D 1665-2294), from Skeat's text of 1894; with the Wife of Bath's and the Friar's, the whole of Fragment III, 2,294 lines; lemma, grammar and gloss annotated by a model (draft); the coarse words glossed plainly | London English (about 1390), with each line's syllable count | Tatlock and MacKaye 1912 (prose, expurgated: the gift and the squire's answer are left out); Weft editorial (draft), a plain translation of every line left out or softened |
| Chaucer, The Canterbury Tales: The Clerk's Prologue and Tale | the Prologue and the Tale, whole, 1,212 lines (E 1-1212) with the Envoy, and the seven lines of the Host's words, from Skeat's text of 1894; with the Merchant's Tale, the whole of Fragment IV; lemma, grammar and gloss annotated by a model (draft) | London English (about 1390), with each line's syllable count | Tatlock and MacKaye 1912 (prose, the Envoy in rhymed verse); Weft editorial (draft), a plain translation of the Envoy, the Host's stanza and a few lines softened or changed |
| Chaucer, The Canterbury Tales: The Merchant's Prologue, Tale and Epilogue | the Prologue, the Tale and the Epilogue, whole, 1,228 lines (E 1213-2440), from Skeat's text of 1894; lemma, grammar and gloss annotated by a model (draft); the coarse words glossed plainly | London English (about 1390), with each line's syllable count | Tatlock and MacKaye 1912 (prose, expurgated and softened); Weft editorial (draft), a plain translation of the 44 lines left out and of the softened ones |
| Chaucer, The Canterbury Tales: The Franklin's Prologue and Tale | the words of the Franklin and the Host, the Prologue and the Tale, whole, 952 lines (F 673-1624), from Skeat's text of 1894; lemma, grammar and gloss annotated by a model (draft) | London English (about 1390), with each line's syllable count | Tatlock and MacKaye 1912 (prose, softened in places; the main ones are noted) |
| Chaucer, The Canterbury Tales: The Pardoner's Prologue and Tale | the words of the Host, the Prologue and the Tale, whole, 682 lines (C 287-968), from Skeat's text of 1894; lemma, grammar and gloss annotated by a model (draft); the coarse words glossed plainly | London English (about 1390), with each line's syllable count | Tatlock and MacKaye 1912 (prose, softened in places; the places are noted) |
| Chaucer, The Canterbury Tales: The Nun's Priest's Prologue and Tale | the Prologue, the Tale and the Epilogue, whole, 696 lines (B 3957-4652, or VII 2767-3462), from Skeat's text of 1894; lemma, grammar and gloss annotated by a model (draft) | London English (about 1390), with each line's syllable count | Tatlock and MacKaye 1912 (prose, softened and cut in places; the places are noted) |
| Christine de Pizan, six pieces | 157 lines, 1,030 words: ballade 11 "Seulete suy", rondeau 7, a ballade on marriage, 44 lines of the God of Love's Letter (1399), stanzas 1-3 and 34-36 of the Poem of Joan of Arc (1429); syllables and rhymes counted | Paris about 1400 (approximate) | Butler 1907, Costello 1835, Hoccleve 1402, Fleming 1913 (each for one part), Weft editorial |
| Margery Brews, two valentines to John Paston | both letters whole (February 1477), with her mother's letter before them and the clerk Thomas Kela's after them, from Gairdner's edition of the Paston Letters (nos. 896 to 899); lemma, grammar and gloss annotated by a model (draft) | Norfolk English of 1477 (approximate) | Weft editorial (draft) |
| Pico della Mirandola, Oration on the Dignity of Man | opening and God's speech to Adam | Italian humanist Latin (1480s), classical | Greswell 1805 (partial), Weft editorial; Forbes 1948 and Caponigri 1956 cited |
| Alexander VI, the bull Inter caetera | 4 May 1493, complete: the address, Columbus's voyage, the grant and the line, the mandate, the closing clauses and the chancery notes | Latin of the papal chancery (Italian manner, 1493), classical | Davenport 1917, Blair and Robertson 1903 |
| Camões, Os Lusíadas | Canto I, stanzas 1-3, the proposition | Lisbon about 1540 (after Oliveira and Barros), modern European, modern Brazilian | Burton 1880; Mickle 1776 cited |
| Erasmus, The Praise of Folly | Folly's opening | Low Countries Latin (about 1500), classical | Wilson 1668, Kennett 1683 |
| Tale of the Heike, the opening | Gion shōja, 11 lines (vulgate text) | as recited about 1371, modern | Sadler 1918 (public domain in the US only), Weft editorial |
| Machiavelli, The Prince | the whole book: the dedication and all 26 chapters, from the 1814 edition | Florentine (about 1513), modern Italian | Marriott 1908, Ricci 1903 (lacks the end of chapter 13) |
| Luther's German Bible (1545) | John 1:1-14, Psalm 23 | East Central German of the 1540s, modern German | Tyndale 1534, Coverdale 1535, King James |
| Luther, the Ninety-five Theses | all 95, with the preamble | Latin as read in Saxony (about 1517), ecclesiastical, classical | Works of Martin Luther (Philadelphia, 1915) |
| More, Utopia | Book 1, the sheep that devour men | Tudor English Latin (about 1516), classical | Robinson 1551, Burnet 1684 |
| Wilhelmus van Nassouwe (the Wilhelmus), c. 1570 | all fifteen stanzas of the Geuzenliedboek of 1581 (Kuiper 1924, DBNL), 120 lines | h1596 (as the Geuzenliedboek was sung, approximate), modern | English Wikisource translation (CC BY-SA) |
| Plakkaat van Verlatinghe (1581): the preamble and the abjuration | the preamble (the prince's duty and the right to abandon a tyrant) and the abjuration clause, pages 2–3 and 9–10 of the Leiden print of 1581 | h1596 (Dutch of the States General at The Hague, 1581, approximate), modern | Thatcher 1901 (older anonymous English, public domain); Kossmann and Mellink 1974 (reference) |
| Linschoten, Itinerario: Japan | chapter 26, opening | Holland Dutch of about 1596, modern Dutch | Phillip 1598 |
| Spaanschen Brabander Jerolimo, Act I, the opening (Bredero, 1617) | verses 1 to 68: Jerolimo's monologue in Antwerp Brabantic, Robbeknol's first speech in Amsterdam Dutch, and their first exchange | h1596 (each speaker's own dialect, on the 1596 model), modern | Weft editorial (draft); Brumble 1982 named as reference |
| Vondel, Lucifer | Act I, lines 1 to 43: Belzebub, Belial and Apollion's return from Eden | Amsterdam Dutch of about 1654 (on the 1596 model), modern Dutch | van Noppen 1898 |
| Montaigne, Essais | To the Reader; I.19 opening | French of about 1580, modern French | Florio 1603, Cotton 1685, Hazlitt 1877 |
| Laws for the Military Houses (Buke shohatto) | the 1615 text, 13 articles, with return marks and a whole-line Japanese reading | as read about 1615, modern | Murdoch 1903 (digest, partial), Weft editorial |
| The Akō retainers' statement (the Forty-seven Rōnin) | the declaration of 1703 | Genroku Edo (1703), modern | Mitford 1871, Weft editorial |
| National Assembly, Declaration of the Rights of Man and of the Citizen | the preamble and all seventeen articles (1789), in the official printing's spelling; the text de Gouges answered | Paris reading of 1789, modern | Thomas Paine 1791 (Rights of Man) |
| Da Ponte and Mozart, Le nozze di Figaro | Se vuol ballare, Non più andrai, Voi che sapete and Dove sono (Vienna, 1786) | stage Italian of 1786, modern | Weft editorial (draft); Macfarren and Dent cited |
| Schikaneder and Mozart, Die Zauberflöte | Der Vogelfänger, Dies Bildniß, Der Hölle Rache, In diesen heil'gen Hallen and Ein Mädchen oder Weibchen (Vienna, 1791), from the first edition's spelling | educated German of 1791, modern | Weft editorial (draft); Macfarren and Dent cited |
| Olympe de Gouges, Declaration of the Rights of Woman and of the Female Citizen | the preamble and all seventeen articles (1791), in the pamphlet's spelling | Paris reading of 1791, modern | Weft editorial (draft); Levy, Applewhite and Johnson 1979 cited |
| Rouget de Lisle, La Marseillaise | the six couplets and the refrain of the Chant de guerre pour l'Armée du Rhin (1792), in Fiaux's 1918 printing of the 1792 text | Paris reading of 1792, modern | Weft editorial (draft); the English singing version 'Ye sons of France' (1795, couplets 1-2) |
| Napoleon, farewell to the Old Guard | the whole speech at Fontainebleau (20 April 1814) as Baron Fain recorded it, with his account of the kiss of the flag, from the Correspondance de Napoléon Ier (1869) | Paris reading of the early 19th century, modern | Weft editorial (draft); Tarbell 1897 (a variant version, the address only) |
| Constitution of the Cherokee Nation (1827), in Cherokee | the preamble and Article I (the boundaries of the Nation, and its common land), transcribed from the bilingual printing of 1828 in Sequoyah's syllabary, with a romanization; glosses a draft awaiting a Cherokee speaker's review | the New Echota press, 1828 (approximate), Oklahoma today | the convention's English text, printed beside it (1828) |
| Marx and Engels, Manifest der Kommunistischen Partei | the opening, the first lines of section I, the ten measures and the closing call (London, 1848), in the first printing's spelling | educated German of the 1840s, modern | Samuel Moore 1888 (Kerr edition, 1910) |
| Multatuli, Max Havelaar | chapter 1, opening (pages 1-4 of 1860) | Dutch of 1860 read aloud, modern Dutch | Nahuijs 1868, Siebenhaar 1927 |
| Meurant (Klaas Waarzegger), Zamenspraak tusschen Klaas Waarzegger en Jan Twyfelaar | the opening of dialogue No. I (Cradock, 1861), the first published prose in Afrikaans, in the 1973 facsimile of the 1861 pamphlet | Cape Dutch of 1861 read with the sounds of standard Afrikaans (only) | Weft editorial (draft) |
| Verdi, La traviata: the Brindisi | 'Libiam ne' lieti calici' (Piave, 1853) | stage Italian of Verdi's day, modern | Weft editorial (draft); Macfarren cited |
| Verdi, Otello: Iago's Credo | 'Credo in un Dio crudel' and the lines before it (Boito, 1887) | stage Italian of Verdi's day, modern | Weft editorial (draft); Hueffer cited |
| Einstein, Is the inertia of a body dependent on its energy content? | the whole three-page note of 1905, its eight equations shown as equations, each with the words a physicist says for it | educated German of 1905, modern | Weft editorial (draft); Perrett and Jeffery 1923 cited |
| Marais, Winternag | the whole poem: two stanzas, 18 lines (1905) | Standard Afrikaans (the handbooks of 1927 and later) | Weft editorial |
| Celliers, Die vlakte | the title poem of Die vlakte en andere gedigte (Pretoria, 1908), all six stanzas, 96 lines, in DBNL's transcription of the first printing | standard Afrikaans (the handbooks of 1927 and later) | Weft editorial (draft) |
| Cavafy, Ithaka | the whole poem, 36 lines, in the text of its first printing (Alexandria, 1911); its figures and places link to the lines of the Odyssey they come from | educated Modern Greek of Alexandria and Athens about 1911 (only) | Weft editorial (draft) |
| Kant, Was ist Aufklärung? | the 1784 essay, opening | northern German before 1898, modern German | Richardson 1798 |
| Kant, Critik der practischen Vernunft | the 1788 conclusion, first paragraph (the starry heavens) | northern German before 1898, modern German | Abbott |
| Descartes, Principia philosophiae | part 1, section 7, the cogito (1644) | as first read (French manner), classical | Veitch 1853 |
| Newton, Principia | the three laws of motion (1687) | as first read (English manner), classical | Motte 1729 |
| Swahili tales from Zanzibar: The Kites and the Crows | the whole tale (Steere 1870) | Zanzibar Swahili about 1870, modern standard | Steere 1870 |
| Nietzsche, Die fröhliche Wissenschaft | §125, the madman (1882) | northern German before 1898, modern German | Common 1910 |
| Nietzsche, Also sprach Zarathustra | the Vorrede, section 1 (1883) | northern German before 1898, modern German | Tille 1896, Common 1909 |
| Kafka, Betrachtung (Contemplation) | the whole of his first book (1912), eighteen pieces: 436 lines, 5,868 words, on three pages | educated German of Prague about 1912, modern | Weft editorial (draft) |
| General Act of the Berlin Conference | the preamble, chapter I (free trade in the Congo basin) and articles 34-35 (effective occupation) | diplomatic French of 1885, modern | Hertslet's Foreign Office translation, American Journal of International Law 1909 |
| Zamenhof, the Unua Libro specimens | the Lord's Prayer, Mi'a pens'o, El Heine and Ho, mi'a kor’ (1887), in the print's divided spelling; the first invented language in the public library | as Zamenhof described it | Weft editorial (draft); the King James prayer |
| Haiku of Bashō | 9 haiku, 1680-1694 | Edo (1680s-90s), modern | Chamberlain 1902, Aston 1899, Hearn 1898 and 1900, Noguchi 1914; Yuasa 1966 cited |
| Akutagawa, Rashōmon | the whole story of 1915, as in his first book (1917): 212 lines, 2,690 words | Tokyo about 1915, modern (Hepburn) | Shaw 1930 (public domain in the US) |
| Ogura Hyakunin Isshu | all 100 poems: one hundred poets, one poem each, chosen by Fujiwara no Teika about 1235 | Kyoto about 1235, modern (Hepburn) | Porter 1909, Noguchi 1907 |
| Grettis saga | chapters 14-34 of 95, prose and twenty stanzas (draft) | Old Norse, modern Icelandic | Morris and Magnússon 1869, Hight 1914 |
| Krákumál | all 29 stanzas: Ragnar Lothbrok's death song in King Ella's snake pit | Old Norse, modern Icelandic | Vigfusson and Powell 1883, Johnstone 1782, Schlauch 1930 (US public domain only) |
| Ragnars saga loðbrókar | the whole saga, 20 chapters and their verses | Old Norse, modern Icelandic | Weft editorial (draft); Schlauch 1930 (US public domain only); Vigfusson and Powell 1883 for the verses; Waggoner 2009, Crawford 2017 cited |
| Þáttr af Ragnars sonum | the whole tale of Ragnar's sons, 5 chapters | Old Norse, modern Icelandic | Weft editorial (draft); Vigfusson and Powell 1883 for the verses; Waggoner 2009, Tunstall 2005 cited |
| Saxo, Gesta Danorum | book 9, chapters 3 to 5: Ragnar Lothbrok and his sons (Holder's Latin, 1886) | Latin as read in Denmark around 1200, classical, ecclesiastical | Elton 1894; Fisher 1979 and Friis-Jensen and Fisher 2015 cited |

Homer, Sophocles, Ovid, John, Grettis saga and the Rigveda take lemma and grammar from treebanks (AGDT, LDT, MorphGNT, IcePaHC, the Vedic Treebank), and so do book 1 of the Aeneid, 158 lines of book 2, 209 of book 4 and 162 of book 6 (Harrington Trees, which has nothing of books 3 and 5); Aristotle, Epictetus and Marcus Aurelius from GLAUx, an automatic parse, corrected by hand where it errs; Genesis, the Shema and the Aramaic of Daniel 5 from the Open Scriptures Hebrew Bible; Li Bai from the Kyoto Classical Chinese treebank, with Tang readings from Unicode's Unihan database. No open
treebank covers Eddic, Old English, Old Irish or Middle Welsh poetry or runic inscriptions, so Hávamál, the complete Völuspá, Þrymskviða, Fáfnismál, Snorri's Gylfaginning, Beowulf, Cædmon's Hymn, Pangur Bán, the Welsh poems and the
runes are hand-annotated and marked draft (see CLAUDE.md rule 3). The runic pages add a script
row, generated from the transliteration, and a labeled Weft translation where no public-domain
modern one exists. The Rigveda page reads the accent strokes of the Devanagari back into pitch
accents, checks them against the transliteration, and computes the gāyatrī meter.

Each page and library card carries an extent pill: complete work (63 works, among them the seven
Eddic poems, the Zhouyi and the Wilhelmus), complete section (a canto, a chapter, a hymn: 53 works) or excerpt (36
works). Every built line is glossed; the pill says how much of the work is built, and it changes as
more lands. The field is `extent` in the manifest (`docs/schema.md`).

`weft build` also writes `site/build/index.html`, a library page listing every built work.
Glosses, scansion, treebank corrections and editorial notes are drafts awaiting scholarly
review. See `docs/lifecycle.md` and `pin ls`.

## License

Code: MIT (`LICENSE`). Text data under `texts/`: CC BY-SA 4.0 (`LICENSE-DATA.md`), because the
Perseus treebank data is share-alike. Every source records its own license in the work's manifest,
and the sources themselves are fetched by `weft acquire`, never committed.

Corrections, pronunciation fixes, recordings and proposals for new texts are welcome, with or
without git: see `CONTRIBUTING.md`, or open an issue and choose a form.
