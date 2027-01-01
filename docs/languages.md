# Languages and pronunciation

This page sets out, for each language in the library, what the sound row on the page claims, what
the code says it rests on, and where it is weakest. It is written for specialists deciding whether
to trust the pronunciation row for their language and how to correct it. Every statement here is
taken from the module in `pipeline/weft/`, its data files, or the manifests and notes of the works
that use it. Where the repository names no source, this page says so.

## What the sound row is

- **Schemes.** Each language module defines one or more pronunciation schemes. For every word and
  every scheme it produces an IPA transcription, which is canonical, and a respelling for an English
  reader, which is a projection of the IPA. The word panel shows both; the row under the text shows
  the respelling.
- **Order.** The first scheme a work's manifest lists is the page default. By Weft's rule it
  is the reconstruction Weft judges best supported of how the text most likely sounded when it was first
  written; later traditions (Erasmian Greek, ecclesiastical Latin, modern Icelandic, the modern
  standard languages) come second.
- **Respelling conventions.** Hyphens divide syllables (in Japanese, morae). CAPS mark the stressed
  syllable, or the raised pitch where the scheme models a pitch accent (restored Greek, Vedic).
  Long vowels are doubled or given their own symbol. Some schemes mark no syllable at all because
  the module treats stress as unknown or not distinctive: Sumerian, Tamil, French, Old Chinese,
  Japanese. The Chinese Tang, Mandarin and Cantonese rows use Stimson's notation, pinyin and
  Jyutping rather than an English respelling.
- **The Sound key.** The masthead button opens the key for the scheme in use: the scheme's label
  and a table of every symbol. The key text is the `KEY` dictionary in the language module; the
  label is the manifest's `scheme_labels` entry if it has one, otherwise the module's
  `SCHEME_LABELS`. A manifest may also replace a scheme's key for that work alone with
  `sound_key: {scheme: [[symbol, what it says], ...]}`, so a key shared by several works need not
  name one of them; `weft check` reports a `sound_key` for a scheme the work does not use.
- **Confidence.** Every manifest sets `sound_confidence`, and `weft check` reports one that does not
  (pin 79, 2026-10-30). The rule: `low` where the sounds of the period are inferred indirectly and
  specialists disagree, as the page's notice says (Old and Middle Egyptian, Sumerian, Akkadian, runic, Old East
  Slavic, Middle Mongolian, the Cherokee of 1827, the Kaddish's Aramaic, the
  Official Aramaic of Elephantine, Ashokan Prakrit); `none` where the pronunciation is
  documented by the author (Esperanto, and Tolkien's languages); `medium`, the default, for every
  other reconstruction. At `low` the page opens with "The pronunciation here is a reconstruction";
  at `medium`, "Parts of the pronunciation here are reconstructed". Both link to the Pronunciation
  and Recording forms and to this page. At `none`, and on private works, the page shows no invitation.
- **Each word alone.** Unless a section below says otherwise, each word is phonemized on its own:
  elision, sandhi and assimilation across words are not modeled in the sound row.

### How to propose a change

A pronunciation change is made only with a citation: a grammar, an article or a corpus.

1. **The Pronunciation issue form** (`.github/ISSUE_TEMPLATE/pronunciation.yml`), linked from each
   page with the work and scheme filled in. It asks for the scope (one word, a rule, the stress or
   accent rule, or a new scheme alongside the existing ones), the words affected, what the sound
   should be (IPA if possible), the citation, and how you wish to be credited. No git is needed.
2. **A pull request** against `pipeline/weft/<module>.py` and its data files under
   `pipeline/weft/data/`. For languages where the reading is entered per word (Egyptian,
   Akkadian, Sumerian, Vedic, Tamil, Persian, the runes, Japanese), the per-word form lives in the
   work's edition file, `texts/<work>/edition.yaml`. After a rule change, run `weft acquire` and `weft draft` for each work in
   that language, then `weft check <work>` and `uv run --with pytest pytest -q tests` before submitting.
   `weft say <Greek words>` prints Greek words in the restored and Erasmian schemes; other
   languages have no command-line phonemizer yet.

A different reconstruction can be added as a new scheme rather than replacing the current one;
schemes sit side by side and the reader chooses.

## Summary

"First" marks the page default. Confidence is the manifest's `sound_confidence`; at `none` the page
shows no invitation.

| Language | Module | Works | Schemes | Confidence |
|---|---|---|---|---|
| Old Egyptian | `egyptian` | Pyramid Texts of Unas | old-egyptian (first), egyptological | low |
| Middle Egyptian | `egyptian` | Tale of Sinuhe, Man Weary of Life | middle-egyptian (first), egyptological | low |
| Sumerian | `sumerian` | Enheduanna, Temple Hymn 5 | recon-2300 (first), classroom | low |
| Akkadian (Old Babylonian) | `akkadian` | Hammurabi, prologue | ob-1750 (first), classroom | low |
| Akkadian (Late Babylonian) | `akkadian` | The Cyrus Cylinder | bab-540 (first), classroom | low |
| Vedic Sanskrit | `sanskrit` | Rigveda 1.1 | vedic (first), modern | medium |
| Ashokan Prakrit (north-west) | `ashokan` | Ashoka, Rock Edict 13 | gandhara-256bc (only) | low |
| Ancient Greek | `greek` | Iliad, Odyssey, Tyrtaeus, Sappho, Aeschylus, Sophocles, Herodotus, Thucydides, Plato, Aristotle | restored (first), erasmian | medium |
| | | Nicene Creed (381) | koine (first), erasmian | medium |
| | | John, Beatitudes, 1 Corinthians 13 | koine (first), erasmian | medium |
| | | Private letters on papyrus (Roman Egypt) | koine (first), erasmian | medium |
| | | Epictetus, Marcus Aurelius | koine (first), restored, erasmian | medium |
| Modern Greek | `greek` | Cavafy, Ithaka (1911) | alexandria-1911 (only) | medium |
| Biblical Hebrew | `hebrew` | Genesis | tiberian (first), modern-israeli | medium |
| | | The Shema (Deuteronomy 6:4-9) | tiberian (first), modern-israeli | medium |
| Biblical Aramaic | `hebrew` | Daniel 5 | tiberian (first), modern-israeli | medium |
| Official Aramaic | `hebrew` | The Elephantine petition | imperial-aramaic (only) | low |
| Jewish Aramaic (liturgy) | `hebrew` | The Kaddish | tiberian (first), modern-israeli | low |
| Classical Chinese | `chinese` | Sunzi, Daodejing | old-chinese (first), tang, mandarin | medium |
| | | Li Bai | tang (first), mandarin, cantonese | medium |
| Sahidic Coptic | `coptic` | Gospel of Mark 1 | sahidic (first), bohairic | medium |
| Latin | `latin` | Ovid, Res Gestae | classical (first), ecclesiastical | medium |
| | | Catullus, Poems (about 60-54 BC) | classical (first), ecclesiastical | medium |
| | | Virgil, Aeneid (29-19 BC) | classical (first), ecclesiastical | medium |
| | | Sulpicia, Elegies (about 20 BC) | classical (first), ecclesiastical | medium |
| | | Writing on the walls of Pompeii (to AD 79) | classical (approximate for the everyday speech of Pompeii) | medium |
| | | Letters from Vindolanda (about 100) | classical (approximate for soldiers from the Low Countries in Britain) | medium |
| | | Passion of Perpetua and Felicity (about 203) | classical (first, as the nearest to Carthage), ecclesiastical | medium |
| | | Bede, Ecclesiastical History I.15 (731) | classical (first, as Northumbrian book Latin), ecclesiastical | medium |
| | | Bayeux Tapestry | anglo-norman (first), classical | medium |
| | | Henry I's Charter of Liberties | anglo-latin (first), classical | medium |
| | | Magna Carta | anglo-latin (first), classical | medium |
| | | Saxo, Gesta Danorum 9.3-5 | danish-medieval (first), classical, ecclesiastical | medium |
| | | Saer de Quincy, two charters | anglo-latin (first), classical | medium |
| | | Pico | italian-humanist (first), classical | medium |
| | | Inter caetera | italian-humanist (first), classical | medium |
| | | Erasmus | low-countries (first), classical | medium |
| | | More, Utopia | tudor-english (first), classical | medium |
| | | Luther, Ninety-five Theses | german-humanist (first), ecclesiastical, classical | medium |
| | | Descartes and Newton | as-first-read (first), classical | medium |
| Old Tamil | `tamil` | Tirukkural | old-tamil (first), modern | medium |
| Runic | `runic` | Kylver, Gallehus, Rök | as-carved (only) | low |
| Old Irish | `oldirish` | Pangur Bán | old-irish (only) | low |
| Middle Welsh | `welsh` | Y Gododdin, Pa gur, Preiddeu Annwn | middle-welsh (only) | low |
| Old English | `oldenglish` | Beowulf, Cædmon's Hymn | west-saxon (only) | medium |
| Middle English | `middleenglish` | Chaucer, General Prologue, Knight's Tale, Miller's Prologue and Tale, Reeve's Prologue and Tale, Cook's Prologue and Tale, Wife of Bath's Prologue and Tale, Pardoner's Prologue and Tale, Nun's Priest's Prologue and Tale, Franklin's Prologue and Tale, Merchant's Prologue, Tale and Epilogue, Clerk's Prologue and Tale, Friar's Prologue and Tale, Summoner's Prologue and Tale | london-1390 (only) | medium |
| Old Norse | `norse` | Völuspá, Hávamál, Vafþrúðnismál, Grímnismál, Lokasenna, Þrymskviða, Grettis saga | old-norse (first), modern-icelandic | medium |
| | | Snorri, Gylfaginning | old-norse (first), modern-icelandic | medium |
| Old East Slavic | `oldeastslavic` | Primary Chronicle, 859-862 | orv1100 (first), ru | low |
| | | Birchbark letters from Novgorod | novgorod (first), ru | low |
| Persian | `persian` | Rubaiyat | early (first), modern | medium |
| Middle Mongolian | `mongolian` | Secret History of the Mongols, 1-10 | mm-1250 (only) | low |
| Japanese | `japanese` | Bashō | edo-1686 (first), modern | medium |
| | | Diary of Murasaki Shikibu | heian-1008 (first), hepburn | low |
| | | The Pillow Book of Sei Shōnagon | heian-1008 (first), hepburn | low |
| | | Ogura Hyakunin Isshu | teika-1235 (first), hepburn | medium |
| | | Akutagawa, Rashōmon (1915) | tokyo-1915 (first), hepburn | medium |
| Franco-Italian | `oldfrench` | Marco Polo, Cipangu | fr1300 (first), it1300 | medium |
| Middle French (early) | `oldfrench` | Christine de Pizan | fr1400 (only) | medium |
| Italian | `italian` | Dante, Petrarch, Machiavelli | florentine (first), modern | medium |
| | | Da Ponte, Le nozze di Figaro (1786) | florentine (first), modern | medium |
| | | Verdi, Brindisi and Credo (1853, 1887) | florentine (first), modern | medium |
| Spanish | `spanish` | Columbus, 1493 | c1492 (first), modern | medium |
| | | Quiroga, La tortuga gigante (1918) | rioplata-1918 (first), modern | medium |
| | | García Lorca, Poema del cante jondo (1931) | granada-1931 (first), modern | medium |
| Portuguese | `portuguese` | Camões, Os Lusíadas I.1-3 | lisboa1540 (first), europeu, brasileiro | medium |
| | | Caminha, letter of 1500 | lisboa1540 (first), europeu, brasileiro | medium |
| Old Dutch | `middledutch` | Hebban olla vogala (about 1100) | odt1100 (first), classroom | low |
| Middle Dutch | `middledutch` | Willem, Van den vos Reynaerde, the prologue and the opening (about 1260) | mnl1260 (first), classroom | medium |
| Dutch | `dutch` | Linschoten | h1596 (first), modern | medium |
| | | Wilhelmus (Geuzenliedboek 1581, c. 1570) | h1596 (first), modern | medium |
| | | Plakkaat van Verlatinghe (States General, 1581), preamble and abjuration | h1596 (first), modern | medium |
| | | Bredero, Spaanschen Brabander (1617), Act I verses 1 to 68 | h1596 (first), modern | medium |
| | | Vondel, Lucifer (1654), Act I lines 1 to 43 | h1596 (first), modern | medium |
| | | Multatuli, Max Havelaar (1860), chapter 1 opening | nl1860 (first), modern | medium |
| Afrikaans | `afrikaans` | Marais, Winternag (1905) | standard (only) | medium |
| | | Meurant, Zamenspraak (1861) | standard (only), labeled for 1861 | medium |
| | | Celliers, Die vlakte (1908) | standard (only) | medium |
| French | `french` | Montaigne | m1580 (first), modern | medium |
| | | Declaration of the Rights of Man (1789) | fr1791 (first), modern | medium |
| | | de Gouges, Rights of Woman (1791) | fr1791 (first), modern | medium |
| | | Rouget de Lisle, La Marseillaise (1792) | fr1791 (first), modern | medium |
| | | Napoleon, farewell to the Old Guard (1814) | fr1791 (first), modern | medium |
| | | Berlin Act, 1885 | fr1885 (first), modern | medium |
| German | `german` | Kant, Nietzsche | northern (first), modern | medium |
| | | Marx and Engels, Manifest (1848) | northern (first), modern | medium |
| | | Einstein, inertia and energy content (1905) | northern (first), modern | medium |
| | | Kafka, Betrachtung (1912) | prague1912 (first), modern | medium |
| | | Schikaneder, Die Zauberflöte (1791) | northern (first), modern | medium |
| | | Luther's Bible | ecg1545 (first), modern | medium |
| Swahili | `swahili` | Steere, The Kites and the Crows | z1870 (first), modern | medium |
| Cherokee | `cherokee` | Constitution of the Cherokee Nation (1827), the preamble and Article I | c1828 (first), modern | low |
| Esperanto | `esperanto` | Zamenhof, Unua Libro specimens (1887) | zamenhof (only) | none |
| Quenya, Sindarin | `elvish` | private works only (Tolkien, in copyright) | tolkien (only) | none |

The registry that maps a manifest's `language` code to a module is `PHON` in
`pipeline/weft/draft.py`.

## Old Egyptian

**Schemes.**
- `old-egyptian`, "Reconstructed Old Egyptian, about 2350 BC (conjectural)". Consonant values: ꜣ
  as a uvular r, ꜥ as a pharyngeal, ḥ as a pharyngeal h, ṯ and ḏ as palatal stops, d and ḏ as
  ejectives. Vowels and stress come from Weft's hand vocalization (`n`), entered only where a
  Coptic descendant or a Greek rendering of a name was used.
- `egyptological`, "Egyptological convention (not a reconstruction)": e inserted between
  consonants, ꜣ and ꜥ as a, j as i, w as u. No stress.

**What it rests on.** The consonant values follow "the outline of Loprieno (1995) and Allen
(2013)" (module docstring; the notes cite Loprieno, *Ancient Egyptian: A Linguistic Introduction*,
chapter 3, and Allen, *The Ancient Egyptian Language: An Historical Study*). The ejective reading
of d and ḏ is attributed to Loprieno. Each of the fourteen vocalized forms names its evidence in
the `vocalization` map of `texts/pyramid-texts-unas/edition.yaml` (for example Coptic ⲛⲟⲩⲧⲉ for
nā́ṯar, Greek Ὄννος for the king's name), and the page shows it in the word's provenance. The
module states that these are Weft's inferences by the sound correspondences in those grammars,
not forms quoted from them.

**Where it is weakest.** The module calls this "the most reconstructed sound row in the library"
and "conjectural word by word". Only fourteen forms are vocalized; every other word falls back to
the Egyptological convention inside the first scheme, in lower case without stress, and is flagged
per token. Each consonant value in the list above is marked as debated; the key notes that ꜣ may
have weakened to a glottal stop or y by the Middle Kingdom and that some scholars take ꜥ as a
d-like stop in the earliest texts. Several vocalization entries call individual vowels uncertain
or a guess.

**What a specialist could improve.** Add or correct entries in the `vocalization` map and the `n`
field of the tokens, with the evidence named; revise consonant values in `egyptian.py`; propose an
alternative consonant system as a second reconstruction.

## Middle Egyptian

**Schemes.**
- `middle-egyptian`, "Reconstructed Middle Egyptian, about 1900 BC (conjectural)": the Old Egyptian
  scheme above with one change, z read as s. The two sounds had merged by the Middle Kingdom, and
  scribes used the two letters interchangeably.
- `egyptological`: the same teaching convention as for Old Egyptian.

**What it rests on.** The merger of z and s is taken from Wikipedia, "Egyptian language" (revision
1393228701), section Middle Egyptian. The other consonant values are those given for Old Egyptian.
The `vocalization` map of `texts/sinuhe/edition.yaml` names a Coptic word for each of the twenty
vocalized forms (for example ⲙⲟⲟⲩ, water, and ⲣⲟⲙⲡⲉ, year). The Coptic forms were checked in
Wiktionary's Egyptian entries. `texts/man-weary-of-life` uses nine of the same forms and adds none.

**Where it is weakest.** The vowels are mostly unknown. Every word outside those twenty forms falls back
to the Egyptological convention and says so. The scheme does not show two changes that were under way
in this period: j weakening to a glottal stop, and the loss of final t and r. Spelling does not show
where they had happened.

**What a specialist could improve.** The same as for Old Egyptian: more vocalized forms with their
evidence, and a rule for the two missing changes.

## Sumerian

**Schemes.**
- `recon-2300`, "Reconstructed Sumerian, late third millennium BC (conjectural)": b, d, g as
  voiceless unaspirated [p t k]; p, t, k as aspirated; z as [ts]; ŋ as [ŋ]; h as [x]. A consonant
  or vowel written twice across a sign boundary is read once. No stress, no vowel length.
- `classroom`, "Assyriological classroom reading (modern convention)": each sign said as
  transliterated.

**What it rests on.** Jagersma, *A Descriptive Grammar of Sumerian* (2010), "in broad agreement
with Edzard, *Sumerian Grammar* (2003)" (module docstring). The notes add Foxvog, *Introduction to
Sumerian Grammar*, on pronunciation. Lemma and morphology come from the Oracc lemmatization
(epsd2/literary); the cuneiform row from the Oracc Sign List value table.

**Where it is weakest.** The module describes the language as an isolate whose sound "is known
only indirectly" and the row as "among the most reconstructed" in the library. Stress and vowel
length are unknown and not shown. The phoneme conventionally written dr or ř is not applied to any
word (manifest and module). One broken sign has no sound.

**What a specialist could improve.** The rules in `sumerian.py` (stop series, the treatment of
written doubling, whether and where to apply ř); per-token readings in the optional `n` field of
`texts/enheduanna-temple-hymns/edition.yaml` where the spelling misleads (the module's example is
a-a for aya).

## Akkadian

**Schemes.**
- `ob-1750`, "Old Babylonian, around 1750 BC (approximate)": š as plain s; s, z, ṣ as affricates
  (ts, dz, ts'); the emphatics ṭ, q, ṣ as ejectives.
- `classroom`, "Assyriological classroom reading": š as sh, emphatics as plain t, s and a back q.

**What it rests on.** The sibilant view is attributed to "Streck and Kogan among others" (module);
the notes cite M. P. Streck, "Sibilants in the Old Babylonian texts of Hammurapi and of the
governors in Qaṭṭunān" (2006). Stress in both schemes follows the rule in Huehnergard, *A Grammar
of Akkadian* (3rd edition, 2011). The sound is computed from a hand normalization (`n`) in the
edition; the cuneiform row is generated from a modern sign reading (`sg`) through the Oracc Sign
List (`pipeline/weft/data/akk_osl_values.tsv`, CC0).

**Where it is weakest.** The manifest: the values of š, s, z and the emphatics are debated, and
stress is inferred by a modern rule. The key says the exact sound of the emphatics is not known.
The transliteration is Harper's of 1904, with older conventions; the sound does not depend on it,
since it reads `n`.

**What a specialist could improve.** The normalizations in `texts/akkadian-hammurabi/edition.yaml`
(vowel length and contraction drive both sound and stress); the consonant values and the stress
rule in `akkadian.py`; a second reconstruction that keeps š as sh, which the notes name as the
competing view.

### Late Babylonian: the Cyrus Cylinder

**Schemes.** `bab-540`, "Babylonian of the 6th century BC (approximate)", and the same `classroom` as Hammurabi. The
cylinder was written about twelve hundred years after Hammurabi. Its scribes kept much of the old spelling, but the
language they spoke had changed, so the Old Babylonian scheme is not used for it.

**The rules, and what each rests on.** Two studies carry most of it. Streck is M. P. Streck, "Late Babylonian in Aramaic
Epigraphs on Cuneiform Tablets", in *Wandering Arameans* (2017). The epigraphs are short notes in Aramaic letters on clay
tablets, some of them from the reign of Cyrus. Hueter is G. Hueter, *Grammatical Studies in the Akkadian Dialects of Babylon
and Uruk, 556-500 B.C.* (Oxford thesis, 1996). For the shape of words she uses the Graeco-Babyloniaca, school tablets some
centuries later that spell Babylonian words in Greek letters.

| Rule | Example | Source |
|---|---|---|
| A short vowel at the end of a word is written and not said; so is the -im, -um or -am of old case endings, after t and in two marked words | šarru: shar; šalimtim: sha-limt | Streck, p. 187; Hueter, pp. 198-204 |
| A doubled consonant left at the end is single | libbi: lib | Hueter, p. 200 |
| Two different consonants left at the end are parted by the vowel before them, unless the second is t | qabli: ka-bal | Hueter, pp. 200-201 and 226-227 |
| A single m between vowels is w; at the start of a word, and doubled, it is m | šamê: sha-way | Streck, pp. 182-184; Hueter, pp. 227-228 |
| š is sh and s is s | šar: shar | Streck, pp. 184-185 |
| A word written with a vowel first begins with a glottal stop (shown in the IPA only) | ina | Streck, pp. 185-186 |
| The stress stays on the syllable that has it in the full form | qabli: KA-bal | an inference; Hueter, p. 204, supports it for words like this one |

**How it works.** `_word_late` in `akkadian.py` applies the rules to the written normalization (`n`), so the page shows the
spelling and the sound side by side. Four things are choices of this edition, for which no direct source was found: a long
vowel at the end stays; a last -ma stays, particle or not; the suffix -ya, "my", stays; and the names Shuanna, Umman-manda and
Akkade keep their last vowel (`end: kept` in the edition). Two words lose the m of an old ending by the mark `end: mimation`. A gap or an unread sign has no sound and shows "…".

**Where it is weakest.** How a solemn royal text was read aloud is not known. A learned reader may have said more of the old
endings than a clerk did in speech. The Greek-letter tablets are centuries later than the cylinder. The -a of the verb
ending called the ventive is dropped here like any short vowel, but the evidence on it is divided (Hueter, pp. 136-140; Streck,
p. 188). The long ending of plural verbs, kept here, may have gone too (Hueter, p. 193). The m between vowels may have been
lost next to u. A glottal stop inside a word is kept as it is spelled, though Hueter (p. 196) thinks it was limited to the start. The emphatics ṭ, q and ṣ are given as ejectives, by inference,
and the place of the stress is inferred too.

**The rows.** Text and lemma come from Oracc (ARIo, Q006653, CC0). `akkadian.load_treebank` reads the lemma, and
`oracc_cuneiform` turns the transliteration into signs with its brackets kept, so a lost sign shows as lost in the
cuneiform too.

**What a specialist could improve.** The normalizations in `texts/cyrus-cylinder/edition.yaml`; the ventive; the added vowel
in words like qabli; and the reading of the broken lines 1 to 8 and 36 to 46.

## Vedic Sanskrit

**Schemes.**
- `vedic`, "Vedic: as recited around 1200 BC, with the pitch accent (approximate)". CAPS mark the
  raised pitch (udātta), not stress. Short a is close; e and o are long monophthongs; c and j are
  palatal stops; v is between v and w; ṛ is syllabic r; intervocalic ḍ is ḷ.
- `modern`, "Modern Indian reading of Sanskrit": ṛ as ri, ś and ṣ both sh, jñ as gy, final visarga
  echoing the vowel. Pitch not marked.

**What it rests on.** The ancient phonetic treatises (prātiśākhyas) and Pāṇini's statement on short
a (module). The notes cite W. S. Allen, *Phonetics in Ancient India* (1953), and Macdonell, *A Vedic
Grammar for Students* (1916), appendix III; and Arnold, *Vedic Meter* (1905), for the meter. The
accent is hand-entered in the IAST form `n`; `decode_marks` reads the Devanagari accent strokes back
into raised syllables so the two can be checked against each other (tested in
`tests/test_golden.py`).

**Where it is weakest.** The manifest: the treatises are several centuries later than the hymns.
Some pādas count seven syllables as written where recitation restored a lost syllable; the meter row
shows the written count. The treebank's words are unaccented, so the accent comes from the edition
alone.

**What a specialist could improve.** Vowel and consonant values in `sanskrit.py`; the accented
forms in `texts/rigveda-1-1/edition.yaml`; a rule for the restored syllables, which the meter row
does not yet count.

## Ashokan Prakrit

**Scheme.** `gandhara-256bc`, the only one: north-western Prakrit of about 256 BC, reconstructed. It is used for Ashoka's
Rock Edict 13 in the copy at Shahbazgarhi. Ashoka's edicts are in several Prakrits, and this scheme covers one of them, the
dialect of Shahbazgarhi and Mansehra, an early form of Gandhari. The copies in Brahmi script would need schemes of their own.

**What the script leaves out.** The text is in Kharoshthi. Three things that a reader needs for the sound are missing from it.

- *Long vowels.* Hultzsch notes that every a, i and u on this rock may stand for the short or the long vowel.
- *Doubled consonants.* They are written once: ladha for laddha, "won".
- *Many nasals.* Kaliga is written for Kaliṁga, and vasati for vasaṁti, "they live".

Weft supplies these in a fuller form (`n` on a token) and may add nothing else. Each fuller form has its ground in the
edition's `vocalization` map, and the word panel shows it with a confidence of 0.3. A word that needs nothing is sounded as
written, at 0.5. `weft draft` reports a fuller form without a ground, and one that changes a written letter.

**What it rests on.** E. Hultzsch, *Inscriptions of Asoka* (1925), pages lxxxiv to xcvii, for the spelling, the sound
changes and the endings. A long vowel comes from the related Sanskrit word, and in a few words from the copies at Girnar
and Kalsi. Their script, Brahmi, has signs for long vowels, though the Kalsi copy often leaves them out. A doubled consonant is supplied where a Sanskrit group of two became one, as Hultzsch
sets out. Richard Salomon ("Gāndhārī language", *Encyclopaedia Iranica*) says that single consonants between vowels were
mostly kept at this stage, so t, d and k are sounded there, and that a single letter can stand for a double one.

**Rules.** e and o are long, and short before two consonants. ṁ before a stop is the nasal made at the same place in the
mouth; elsewhere it makes the vowel nasal. The other letters have the values of the Sanskrit ones, but ch and j are read as
[tɕ] and [dʑ]. The stress is not known, and none is marked.

**The Kharoshthi row** is generated from the transliteration, letter by letter, and set in Noto Sans Kharoshthi (SIL Open
Font License). Damaged letters are not marked in it. The numeral 4 is four strokes, as on the rubbing. Each word runs from
right to left, but the words on the page follow each other from left to right.

**Where it is weakest.**

- *The place of r.* The rock writes dhrama and savra where Sanskrit has dharma and sarva. Hultzsch took this for a habit of
  spelling and thought that dharma was said. Salomon counts the moved r as a feature of the language. The scheme sounds r
  where it is written.
- *Vowels at the end of a word.* Later Gandhari texts mix -o, -e, -u and -a there, and Salomon explains this by vowels that
  had lost their difference. The scheme keeps the full vowels, long ones too.
- *Feminines in -i.* Words such as priti are left with a short -i at the end, though Girnar has pītī with a long one.
- *ksh* is one sign on the rock. It is sounded as k and ṣ, although its value then is not certain.
- *Foreign names.* The Greek kings' names are sounded as the rock writes them, with a nasal supplied in two
  and one long vowel in Maka, from the other copies. The other lengths are left open.

**What a specialist could improve.** The supplied lengths and doublings in `texts/ashoka-rock-edict-13/edition.yaml`, first
of all in the endings; the values in `ashokan.py`; and a scheme for the Brahmi copies.

## Ancient Greek

**Schemes.**
- `restored`, "Restored: reconstructed classical pitch accent". The module defines it as the
  "scholarly reconstruction of 5th-century Attic". Accent is pitch: acute and circumflex syllables
  are raised; a grave is not. Aspirates are tʰ pʰ kʰ, ζ is zd, η is long open e, ει long close e.
- `koine`, "Koine: Greek as spoken in the first century (after Randall Buth)": no vowel length;
  η as close e; ι and ει as i; υ and οι as ü; αι as e; αυ, ευ as av, ev; β γ δ as fricatives;
  rough breathing silent; every accent read as stress.
- `erasmian`, "Erasmian: traditional classroom stress": every written accent, grave included, read
  as stress; θ φ χ as fricatives.

Homer and Aristotle open in `restored`; the New Testament books, Epictetus and Marcus Aurelius open
in `koine`. The private letters on papyrus do too, and their respelled words are sounded from the usual spelling (`n:`). There is no separate Homeric or archaic scheme. The Iliad and Odyssey manifests relabel
`restored` for their pages: "classical Attic of the 5th century BC with its pitch accent; for Homer,
the nearest well-studied stage, not the poet's own (approximate)".

**What it rests on.** W. S. Allen, *Vox Graeca*, for `restored` (module); Randall Buth for `koine`
(module label and the New Testament manifests); the Epictetus notes cite Horrocks, *Greek: A
History of the Language and its Speakers* (2nd edition, 2010), chapter 5. The length of α, ι, υ,
which the spelling does not show, comes from quantity tables: `grc_quantities.yaml` (shared),
`grc_quantities_iliad.yaml` and `grc_quantities_marcus.yaml`, each entry from the LSJ headword and,
for verse, the foot where the hexameter shows it. `grc_quantities_lemma.yaml` (shared) is keyed by
lemma, not by form, and holds the lengths LSJ prints in brackets, at a principal part or in a closing note. Where LSJ is silent on
a word of Homer, the length comes from R. J. Cunliffe's *Lexicon of the Homeric Dialect* (1924) or Georg Autenrieth's *Homeric
Dictionary* (1891). The entry says which.

**The hexameter scanner.** `greek.scan_hexameter` (version 0.2) scores every arrangement of five
dactyls or spondees plus a final foot, with a cost for each rule it leans on (epic correption, muta
cum liquida, metrical lengthening, an unlisted long α ι υ, synizesis, neglected digamma), and
reports each costed choice as a failure class. `test_hexameter_scanner_matches_hand_scansion` in
`tests/test_golden.py` requires its output to equal every hand scansion in the curated overlays:
62 lines (Odyssey 1.1-10 and Iliad 1.1-52) and the lines ruled on since. It skips the thirty-nine lines marked
`scanner: no-fit` (Iliad 1.277, 2.651, 2.811, 5.349, 5.466, 7.166, 8.264, 9.537, 10.385, 13.777, 15.18, 17.259, 17.450, 18.458, 20.188, 21.396, 23.670 and 24.769, Odyssey 1.226, 1.298, 2.312, 4.165, 4.352, 4.682, 7.261, 8.574, 9.311, 9.344, 10.251, 10.281, 11.249, 12.116, 12.399, 13.194, 15.477, 17.376, 19.314, 20.227 and 24.115), where two words
share a syllable, or, in πόλιος at 2.811, πόλιας at Odyssey 8.574, δαέρων at 24.769, ἤιομεν at Odyssey 10.251 and ἀλλοειδέα at Odyssey 13.194, vowels inside one word, which the scanner does not model; and thirty-three
lines marked `scanner: wrong` (Iliad 24.762, the same word as 24.769, whose long α it shortens, and Iliad 2.125, 3.168, 5.267, 5.465, 5.717, 7.295, 10.165, 13.639, 16.60, 16.98, 18.112, 18.282, 19.65, 21.221, 21.556 and 23.480 and Odyssey 10.349, 15.336, 16.250, 17.383, 18.49, 19.135, 19.345, 23.21 and 24.343,
where it runs together the εα of ἐάσομεν, ἔασι, ἐάσει, ἐάσετε, ἔασον and ἐάσω; Iliad 23.680, where it reads the long final α of ἐνίκα short; Odyssey 8.560, where it reads the long α of ἴσασι short and gives πόλιας three syllables; Odyssey 14.263, 14.286 and 17.432, where it gives Αἰγυπτίων and Αἰγυπτίους four syllables, and 14.287, where δὴ ὄγδοον has one syllable too many as printed; and Iliad 20.74, where it says θεοί as one syllable). Those marks are for the scanner with the hand tables alone. The draft also gives it
the lengths by lemma and ending, and then it reads twenty-six of the thirty-three `wrong` lines rightly, all but Iliad 20.74 and 24.762 and Odyssey 8.560, 14.263, 14.286, 14.287 and 17.432. A genitive in -εω, told by an accent that stands before
the ε (Πηληϊάδεω), always counts its -εω as one syllable. Any other ε before a vowel counts as two
(ἐρέω, θεῷ), or as one at a cost when nothing cheaper fits (εἰδέω at Iliad 1.515, χρυσέῳ at 1.15). Not modeled:
digamma beyond a short list of stems, and lengthening before initial liquids except as a costed option.

**Other measures.** `greek.scan_line` scans a line in a measure that a section of the edition declares
(`metre:`, one name or one per line): the elegiac pentameter, the Sapphic line and the adonic, matched
to templates with the hexameter scanner's syllable weights and costs. The pentameter must have a word
end between its halves. The Sapphic pattern is fixed, so the scan confirms it and does not choose; a
word that runs over the verse end is declared (`sapphic+2`, then `adonic-2`). `null` leaves a line
without a meter row. Used for Tyrtaeus (72 pentameters) and Sappho (40 Sapphic lines, 14 adonics).
Not modeled: glyconics, Alcaics and the other Aeolic measures.

**Aeolic.** Sappho's page reads her spelling as printed, with Attic values: no h, the accent drawn
back, digamma (ϝ) as w. There is no separate Aeolic scheme.

**Ionic.** Herodotus is read as spelled: η where Attic has ᾱ (χώρη), κ where it has π (κῶς), and neighboring
vowels kept apart (ποιέειν). His manifest sets `quantity_dialect: ionic`, which leaves out the lengths that LSJ
limits to other kinds of Greek, and `psilosis: true`. The Greeks of the Asian coast had lost the h that the rough
breathing marks, although every edition prints it, so with that option the restored scheme leaves the h out (οἱ,
[oi]) and the Erasmian scheme keeps it. An opening ῥ is not changed. The option is off unless a manifest
sets it. A few lengths of his own are in `grc_quantities_herodotus.yaml`. Three words of verse are Doric or epic
and are read as printed (Πελοποννάσου, τέτορες, Μεγιστία).

**The trimeter scanner.** `greek.scan_trimeter` (version 0.1) reads the spoken verse of tragedy, twelve
places in three metra (× — ◡ —). It tries every division of the syllables and takes the cheapest: a long
place resolved into two shorts, an anapaest in the first foot (elsewhere only in a name), two vowels run
together, a diphthong shortened inside a word (τοιοῦτος). It reports each such licence. All 1,004 undivided spoken
trimeters of the Ajax fit, none breaks Porson's law, which the scanner does not use, and a second model
pass scanned 93 by hand and found one wrong, a long alpha since added to the table
(`grc_quantities_ajax.yaml`) with the others of its kind. The Antigone added three small rules: a light reading
is preferred, slightly, before a stop and a liquid inside a word; a final short vowel may count as long before ῥ
(τί δὲ ῥυθμίζεις); and μή runs into a following εἰ- (μὴ εἰδέναι). No scan of the Ajax changed by them. All 912
spoken trimeters of the Antigone fit, and none breaks Porson's law (`grc_quantities_antigone.yaml`). The
Philoctetes added three rare ones, each tried only where nothing else fits or at a cost: βλ and γλ may leave a short vowel
short (ἔβλαστες), μή may run into α- or ε- (μὴ ἀφέλῃ), and ἐγώ into εἰμί. All its spoken verses fit, 36 of them divided
between speakers, except 736 and 759, which are a syllable out as Storr prints them (`grc_quantities_philoctetes.yaml`). Sung and
chanted verse is not scanned.

**The trochaic tetrameter.** `greek.scan_tetrameter` (version 0.1) reads the longer spoken line of early tragedy,
fifteen places in four metra (— ◡ — ×, the last metron a place short). From its fourth place on the line is a
trimeter, so it uses the trimeter's weights, licences and costs. A word should end after the eighth place; a line
without that break is allowed at a cost and reported as `metre-no-median-break`. The lines are named in the
manifest under `edition.metres`. All 114 tetrameters and all 429 trimeters of the Persians fit
(`grc_quantities_persians.yaml`), and so do the tetrameters near the end of the Philoctetes (lines 1402 to 1407).

**Where it is weakest.**
- Vowel length of α ι υ. A form in a hand quantity table takes its length from there. A form no table
  lists takes the long vowels its lemma's LSJ headword marks, carried onto the form's stem by matching
  letters, then those the lemma table gives, then the length its declension gives the ending
  (`weft.greek.quantity_from_lexicon`, after `weft lexica`); such a sound carries `conf: 0.8` and names LSJ in its provenance. Measured against the
  hand tables, which were checked against the hexameter, it agrees on 36 of 38 forms; the two it missed
  were endings LSJ cannot give (alpha purum, ἐπιθυμίᾱν), now given by the rule below. LSJ marks only some doubtful vowels, so what
  neither source knows is still read short; each draft report counts the sources (`quantity_sources`:
  table, lexicon, unmarked). Applied on 2026-10-30, it lengthened 155 tokens across the Greek works and
  changed no line's scansion. Headwords whose LSJ homographs mark them differently are left out.
  The headword list reads only the headword's own letters, so νίκη [ῑ] was missed until 2026-12-27. The
  lemma table (`grc_quantities_lemma.yaml`) now holds such lengths. An entry says which letters are long, which
  forms are excepted (the short future κρινεῖ beside κρίνω), and, where LSJ limits it, the kind of Greek:
  epic, tragic or prose (καλός has ᾱ in Homer, ᾰ in Athens). A work's kind follows its meter, or
  `quantity_dialect` in its manifest. These lengths also enter the scan of a line, and the meter wins: a line
  that would stop scanning keeps its first scan and is reported as `vowel-length-against-metre`.
  The lemma is the one corrected in `curated/` where there is a correction, so a change of lemma there calls
  for a new draft. An independent model pass checked two random samples of 200 changed words against LSJ
  (two errors in each, since corrected with their kinds).
  Endings, which LSJ has no reason to mark, come from the word's tag and lemma by the rules of Smyth's *Greek
  Grammar* (`weft.greek.long_endings`, each rule with its section): -ᾱ, -ᾱν, -ᾱς of the first declension (σοφίᾱ, not
  γέφυρᾰ, which the accent tells apart), the accusative plural τᾱ́ς against the third declension's παῖδᾰς, nouns in
  -ίᾱς, the old genitives in -ᾱο and -ᾱ́ων, the dual in -ᾱ, βασιλέᾱ and βασιλέᾱς outside Homer, and participles in
  -ᾱς, -ᾱσα, -ᾱσι and -ῡς. The rule reads both kinds of tag in use (Perseus and Universal Dependencies). It takes the
  tag corrected in `curated/` where there is one, so a corrected tag also calls for a new draft. An α under a lemma
  in -η is the Doric one, long, in verse only. The two short Doric plurals in Tyrtaeus are in his own table.
  Since 2026-12-28 finite verbs have their endings too (`finite_endings`): -ᾱσι of the third plural (ἴᾱσι, ἔᾱσι) and the ᾱ
  contracted in verbs in -άω (ὅρᾱ, προσηύδᾱ). An elided word is read with the ending it lost when the rest of that ending is
  there (φωνήσᾱσʼ). The crasis of καί is long, like that of the article (κᾱ̓γώ).
  The verse is used as a check: `tools/homer/meter_sound.py` lays the sound of each syllable beside the long or short place it
  fills. It showed 924 places in 21 books of Homer where the two did not agree. The dictionaries, not the verse, decided whether each vowel is long.
  Vowels that are short by nature and only lengthened for the verse stay short in the sound (Ἀπόλλωνα), and are listed with the reason in
  `tools/homer/meter_sound_known.yaml`. A few words LSJ calls lengthened for the verse in every place in Homer were marked long before this and
  still are (ἀθάνατος, κυανοχαίτης, ὑπεροπλίη, φυταλιή). A spelling Homer has with both lengths (πρίν, ἵκετο, ὀΐω) is settled for each place by the word's
  id in the poem's table. The tool now finds nothing unexplained in Homer, the spoken verse of Sophocles and the Persians, Tyrtaeus, or the
  poems of Sappho that have a meter row.
  An independent model pass checked 80 of the changed words of Homer, drawn at random, and every changed word elsewhere. It
  found one length wrong (ὀπωρινός) and one missing (πιείρᾱς), both corrected. No person has read them.
  Still read short: ἐπειδάν, which LSJ calls only probably long, the third declension's accusative plural in -ῡς, and vowels the
  verse cannot show, in a syllable that is heavy anyway, where no dictionary marks them.
- Koine: the New Testament manifests note that scholars differ on how far η and υ had moved by the
  first century. The scheme models the first century; the Epictetus (early second century) and
  Marcus Aurelius (late second century) pages relabel it to say their texts are later.
- Homer: the editor's accentuation of Πηληϊάδεω and the synizesis of -εω are not modeled in the
  sound row (Iliad manifest). The sound row phonemizes each word alone.
- Connected speech (pin 18): every Greek line also carries the line spoken whole, a row the reader
  turns on in Loom. An elided word is tied to the next (δ‿an.tʰrɔ́ː.pɔːn), and a clitic to its host:
  a word printed without an accent is a clitic, since Greek accents every other word, and it leans
  back if it is one of the enclitics (μοι, τε, γε, τις, the unaccented forms of εἰμί and φημί, and
  Homer's pronouns, told from the article οἱ by the treebank lemma), forward otherwise (ἐν, οὐ, ὁ).
  In a hexameter the first scheme also reads short each final long vowel or diphthong the scan
  shortens before a vowel (correption: καὶ ἡμῖν, [kàj]; μύθῳ Ἀθηναίης, [mýː.tʰɔj]); the later schemes
  do not. It misses the few shortened before a word that once began with w (καὶ ἔργῳ, Iliad 1.395). In Iliad 1 that
  is 215 correptions, 455 elisions, 281 enclitics and 108 proclitics. Not modeled: a final consonant
  carried into the next word's first syllable, crasis, and an enclitic's own accent before another
  enclitic (the edition prints it, and an accented word is not joined).

**What a specialist could improve.** Entries in the quantity tables; the digamma stem list and the
costs in the scanner; the Koine vowel and consonant tables in `greek.py`; a scheme for the language
of the Homeric poems, which the repository does not yet have.

## Modern Greek

**Scheme.** `alexandria-1911`, "Alexandria and Athens, about 1911: educated Modern Greek read aloud", the only one. It is used for
Cavafy's Ithaka, and it lives in `greek.py` beside the ancient schemes, because the letters and accents are the same. Its language code is
`ell`, so nothing in it touches a work in Ancient Greek.

- *Vowels.* There are five, and none is long by nature. η, ι, υ, ει and οι are all ee; αι is e; ου is oo. αυ and ευ are av and ev, or af and ef
  before a voiceless consonant.
- *Consonants.* β, γ and δ are v, a soft gh and the th of this. θ, φ and χ are the th of thin, f and kh. κ, γ and χ move forward before e and ee.
  μπ, ντ and γκ are b, d and g, with the nasal heard before them inside a word. σ is z before a voiced consonant.
- *ι as y.* An unstressed ι before a vowel is y in everyday words (γιὰ, χρόνια) and a syllable of its own in learned ones (περιπέτειες). The
  spelling does not tell them apart, so the edition marks the first kind with a curve under the letter, as Thumb does: γι̯ὰ.
- *Stress.* The three written accents have one value. The article, νὰ, θὰ, δὲν, καὶ, the prepositions and the short pronouns are said without
  stress, though most are printed with an accent.
- *The line spoken whole.* A small word is joined to the word it leans on. There a ν takes its place in the mouth from a following κ, π, τ, ξ or ψ and
  makes it voiced (στὸν πηγαιμὸ, stom-bee-ye-MO), except in a learned πτ or κτ, and a σ is z before a voiced consonant (τοὺς Λαιστρυγόνας, tooz).

**What it rests on.** Two books of the time: Albert Thumb, *Handbook of the Modern Greek Vernacular*, translated by S. Angus (Edinburgh, 1912), and
Hubert Pernot and Camille Polack, *Grammaire du grec moderne* (Paris, 1921), which describes the speech of Athens and marks what is learned. The
module gives the section for each rule. Whether an ι is y was looked up, word by word, in the Triantafyllidis dictionary (1998, at
greek-language.gr), which prints a pronunciation. In ἄγριο and πρωϊὰ the y rests on the count of the verse.

**Where it is weakest.** No description was found of the Greek of Alexandria, and nothing is claimed about the poet's own voice. Pernot says that not every
Athenian accepted the voicing after ν. Everyday speech dropped ν before θ, δ, φ and χ, and said φτ and χτ for πτ and κτ; the scheme keeps what the page prints, as
a reader of a poem with learned words in it might. Vowels that meet between two words are all sounded, and the meter is not marked.

**What a specialist could improve.** A source for Alexandria, or a description of how verse was read aloud about 1911; the list of words that take no
stress, which the module extends by analogy to ἂν, μὴ, σὰ and ποῦ; a rule for running vowels together in verse.

## Biblical Hebrew

**Schemes.**
- `tiberian`, "Tiberian: the reading the vowel points record, about AD 900 (after Khan)": qamets
  [ɔ], vocal shewa short [a], uvular r, ו as [v], pharyngeal ח and ע, emphatic ט צ ק, begadkefat
  softening.
- `modern-israeli`, "Modern Israeli Hebrew": weakened gutturals, no emphatics, qamets [a].

**What it rests on.** Geoffrey Khan, *The Tiberian Pronunciation Tradition of Biblical Hebrew*
(2020) (module). The pointing gives the vowels, dagesh gives gemination and hard stops, and the
cantillation accent gives the stressed syllable, so no quantity table is used. Shewa and
begadkefat follow "the standard grammars" (module; no grammar is named).

**Where it is weakest.** The manifest: the vowels are the Masoretes' of about AD 900, so "as first
written" reaches the pointing, not the period of composition. Vocal against silent shewa and
qamets gadol against qatan are guessed where the pointing is ambiguous. The verse-final silluq is
recovered from the sof pasuq.

**The divine name.** The Leningrad Codex writes YHWH with the vowels of the word read in its place
(the qere perpetuum, Gesenius §17c): יְהוָה is read ʾăḏōnāy and יֱהֹוִה ʾĕlōhîm. The sound row gives the
reading, with the written word's accent moved onto its stressed syllable, and the surface keeps
what is written. After a prefix (לַיהוָה) the reading changes the prefix vowel; that case is not
derived and is reported as `qere-perpetuum-prefixed`. The Shema is the first work where the name
occurs. How the name itself was pronounced before it was replaced in reading is not reconstructed.

**What a specialist could improve.** The shewa and qamets heuristics in `hebrew.py`, with a named
grammar; an earlier reconstruction as a scheme placed before `tiberian`, if one can be stated per
word.

**Aramaic.** The Aramaic chapters of Daniel carry the same Tiberian pointing, so Daniel 5 is read by this
module unchanged, under the language code `arc`. What differs is the morphology: the OSHB parsing strings are
prefixed A, and the verb-stem letters then mean the Aramaic stems (Peal, Pael, Haphel, Hithpeel and the rest),
which `treebank.py` decodes from its own table. Words written one way and read another (Ketiv and Qere) reach
the digital text as consonants without vowels, and their sound row is a reading supplied by the reader, which
the page's notes say.

**The Kaddish.** The Kaddish is Jewish Aramaic of the Talmudic period, known from prayer books rather than from a
Masoretic manuscript, and its pointing is a modern prayer-book pointing without cantillation. The Tiberian scheme
applies the Masoretes' sound values to that pointing: the nearest fully recorded reading, not a reconstruction
of the prayer's own time and place, so the work's confidence is low. With no accents to read, the stress is
declared in the edition (`stress_default: 1`, the final syllable, and `stress: 2` on the few words stressed on
the penult). The prayer-book text writes כָּל without maqaf; the module reads it, after any prefixes, as
qamets qatan (kol). The Ashkenazi pronunciation of the prayer (yisgadal v'yiskadash) is not yet a scheme.

**Official Aramaic.** The petition from Elephantine (407 BC) is written in Official Aramaic, also called Imperial
Aramaic, the language the Persian empire used for its business. The script writes consonants. It uses w, y, h and ʾ for some
long vowels and leaves every other vowel out. The scheme `imperial-aramaic` therefore reads a pointed form that Weft supplies
(`n` on each token), and every vowel in it is conjectural. Each distinct form has its ground in the edition's `vocalization`
map, and the word panel shows that ground with a confidence of 0.3. `weft draft` reports a form without a ground, and a form
whose consonants differ from the papyrus.

- *Vowels.* The nearest text with written vowels is the Aramaic of Daniel and Ezra, so a word found there takes its vowels from
  there, and where it departs from them its ground says so. A word that is not there follows the pattern of one that is, or the related Hebrew word. Names follow the Bible, or
  their Persian, Akkadian or Greek forms. What is left is a guess, and its ground says so. The Masoretes' vowel signs are more
  than a thousand years later than the papyrus. The murmured vowel [ə] in particular may still have been a full vowel in the
  5th century BC.
- *Written z for d.* The scribe writes z in words where later Aramaic has d: zy 'which', znh 'this', zhb 'gold'. The sound behind
  it was once [ð], and it is generally held to have become [d] before this time (Wikipedia, "Aramaic" and "Begadkefat"). The
  papyrus agrees. The word for sacrifice (dbḥn, line 28) had the same old sound, and the scribe writes it with d. So the scheme
  says [d], and the pointed form has ד where the papyrus has ז.
- *Consonants.* b g d k p t are read as stops everywhere, ו as [w] and ר as [r]. Their softening after a vowel is attested in
  later Aramaic, and when it began is not settled. שׂ is read [s], although the script still keeps it apart from ס.
- *Unwritten endings.* 'We', 'us' and 'our' are written with n alone where Biblical Aramaic has -nā. The scheme supplies the
  vowel. Some scholars may prefer to read the ending as it is written, without one.
- *Stress* is on the last syllable, or on the one before it in the forms that the accents of Daniel and Ezra stress there.

Specialists could improve all of this, and first of all the words whose ground says "a guess".

## Classical Chinese

**Schemes.**
- `old-chinese`: Baxter-Sagart (2014), version 1.1. Manifest labels date it to the compilation of
  each text (Sunzi, 5th to 4th century BC; Daodejing, 4th to 3rd century BC), approximate. No
  capitals: the model has no tones. The details panel shows the scholarly notation, brackets
  included.
- `tang`, "Tang: as Li Bai's generation read it, 8th century (Stimson, via Unicode)". Stimson's
  notation, with tone marks for level, rising, departing and entering.
- `mandarin` (pinyin) and `cantonese` (Jyutping), from Unihan.

**What it rests on.** Old Chinese readings are taken per character from Wiktionary's data modules,
each pinned to a revision id, into `pipeline/weft/data/lzh_oc_bs.yaml` (CC BY-SA 4.0). A character
Baxter-Sagart lacks falls back to Zhengzhang Shangfang (2003) and says so. Tang readings are Unihan
`kTang`, which follows Hugh M. Stimson, *T'ang Poetic Vocabulary* (1976). A character with no reading
of its own borrows one from a glyph variant (kZVariant, then kSemanticVariant) and says so.

**Where it is weakest.**
- Old Chinese is a reconstruction; brackets and parentheses mark uncertain segments (both
  manifests). Fallbacks to Zhengzhang: 56 characters in the Daodejing (90 tokens of 5,297); 58 characters in
  Sunzi (100 tokens of 6,083).
- Tang coverage is about 3,800 characters (Li Bai manifest). Characters with no Tang reading show
  ?: 25 characters in the Daodejing (35 tokens); 19 characters in Sunzi (34 tokens). Readings borrowed from variants: 為, 眾
  (and 於, 銳 and others in Sunzi).
- On the Sunzi and Daodejing pages the `tang` scheme is relabelled as the 8th-century reading of a
  much older text.
- Sunzi: the Old Chinese table lacks the departing-tone readings of 間 (jiàn, spy) and 應 (yìng),
  and three other readings; the Mandarin row shows the reading chosen and the Old Chinese row the
  nearest listed form (mandarin-reading-unattested, 46 tokens).
- Sunzi: about 960 reading choices in chapters 2 to 13 were made by hand and are draft.
- Daodejing: about 780 reading choices in chapters 3 to 81 were made by hand and are draft. The
  page cannot show fàn for 氾, yìng for 應 or jiàn for 間. Rhymes are marked only where the Baxter-Sagart rimes of
  the line-final words agree, so a rhyme on a character with only a Zhengzhang form, or inside a
  line, is not shown (the manifest lists the cases).

**What a specialist could improve.** Entries in `lzh_oc_bs.yaml` (a reading, or a better fallback
for the four characters outside Baxter-Sagart); Tang readings for the missing characters, which
need a source other than Unihan; Mandarin choices for polyphonic characters.

## Latin

All Latin schemes keep the classical penultimate stress rule (except the French method, below), so
every word needs its vowel length from a quantity table: `pipeline/weft/data/lat_quantities.yaml`,
plus per-work tables for the Bayeux Tapestry, Inter caetera, the Ninety-five Theses, the Res
Gestae and the Saer de Quincy charters. Entries follow Lewis and Short headword quantities plus inflectional endings, confirmed
against the hexameter for Ovid. A word missing from the table is reported as `quantity-unknown`.

**The Latin hexameter scanner.** `latin.scan_hexameter` (version 0.1) uses the same search over five
dactyls or spondees as the Greek scanner (`greek.hexameter_fits`). Vowel lengths come from diphthongs, the
work's quantity tables, the long marks on the lemma's Lewis and Short headword, and ending rules read from the
token's morphology; a vowel before another vowel is short. Line rules: elision of a final vowel or vowel + m
before a vowel or h, prodelision with est, position across word boundaries, muta cum liquida optional inside a
word. It fits all 779 lines of Metamorphoses 1, and `test_latin_hexameter_scanner_matches_hand_scansion`
requires it to equal the 11 hand scansions in Ovid's curated/. In a 25-line hand check before the book 1
quantity table existed, 24 were right; the miss (1.193, Ovid's lengthened -que) is now scanned correctly
through the table and kept as a hand scansion. Not modeled: lengthening in the arsis as a rule, and Greek
names absent from Lewis and Short (32 tokens in book 1 stay `quantity-unknown`).

**The Aeneid.** Each book has a table of its own (`lat_quantities_aeneid-1.yaml`, `-2.yaml`, `-3.yaml`, `-4.yaml`, `-5.yaml`, `-6.yaml`) that holds every form in it, and each line is
scanned from the lengths printed there. Where one form has two sets of lengths (*rēgīna* and *rēgīnā*), the commoner stands under
the form and the other under the word's id. `line_metres` in the manifest names the lines that are not one whole hexameter:
`hexameter-part` for a line Virgil left unfinished (three in book 1, ten in book 2, seven in book 3, five in book 4, six in book 5, two in book 6), and `hexameter~` for one whose last vowel is elided
before the next line (1.332, 1.448, 2.745, 4.558, 4.629, 5.422, 5.753, 6.602). A tie, U+0361, joins two vowels that the verse runs into one syllable, as in *aure͡is*
(1.726; also 1.41, 1.698, 3.578, 5.352, 5.697, 6.33, 6.280 and 6.412), and a diaeresis, U+0308, keeps two apart, as in *danaüm* or *iǖlus*, which has three syllables. All 4,755 lines of books 1 to 6 fit. Seven in book 1 need
a licence that a note on the line explains: a vowel left standing before another (1.16, 1.405, 1.617) and a short ending lengthened under the beat (1.308, 1.478,
1.651, 1.668). Three in book 2 need one, a short ending lengthened in the same way (2.369, 2.411, 2.563). Seven in book 3 need one: a short ending lengthened (3.91, 3.112, 3.464), a vowel left standing before another (3.74, 3.606; 3.211, where it is also shortened), and a last vowel that stays short before the *z* of *Zacynthos* (3.270). Five in book 4 need one: a short ending lengthened (4.64, 4.146, 4.222) or a vowel left standing before another (4.235, 4.667). Eight in book 5 need one: a short ending lengthened (5.284, 5.337, 5.521, 5.853), a vowel left standing before another (5.735; 5.261, where it is also shortened), the *ae* of *praeeunte* shortened (5.186), and a short *i* before the consonant *i* of *biiugo* (5.144). Two in book 6 need one: a short ending lengthened (6.768) and a long vowel left standing and shortened (6.507). 1.617, 3.12, 3.74, 3.517, 3.549, 5.320 and 5.761 have a spondee in the fifth foot.
A consonantal *i* is written `j`, as in *abjete* (2.16; also 2.442, 2.492, 5.589 and 5.663), and `cc` makes *hic* and *hoc* heavy before a vowel (*hicc*, 2.554). A later book is made with `tools/latin-epic`.

**Elegiac couplets in Latin.** `latin.scan_line(words, "pentameter", ...)` runs the same search against the
pentameter templates of the Greek scanner: two feet, each a dactyl or two longs, and a long; a word end; then two
dactyls and a last syllable of either length. A section of a Weft edition that declares `metre: elegiac` is scanned
as hexameter and pentameter by turns, as in Greek. All 40 lines of Sulpicia fit, from a quantity table that holds
every form of her text; one line has a hiatus, after the interjection *a* (3.17.3).

**Other measures in Latin.** `latin.measure_templates` holds the measures of Catullus. A hendecasyllable
(`hendecasyllabic`) opens with a foot of two longs, long and short, or short and long, and then runs long, short,
short, long, short, long, short, long, last. The limping iambic (`choliambic`) is an iambic line of six feet whose last
foot begins with a long. The Sapphic lines and the adonic are the Greek scanner's, with its `sapphic+2` and `adonic-2`
for a word that runs over the verse end. `sapphic~` is a line whose last vowel is elided before the next line
(11.19, 11.22). As in Greek, `metre:` may be a list with one name per line, and `null` leaves a line without a meter
row, as for the lost line 51.8. The other 323 lines of the 25 poems fit. One needs a licence that the page flags: the
short final o of *dabo* (13.11). 76.15 has a spondee in the fifth foot. *hoc* before
a vowel is heavy (hocc), as in 31.11. Not modeled: two shorts in place of a long in
the iambics and hendecasyllables, which none of these poems has, galliambics, glyconics and pure iambics.
`weft quantities <work>` drafts entries for a new work's unlisted forms: each form's lemma is looked up
in Lewis and Short (fetched by `weft lexica`), and the vowels its headword marks long are carried onto
the form's stem. The proposals go to `gen/quantities-proposed.yaml` for review and reach no page until
copied into a table. With the Res Gestae's own table withheld, 90% of the long marks it places agree
with that table; it finds about 60% of the long vowels, because a headword shows the stem and not the
ending, and a reviewer adds the endings.

**Schemes.**

| Id | Label | Used by | What it represents |
|---|---|---|---|
| `classical` | Classical: restored pronunciation of Cicero's and Ovid's Rome | first for Catullus, Virgil, Ovid, Sulpicia, the Res Gestae, the graffiti of Pompeii (relabeled for everyday speech, and applied to the writers' own spellings), the Vindolanda letters (relabeled for the garrison in Britain about 100), the Passion of Perpetua (relabeled for Carthage about 203; its manifest says what the scheme does not capture) and Bede (relabeled for Northumbria about 731); third for Luther; second elsewhere | after W. S. Allen, *Vox Latina*: c and g hard, v as w, ae as ai, length audible |
| `ecclesiastical` | Ecclesiastical: Italianate church Latin | second for Catullus, Virgil, Ovid, Sulpicia and the Res Gestae; second of three for Luther | soft c and g before front vowels, v as v, ae as e, length heard only in stress |
| `anglo-norman` | As first read: Latin in Normandy and Norman England around 1070 (approximate) | Bayeux Tapestry | c before front vowels ts, g and j dʒ, h silent, u as French u, s between vowels z |
| `danish-medieval` | As first read: Latin in Denmark around 1200 (approximate) | Saxo, Gesta Danorum (Holder 1886) | c before front vowels s, ti before a vowel s (Holder writes ci), g hard, consonantal u and w v, qu kv, h sounded but k in michi, th t, length heard only in stress |
| `anglo-latin` | Anglo-Latin: as a clerk in England read Latin around 1215 (approximate) | Magna Carta; the Saer de Quincy charters; Henry I's Charter of Liberties (relabeled for 1100) | soft c ts, soft g and j dʒ, h silent, v as v, s between vowels z |
| `italian-humanist` | As first read: Latin in northern Italy in the 1480s (approximate) | Pico; Inter caetera | Italian vowels, soft c ch, gn ny, sc sh, ti ts, h silent, s between vowels z |
| `low-countries` | As first read: Latin in the Low Countries around 1500 (approximate) | Erasmus | Dutch vowel values long in open syllables, u as Dutch uu, g a fricative, ch kh, ti ts |
| `tudor-english` | As first read: Latin in England around 1516 (approximate) | More | English long values in stressed open syllables at an earlier stage of the Great Vowel Shift, ti as si |
| `german-humanist` | As first read: Latin in Saxony around 1517 (approximate) | Luther, Ninety-five Theses | German lengthening rule, c before front vowels ts, g hard, qu kv, v as f, final devoicing |
| `as-first-read` | As first read: in the author's own country's manner (approximate); each work names its manner | Descartes and Newton | per section `dialect`: english (1680s English method) or french (1640s French method, final stress, nasal vowels) |

Manifests relabel some of these for their page (Erasmus, Pico, Inter caetera, More, Luther, the
Res Gestae).

**What it rests on.**
- `classical`: Allen, *Vox Latina* (module). The Res Gestae table marks hidden quantities where the
  handbooks agree, after Allen and Cicero, *Orator* 159, and lists disputed ones in its header.
- `as-first-read`: "contemporary grammars and later accounts (W. S. Allen, Vox Latina, appendix)"
  (module comment).
- `low-countries`, `tudor-english`, `italian-humanist`: Middle Dutch sound history and the later
  Dutch school tradition; English sound history; Italian sound history and the later ecclesiastical
  tradition (module comments). The notes for Erasmus and More cite Allen's appendix on national
  pronunciations. No period grammar is named.
- `german-humanist`: the later German school pronunciation of Latin, Early New High German sound
  history, and humanist complaints such as Erasmus's *De recta pronuntiatione* (1528) (module).
- `anglo-norman`: Old French sound history, Anglo-Norman spelling and the captions' own spellings
  (PRELIUM, EDIFICARE), Roger Wright's argument on the reading of Latin before and after the
  Carolingian reform, and Allen's appendix on French reading (module). The notes cite Pope, *From
  Latin to Modern French* (1934), and Wright, *Late Latin and Early Romance* (1982).
- `danish-medieval`: the Paris and German schooling of Danish clergy (Absalon, Anders Sunesen,
  William of Æbelholt), Old Danish and Old Norse forms of church names (Sidsel and Sesselja from
  Cecilia, Mikkel from Michael), Old Danish sound history (þ to t, no z), the medieval spellings of
  Holder's text (gracia, celum, Syuardus, michi), and the quantitative verse of Saxo and
  Anders Sunesen for keeping the penultimate rule (module).
- `anglo-latin`: spelling and French and English sound history (key); no work is named. The
  charters' quantity table follows Lewis and Short, with the charter vocabulary (elemosina,
  warantizo, ius patronatus) after Niermeyer and Du Cange (manifest).

**Where it is weakest.**
- Every national scheme is labeled approximate. None rests on a description by the author.
- `anglo-norman`: u as [y], silent h (Harold may have kept his), and whether qu was still [kw]
  (module).
- `danish-medieval`: c before front vowels as s rather than ts; g kept hard (Danish Jørgen may
  show a soft g); h sounded; v rather than w; vowel length not heard; Norse names stressed by the
  Latin rule, where a Dane may have stressed the first syllable. Consonantal u is found from the
  spelling, so a consonant followed by uu (seruus) is read as two vowels unless the quantity table
  gives the word (module).
- `german-humanist`: v as f; v or w is also possible (module and manifest). The module has no eu
  diphthong, so seu is read as two syllables (Luther manifest).
- `italian-humanist` on Inter caetera: the scheme was built for northern Italy and voices s
  between vowels, which a Roman or Spanish-born chancery reader may not have done (manifest).
- Abbreviations and misprints are read through the quantity tables (Luther and Res Gestae
  manifests), so a table entry decides both length and the word that is sounded. Forms that differ
  only in a final long vowel share one entry, so the classical reading shows one length for both
  (Luther manifest).
- `anglo-latin` on the Duglyn charter: the scheme was built for England about 1215, and the charter
  was most likely written by a clerk in Scotland, whose Latin may have differed in ways not
  modeled (manifest). Medieval spellings (Vniuersis, hec, Scocie) are shown as written, and the
  quantity table restores the classical spelling so that the classical reading is classical
  (manifest). Personal and place names take no long vowels unless a Latin form is attested.
- Each word is phonemized alone; verse elision is not modeled (Ovid manifest).

**What a specialist could improve.** Quantity-table entries, especially hidden quantities and
medieval words keyed by their classical stems; the rule functions in `latin.py` (`_humanist`,
`_german`, `_norman`, `_danish`, `_national`) for a named period grammar; an eu diphthong; a separate
southern Italian or Roman reading for the papal chancery.

## Sahidic Coptic

**Schemes.**
- `sahidic`, "Sahidic, 4th-5th century (approximate reconstruction)": letter values after Peust: ⲃ a
  bilabial fricative, ⲏ a close e against ⲉ an open e (reduced to ə when unstressed), ⲟ an open o
  against ⲱ a close o, ϫ the affricate of church, ϭ a palatalized k, ⲑ ⲫ ⲭ aspirates. The Greek
  letters for voiced sounds in Greek words (ⲅ ⲇ ⲍ) are read k t s. A consonant with no vowel beside
  it is read as syllabic, with ə before it. A doubled vowel is read as the vowel followed by a glottal
  stop. Stress falls on the last syllable with a full vowel; Greek loanwords keep the Greek accent.
- `bohairic`, "Modern Coptic church pronunciation (Greco-Bohairic), applied to Sahidic spelling": the
  reformed pronunciation taught since the 1850s, how a reader trained in today's liturgy would sound
  the letters. The church reads Bohairic, not Sahidic, so this is a convention applied to a text it
  was not made for, not a tradition of reading this text (module).

**What it rests on.** Peust, *Egyptian Phonology* (1999), for the letter values; Layton for the
reading of a doubled vowel; the letter table published by the Coptic Orthodox Diocese of the
Southern United States for `bohairic` (module). The accent of Greek loanwords and the list of
unstressed particles are in `pipeline/weft/data/cop_stress.yaml`. Lemma and morphology come from
UD_Coptic-Scriptorium (CC BY 4.0), which annotates a different digital text of Mark; spelling
differences are normalized before the two are compared, and what remains is reported as
`edition-differs-from-treebank` (manifest). Glosses are hand-written against the treebank's lemmas,
with Crum's *Coptic Dictionary* (1939) and Lambdin's *Introduction to Sahidic Coptic* (1983) as
references (manifest).

**Where it is weakest.** The edition prints no supralinear strokes and no punctuation, so the
syllabic vowel is supplied by rule rather than read from the manuscript (manifest). That Greek
loanwords keep the Greek accent is an assumption (manifest). The value of ⲩ standing alone in Greek
words may already have shifted (key). Each word is phonemized alone.

**What a specialist could improve.** The stress table and the particle list in `cop_stress.yaml`;
the syllabic-consonant rule and the Greek-letter values in `coptic.py`; the normalization list used
to compare the edition with the treebank's text.

## Old Tamil

**Schemes.**
- `old-tamil`, "Old Tamil: as the Kural was likely first recited (approximate)": the six stops
  voiceless initially and doubled, voiced after a nasal and between vowels; c a palatal stop; ṟ a
  trill, ṟṟ an alveolar stop; ḻ the retroflex approximant; the āytam a weak fricative of unknown
  value; final shortened u.
- `modern`, "Modern Tamil recitation": c as s, k between vowels as gh, ṟṟ as tr, glides before
  initial e and o.

No syllable is capitalized: the module states that Tamil stress does not distinguish meaning.

**What it rests on.** "The description of sounds in the Tolkāppiyam and the usual reconstructions of
Old Tamil" (module). No modern reconstruction is named. The sound is computed from a hand ISO 15919
transliteration, checked against the script by `tamil_to_iso`.

**Where it is weakest.** The date of the text is uncertain (4th to 6th century AD, with earlier
estimates), so the reading is "an approximation of an approximate period" (manifest). The values of
c, ṟ, ṟṟ, ḻ and the āytam are the least certain. Sandhi across words is written but not modeled.

**What a specialist could improve.** Consonant allophony and the āytam in `tamil.py`, with a named
reconstruction; the transliterations in `texts/tamil-tirukkural/edition.yaml`.

## Runic inscriptions (Proto-Norse and Old East Norse)

**Scheme.** `as-carved`, "As carved: Proto-Norse around 400, Old East Norse around 800". One scheme;
each token's `dialect` (pn or oen) selects the rules. The Proto-Norse z is a buzzing sound; Old
Norse ʀ is "between z and r"; v and w are both w; stress always on the first syllable. There is no
second scheme.

**What it rests on.** The module does not cite a source. Sound is derived from each word's scholarly
normalization in each runic work's `edition.yaml` (`texts/runes-*/`), never from the runes, because the younger futhark has
16 runes for about 30 sounds.

**Where it is weakest.** Runes do not mark vowel length or many consonant contrasts; the sound
inherits every choice in the normalization (manifest). The Gallehus runes survive only in
18th-century drawings.

**What a specialist could improve.** The normalizations, with a named edition; the values of z and
ʀ and of the fricatives in `runic.py`; a citation for the scheme as a whole.

## Old Irish

**Scheme.** `old-irish`, "Old Irish of the 9th century (reconstructed, approximate)". One scheme. Each
consonant broad or slender by the vowel letters around it; after a vowel, single c t p are g d b and
single b d g m are the fricatives β ð ɣ and nasal β̃; ch th ph are x θ f; initial and doubled l n r
are the strong sounds L N R; nd is N; stress on the first syllable, or the first after a pretonic
preverb; unstressed short vowels ə.

**What it rests on.** Thurneysen, *A Grammar of Old Irish* (1946), and Stifter, *Sengoídelc* (2006)
(module). Old Irish spelling does not write the lenition of b d g m, the nasalization of a vowel, the
stress of a compound verb, or a division into words, so the sound is read from a normalized spelling
in each token's `n`: long vowels marked, a dot for unwritten lenition (ṁenma), n- for nasalization,
· after a pretonic preverb, a hyphen before an enclitic, a diaeresis for hiatus (ru·biäm). The
normalization is Weft's, draft. In Pangur Bán every line counts seven syllables, as the metre
(deibide) requires; a test holds the count.

**Where it is weakest.** The quality of a consonant after e, the value of unstressed final vowels,
and whether nd and mb were already n and m. Reading every unstressed short vowel as ə flattens
distinctions the 9th-century spelling still keeps. The respelling does not show broad and slender.

**What a specialist could improve.** The normalization of Pangur Bán, token by token; the
treatment of unstressed vowels; the lenition of consonants after l and r, which the module applies
to b d g m.

## Middle Welsh

**Scheme.** `middle-welsh`, "Middle Welsh of the 12th and 13th centuries, the language of the
manuscripts (approximate)". One scheme. Stress on the last syllable but one; y clear (ɨ) in a final
syllable and obscure (ə) before it, and in the proclitics; u a close rounded vowel (ʉ); ll ɬ, ch x,
dd ð, f v, ff f; the nasal mutation (ngh, mh, nh) and rh voiceless; w and i consonants before a vowel
where modern spelling has them so.

**What it rests on.** D. Simon Evans, *A Grammar of Middle Welsh* (1964), and Morris-Jones, *A Welsh
Grammar* (1913) (module). The manuscripts write the sounds inconsistently (u and v for v, d for both d
and dd, t for d, gu for gw), so the sound is read from a normalized spelling in each token's `n`,
written in modern Welsh letters with the word's medieval form kept (frein, neithiawr). The
normalization is Weft's, draft.

**Where it is weakest.** The value of u and of the diphthongs au and eu, which changed in this period;
vowel length, not modeled; and the poems' composition in an older language than the manuscripts'.
The Gododdin may be centuries older than its copy, with the stress then on the final syllable: the
scheme reads the manuscript's Welsh, not the poet's, and says so.

**What a specialist could improve.** The normalizations, token by token; a second scheme for Old
Welsh (final stress, the older vowels) for the Gododdin and the oldest poems.

## Old English

**Scheme.** `west-saxon`, "Late West Saxon, around the year 1000". One scheme. Stress on the first
syllable of the root; ge-, be- and, on verbs, a-, for-, of-, on-, to-, un-, ymb- unstressed.
Palatal c and g, sc, cg, voicing of f s þ between voiced sounds, and h by position. be and ge
before a or o are the root's diphthong (bearn, geard), not the prefix. Cædmon's Hymn relabels the
scheme for its two copies: the Northumbrian copy of about 737 is read from its own words, respelled
in the edition's `n` field in the letters the rules read (uard as ward, dryctin as dryhtin).

**What it rests on.** Consonant rules after Mitchell and Robinson, *A Guide to Old English*
(module). Vowel length comes from the edition's marks (Harrison and Sharp), corrected by
`pipeline/weft/data/ang_quantities.yaml` (values after Clark Hall, *A Concise Anglo-Saxon
Dictionary*), then from the hand-annotated lemma, whose macrons carry over along a shared prefix.
`ang_prefixes.yaml` lists prefixes the rules cannot see without the part of speech.

**Where it is weakest.** Palatal c and g are inferred from spelling; an edition that dots them
would remove the guess (manifest). Forms that diverge from their lemma before the last macron are
reported `quantity-uncertain`; across the whole of Beowulf (17,394 words) the draft reports none. Compound stress relies on the editor's hyphens, and a hyphen also
makes the second element begin as a word does (middan-geard has the y sound). The Northumbrian of
Cædmon's Hymn is sounded by West Saxon rules: its words and endings are its own, its sound values
are the later standard's.

**What a specialist could improve.** The quantity table (three entries at present) and the prefix list;
the palatalization rules in `oldenglish.py`; a second scheme, since none is offered; an early Northumbrian scheme for Cædmon's Hymn and the
other 8th-century records.

## Middle English

**Scheme.** `london-1390`, "London English as Chaucer and his first hearers likely spoke it, about
1390". It is the scheme for Chaucer, from before the long vowels shifted: name has the vowel of father, swete the
vowel of they, ryde the vowel of machine, hous the vowel of goose. gh is sounded, as are the k of
knight and the l of folk. The page shows each word respelled in English letters with the stressed
syllable in capitals, and under each line its syllable count.

**What it rests on.** A hand-made lexicon, `pipeline/weft/data/enm_lexicon.yaml`: every spelling in
the text with its sound in IPA, stress and syllable breaks. Middle English spelling does not say
which long e or o a word has (open as in heeth, close as in swete), so the rules cannot do this
alone; each entry was set from the word's source (Old English, Old French, Latin), its rhymes and
its later history, after the accounts in Skeat's edition and the handbooks of Chaucer's
pronunciation. One rule works on top of the lexicon: a final -e is sounded, except before a word
that begins with a vowel or with a weak h (he, his, him, hem, hir, hath, have, hadde, and French
words with silent h). The edition can overrule it for one word in one line (`e: "-"` or `"+"`),
give a word a different sound in one line (`n: "/ˈkaun.tər.bri/"`, for syncope or a homograph),
or say how many syllables a word counts for where it glides into the next (`m: 1` on many in
"many a"). The meter check counts each line: ten syllables, nine when the line opens on the
stress, and one more allowed at the end if it is weak. A line that Chaucer wrote longer is
declared in the edition (`extra: true`) and reported, not flagged.

**Where it is weakest.** Open against close long e and o: readers and handbooks disagree on single
words, and Chaucer himself rhymes the two now and then (the Prologue has twelve couplets that do
not rhyme exactly as reconstructed, the Knight's Tale 20, the Miller's Prologue and Tale eleven, and the Wife of Bath's Prologue and Tale eight; they are left as they are. In the Pardoner's Prologue and Tale every couplet rhymes, because a word with two recorded sounds, such as rede or lere, takes the one the rhyme asks for; in the Nun's Priest's Prologue and Tale four couplets do not, in the Reeve's Prologue and Tale one does not, in the Cook's Prologue and Tale all do, in the Franklin's Prologue and Tale eleven do not, in the Merchant's Prologue, Tale and Epilogue two do not, in the Clerk's Prologue and Tale all do (there the check follows the stanza, ABABBCC in the Tale and ABABCB in the Envoy), in the Friar's Prologue and Tale two do not, and in the Summoner's Prologue and Tale one does not). Whether a final -e was sounded in
a given line is decided by the count, and a line can often be made to scan in two ways. Stress
inside the line is not checked by the build, only the number of syllables; the Prologue was
swept once for words whose stress fell off the beat, and nine were left as real inversions; the Knight's Tale was swept the same way, and 22 were left; the Miller's Prologue and Tale was swept the same way, and twelve were left, and so was the Wife of Bath's, where fifteen were left, the Pardoner's, where 20 were left, the Nun's Priest's, where ten were left, the Reeve's, where four were left, the Cook's, where none was left, the Franklin's, where nine were left, the Merchant's, where 30 were left, the Clerk's, where 21 were left, the Friar's, where eight were left, and the Summoner's, where twelve were left. French words are stressed where the
rhyme or the count asks (vertú, licóur, coráge), which is a judgment in mid-line. A word not in
the lexicon is spelled out letter by letter and reported `pron-not-in-lexicon`; the General Prologue,
the Knight's Tale, the Miller's Prologue and Tale, the Wife of Bath's Prologue and Tale, the Pardoner's Prologue and Tale, the Nun's Priest's Prologue and Tale, the Reeve's Prologue and Tale, the Cook's Prologue and Tale, the Franklin's Prologue and Tale, the Merchant's Prologue, Tale and Epilogue, the Clerk's Prologue and Tale, the Friar's Prologue and Tale and the Summoner's Prologue and Tale report none. Initial th is voiced in the small words (the, that, this, ther, they), as
Chaucer's rhymes on "to thee" suggest, and voiceless elsewhere; the change was under way and a
reader of 1390 may have said either.

**Northern speech.** The two students of the Reeve's Tale speak a northern English, and the page sounds it as Skeat spells it: a long a
where London has open o (na, swa, ham, banes), and the endings and words as printed (gas, slyk, whilk). The lexicon marks each such
spelling `# northern`. Where a spelling is also a southern word (na, hethen), the students' word has its sound in the edition. The other
speakers keep the London forms. How exactly Chaucer's readers would have said these words is not known.

**What a specialist could improve.** The lexicon's long e and o, entry by entry; the 288 hand
marks in the Prologue's edition, the 768 in the Knight's Tale, the 236 in the Miller's, the 549 in the Wife of Bath's, the 267 in the Pardoner's, the 277 in the Nun's Priest's, the 161 in the Reeve's, the 44 in the Cook's, the 486 in the Franklin's, the 485 in the Merchant's, the 427 in the Clerk's, the 180 in the Friar's and the 283 in the Summoner's; a foot-by-foot scansion in place of the count; a second scheme
for a later or a northern reading. The lexicon (8,286 spellings, the Norfolk letters' among them) covers the General Prologue, the Knight's Tale, the Miller's Prologue and Tale, the Reeve's Prologue and Tale, the Cook's Prologue and Tale, the Wife of Bath's Prologue and Tale, the Pardoner's Prologue and Tale, the Nun's Priest's Prologue and Tale, the Franklin's Prologue and Tale, the Merchant's Prologue, Tale and Epilogue, the Clerk's Prologue and Tale, the Friar's Prologue and Tale and the Summoner's Prologue and Tale only: each new tale
needs its new words added (`tools/chaucer/README.md` says how a tale is made, step by step). A spelling shared by two words (see for the verb and for the sea, dede for deed and for dead, sone for son and for soon) has one
entry, and the other word is given its sound line by line in the edition.

**Norfolk, 1477.** `norfolk-1477`, "Norfolk English of about 1477 (approximate)", is the scheme for the letters of Margery Brews, her
mother and the clerk Thomas Kela. It stands between Chaucer and Shakespeare, when the long vowels had begun to move and had not
finished. It is not a second lexicon. The spellings of the letters are entered with the sound the word had for Chaucer, and a short
list of rules carries each one forward:

- a final -e is not spoken. The letters add it and drop it freely (welefare, welefar; wolde, wold);
- close long e is ee and close long o is oo, as today (me, kepe; good, moder);
- old long i is a glide, ey (tyme, my), and old long u a glide, oh (down, yowe);
- gh is silent before t, and -yght rhymes with a word like "white" (ryght, nyght);
- long a has moved forward to the a of bad, held long (lady, made);
- open long e and o and the other diphthongs stay as they were for Chaucer.

The rules rest on H. C. Wyld, *A History of Modern Colloquial English* (1920), who collected the telling spellings of Margaret Paston,
the mother of Margery's husband: agryed, symed and wypyng for agreed, seemed and weeping; must and Munday; abeyd for bide; wright for
write and kawt for caught (pp. 67, 223, 305). The weakest rule is the one for long u. Only a few spellings
show it, and Wyld is careful with them. He argues all the same that long u must have begun to move once long o took its place, and that some
speakers in the east may already have said it as in "now" (pp. 229-231). How many people in
one Norfolk house spoke in this way in 1477, and how evenly, is not known, so the confidence is low.

Some spellings are signs of the place. Norfolk writers put qu or qw for wh (qwech for which, in Margery's own letters later), and Kela
writes Swhyer for squire. x stands for sh in some Norfolk letters (xuld for should), though not in these four. Wyld takes the qu to mean a wh with a
strong breath (p. 311), and the page sounds wh so. The f in hafe, loffe and leffe is sounded v. A specialist could
improve the glides, the vowel of made and lady, which Wyld (pp. 194-195) thinks had moved further still and others think had not moved yet, and the
stress of the French words.

## Old Norse

**Schemes.**
- `old-norse`, "Old Norse: reconstructed Old Icelandic, around 1200" (Snorri's manifest relabels it
  "around 1220"). Long vowels pure and long; ö read as ǫ; v as w; f as v between voiced sounds; g
  a fricative after a vowel; hv as xw; hl, hr, hn voiceless. Stress on the first syllable.
- `modern-icelandic`, "Modern Icelandic: how the Edda is read aloud in Iceland today": á ow, é ye,
  au öy, ll tl, nn tn after a long vowel, hv kv, epenthetic u before final r.

**What it rests on.** E. V. Gordon, *An Introduction to Old Norse*, and Haugen (module; no Haugen
title is given). The normalized spelling marks length, so no quantity table is used.

**Where it is weakest.** The editions' ö covers both ǫ and ø and is read as ǫ by default (Eddic
and Snorri manifests). For Snorri, ǫ and ø were merging about 1220 and long vowels may have begun
to change. Grettis saga is read from IcePaHC's modern Icelandic spelling, so its Old Norse reading
is reconstructed from modern forms; its notes date the saga to about 1310, later than the scheme.

**What a specialist could improve.** A per-word distinction of ǫ and ø; rules in `norse.py` for a
later date (about 1300) as a separate scheme; old forms for Grettis saga.

## Old East Slavic

**Schemes.**
- `orv1100`, "Old East Slavic about 1100 (approximate)": the language of Rus' when the chronicle was
  compiled in Kiev. The jers ъ and ь are still sounded, as very short vowels; ѣ is a close e,
  distinct from е; ѧ and ꙗ are the same sound as я, the nasal vowels having been lost; ы is a back
  i; г is a stop; consonants before ь, я and ю are soft; syllables are open. Both schemes read the
  hand-typed reading form `n` of the edition (abbreviations written out, superscripts lowered), not
  the manuscript spelling.
- `ru`, "Read as Russian today (a convention)": the text as a reader of Russian reads it aloud in a
  class on the history of the language: ъ silent, ь a soft consonant, ѣ as е, modern vowel
  reduction, final devoicing. A convention of reading, not a reconstruction. In the birchbark letters
  the strong jers are first read as о and е, as they are in Russian.
- `novgorod`, "Old Novgorod, about 1100 to 1400 (approximate)": the birchbark letters. It is
  `orv1100` with two differences. ц and ч are one sound, a soft ts. The jers go by the date of the
  letter: in the letters of about 1100 every jer is sounded, and in those from 1200 on the weak ones
  are silent and the strong ones are о and е. A section says which with `dialect: early` or `late`.
  The rest of the dialect, such as the ending -е in игѹмене, is in the spelling. The reading form `n`
  undoes the everyday spelling, which wrote о for ъ and е for ь or ѣ.

**What it rests on.** For `novgorod`: A. A. Zaliznyak, *Древненовгородский диалект* (2nd ed., 2004),
chapters 1 to 3, and the text and grammar of UD Old East Slavic Birchbark (CC BY-SA 4.0). For
`orv1100`: the handbooks of Russian historical phonology, which rest on the spelling of
dated manuscripts and birchbark letters: Shakhmatov; Kuznetsov; Shevelov, *A Prehistory of Slavic*
(1964); Schenker, *The Dawn of Slavic* (1995) (module). The text is Weft's transcription of the
Laurentian copy of 1377 as printed by Karsky in *Полное собрание русских летописей*, vol. 1 (1926),
checked against the OCR of the scan with declared corrections (manifest). No treebank is used:
TOROT covers the chronicle but is licensed NC (manifest).

**Where it is weakest.** The jers: their loss in weak position is dated to the 12th century, so at
1100 the weak ones were fading, and the scheme treats every written jer alike; the module calls this
its weakest point. The value of ѣ varied by region, and г in Kiev was probably a fricative, which is
not shown. The manuscript does not mark stress; it is hand-entered in `n` from the stress of the
same words in Russian and Ukrainian and from the accent paradigms of the handbooks (module and
manifest). Softening before е, ѣ and и is assumed and not marked. The years, written in letter
numerals, are read as numbers; the number words are not reconstructed (manifest). In `novgorod` the
change of the jers was gradual, and the two dates are a simplification; the later move of ѣ toward i
and the assimilation of consonants after the jers fell are not shown; the stress is mostly that of
modern Russian.

**What a specialist could improve.** The stress marks in `texts/primary-chronicle-varangians/edition.yaml`
and `texts/birchbark-letters/edition.yaml`;
the jer rule and a southern variant with fricative г in `oldeastslavic.py`; the regional value of ѣ.

## Persian

**Schemes.**
- `early`, "Early New Persian: as spoken around 1100 (approximate)": majhul ē and ō kept apart from
  ī and ū; w as [w]; xw a rounded kh; the old diphthongs ay and aw; q and ġ distinct; d after a
  vowel in the same morpheme as ð. Stress by the modern rules.
- `modern`, "Modern Iranian Persian": the mergers, æ and ɒ, v for w.

**What it rests on.** The grammarians, early manuscripts, and Dari and Tajik (module). The notes
cite Lazard, *La langue des plus anciens monuments de la prose persane* (1963), for phonology, and
Whinfield's notes; the rubāʿī meter follows Elwell-Sutton, *The Persian Meters* (1976), and
Farzaad's division of the line. The sound is computed from a hand transliteration that writes every
vowel.

**Where it is weakest.** Stress is placed by the modern rules, "the least certain part of the
reconstruction" (module); the ð rule and the vowel qualities are approximate (manifest). Short
vowels are supplied from Whinfield's notes, the meter and the dictionaries and are checked against
the script only for its letters. The metre's licenses are a reciter's judgment.

**What a specialist could improve.** The stress rule and the ð rule in `persian.py`; the
transliterations in `texts/persian-rubaiyat/edition.yaml`.

## Middle Mongolian

**Scheme.**
- `mm-1250`, "Middle Mongolian, mid-13th century (approximate)", the only scheme: vowels a e i o u ö
  ü, with ö and ü front rounded; stops and affricates contrast in aspiration rather than voicing;
  q uvular and γ a voiced uvular fricative; h a plain h; two vowels in hiatus said as two
  syllables; stress on the first syllable. There is no second scheme because a modern Khalkha
  reading would mean substituting modern words, not reading these (module).

**What it rests on.** The Ming transcription itself: which Chinese characters the transcribers chose
for which sounds (aspirated initials for t, č, k, q and unaspirated for d, j, g, b, as Shiratori's
preface also notes); the Uyghur-script spelling of later Mongolian; and comparison with modern
Mongolian (module). The sound is derived from the romanization row, not from the Chinese characters
read aloud. That row is Shiratori's romanization (1943) converted by rule into current conventions
and hand-corrected for eighteen words, each correction marked in the word's provenance (module and
manifest). Two sensors test it against the Ming spelling: the shoulder marks 舌 and 中 (every r has
its mark, every mark its r or q) and vowel harmony (manifest).

**Where it is weakest.** The whole scheme is a reconstruction (manifest `sound_confidence: low`). The
aspiration contrast is inferred from the Chinese characters; the hiatus written ' may already have
been a long vowel by the 14th century, and the scheme does not decide where; first-syllable stress
is assumed and not attested for the period (module and manifest). The romanization is a
transcription of the Ming spelling, not a reconstruction of the lost Uyghur-script original. The
shoulder-mark sensors report disagreements as telemetry rather than failures, because the base text
sometimes omits a mark.

**What a specialist could improve.** The conversion rule and the eighteen `n` overrides in
`texts/secret-history-mongols/edition.yaml`; the vowel values and the aspiration reading in
`mongolian.py`; evidence for where hiatus had become length.

## Japanese

**Schemes.**
- `edo-1686`, labeled in the manifest "Edo, 1680s and 1690s: as Bashō's contemporaries spoke
  (approximate)": medial は as wa; づ and ぢ as dzu and dji; え, ゑ and medial へ as ye; medial -afu
  as ō.
- `modern`, standard Hepburn.
- `heian-1008`, labeled "Kyoto, c. 1008: as a lady of her court may have read it aloud (approximate)",
  for the diary of Murasaki Shikibu: は ひ ふ へ ほ as fa fi fu fe fo inside a word too (おもふ is o-mo-fu),
  and the particle は as fa; ゐ ゑ を as wi we wo, apart from い え お; え as ye; no long vowels. The other
  consonants are those of `teika-1235`.
- `teika-1235`, labeled "Kyoto, c. 1235: as Teika's generation read a poem aloud (approximate)", for
  the Ogura Hyakunin Isshu: initial は ひ ふ へ ほ as fa fi fu fe fo and medial as wa i u ye wo; ち and つ
  as ti and tu; ぢ and づ as di and du, apart from じ zhi and ず zu; せ as she; お and を as wo. A pair of
  vowels left by a lost medial f stays two vowels and two morae (てふ is te-u, おもふ o-mo-u), because the
  long vowels of later Japanese are dated after about 1300.
- `tokyo-1915`, labeled "Tokyo, c. 1915: educated speech", for Akutagawa's Rashōmon. It is `hepburn` with two things added: g inside
  a word, and the particle が, as one nasal sound (written ng, as in singer), and short i and u whispered between two voiceless
  consonants (written ĭ and ŭ: した is shĭ-ta). くゎ is ka, え e, を o.
- `hepburn`, the modern reading in Hepburn, with long vowels (てふ is chō). An apostrophe in a token's
  reading keeps a verb's final ふ a separate vowel (おも'ふ is omou).

Hyphens divide morae; pitch accent is not marked in any scheme.

**What it rests on.** Reconstructions that keep づ and ぢ distinct into the 1600s, and the
Portuguese missionaries' spellings around 1600 (Rodrigues) for ye (module). The sound is computed
from each token's reading in historical kana.

**Where it is weakest.** The dzu of づ, the ye of え and ゑ, and the ō of medial -afu are each
uncertain by the 1680s (manifest and key). The module reads a token written only は as the
particle wa; a noun spelled は alone would be misread. Pitch accent is absent.

For `teika-1235` the weakest points are the date at which vowel pairs fused, taken as about 1300 for
every word alike, the sh of せ, and reading poems of the 7th to 12th centuries in one 13th-century
voice. The readings are those the Japanese Wikisource page prints, not a critical edition's.

For `heian-1008` the dates are Hashimoto Shinkichi's (国語音韻の変遷, on Aozora Bunko): え and ye had merged
by the reign of Murakami (946 to 967), the change of medial は to わ became general only after the height
of the Heian period, and ゐ ゑ を fell together with い え お later still. Wikipedia's "Early Middle Japanese"
has は as わ between vowels, and お merged with を, by the 11th century, so 1008 is close to the line. Hashimoto
leaves the sound of early s and z open, so she and zhe are carried over from 1235 as a guess. A nasal that the
kana leaves out (なめり) is not supplied in this row. The readings are Weft's, compared with the romanized text of the
editor, Shibuya Eiichi.

For `tokyo-1915` the sources are two descriptions of Tokyo speech: E. R. Edwards, *Étude phonétique de la langue japonaise* (1903), by a
phonetician who used recording instruments, and B. H. Chamberlain, *A Handbook of Colloquial Japanese* (4th edition, 1907), which largely
repeats editions of 1888 to 1898. Both hear g inside a word as a nasal in Tokyo (nagai), and Edwards the particle が too. Edwards finds i and u
very often whispered between two voiceless consonants (kita against kiru); the row marks every case. Chamberlain says that i and u are often
inaudible after f, h, k, s, sh and ts, and counts kita among the slighter cases. On g in doubled words they differ: Edwards has the nasal in
kuniguni, Chamberlain hard g in gorogoro, and Chamberlain is followed. The row leaves out what they report as variable: a and o whispered (kokoro), a
vowel whispered at the end of a word or across two words, ei said as a long e. Where two vowels in a row could be whispered only the first is
marked, by Weft's choice. Pitch is the largest gap. Both call it slight and changeable, Chamberlain follows Edwards on it, and they give no more
than a few pairs of words (ame, hashi, kiru); no accent dictionary of the time was opened.

**What a specialist could improve.** The three uncertain rules in `japanese.py`; pitch accent, if a
period source supports it; the kana readings in `texts/basho-furuike/edition.yaml`.

## Old French and Franco-Italian

**Schemes.**
- `fr1300`, "French about 1300: the language the book is written in (approximate)": final e sounded,
  s before a consonant silent with a long vowel, final consonants dropped before a consonant, oi as
  [wɛ], affricate ch and j, nasal vowels with the nasal still sounded, tongue-tip r.
- `it1300`, "Franco-Italian read by an Italian about 1300 (hypothesis)": every letter sounded with
  its Tuscan value, no nasal vowels, French stress kept.
- `fr1400`, "Paris about 1400 (approximate)": for the verse of Christine de Pizan. It differs from `fr1300` in ch and
  j, now [ʃ] and [ʒ]. It reads the printed word itself, from `pipeline/weft/data/fro1400_lexicon.yaml`.

**Verse.** A section may state its measure: the syllables of a line, the break, and the order of the rhymes. The module
counts each line by its own sounds and compares the rhymes, and shows the result on the page ("10 syllables, 4 + 6 · rhyme
b (-iée)"). A line that does not fit is a failure unless the edition names it with a reason. In Christine's 157 lines
three are named: line 9 of the marriage ballade has nine syllables for eight, one line of the poem on Joan of Arc is
incomplete, and one rhyme there (soleil with œil) is not exact. The fields are described at the top of `oldfrench.py`.

**What it rests on.** Nyrop, *Grammaire historique de la langue française*, vol. 1 (1899), and Pope,
*From Latin to Modern French* (1934) (module and notes). The sound comes from
`pipeline/weft/data/fro_lexicon.yaml`, keyed by a hand normalization into central French spelling.
For `it1300`, the spelling of Franco-Italian manuscripts; the module states that no grammarian of the
period describes such a reading. For `fr1400`, Nyrop vol. 1 in the edition of 1914, section by section, and Kastner,
*A History of French Versification* (1903); each rule in the module names its section. The count of syllables and the rhymes of the
poems are a check on it.

**Where it is weakest.** When final consonants fell silent before consonants, and whether ch and j
were still affricates (manifest; the module calls the first "the weakest point of the scheme").
`it1300` is a hypothesis. The speech of the writers (a Venetian and a Pisan) is not modeled. In `fr1400`: whether au was
still a diphthong in 1400 (Nyrop places the change between the 13th century and 1500), how far final consonants were heard,
and a written s or x in learned words.

**What a specialist could improve.** Lexicon entries; the final-consonant rule in `oldfrench.py`;
evidence for or against the Italian reading; the date of au in Paris; the reading of vernage in the poem on Joan of Arc.

## Italian

**Schemes.**
- `florentine`, "Florentine of the author's day (approximate)", dated per work by the manifest
  (about 1307, 1350, 1513). One reconstruction for all three dates, because the module finds no
  per-word difference the evidence supports. Open and closed e and o from the lexicon; s between
  vowels voiceless unless marked; no gorgia toscana; no syntactic doubling.
- `modern`, "Standard modern Italian": the same, with s between vowels voiced.

**What it rests on.** `pipeline/weft/data/it_lexicon.yaml`, following the DOP (Migliorini,
Tagliavini, Fiorelli, *Dizionario d'ortografia e di pronunzia*), checked against the Latin source
vowel (module). The notes add Migliorini, *Storia della lingua italiana* (1960), and Izzo, *Tuscan
and Etruscan* (1972).

**Where it is weakest.** The vowel lexicon is built on the modern Tuscan standard; learned words are
less certain for these dates. Latinizing spellings are read as written, which may be ornament rather
than speech. The gorgia is left out as not securely attested this early (module and all three
manifests).

**What a specialist could improve.** Lexicon entries, especially those marked `# learned`; a
separate scheme for 1513 if the evidence supports one; the meter rules for synaeresis and dialefe.

## Portuguese

**Schemes.**
- `lisboa1540`, "Lisbon about 1540: Oliveira's and Barros's day (approximate)": four sibilants (dental ç and z,
  apical s and ss), ch still the affricate, unstressed vowels unreduced except a final o read u, ei and ou
  still diphthongs, a trilled r, final -em a plain nasal e.
- `europeu`, "Modern European Portuguese (Lisbon)": unstressed a, e, o reduced to [ɐ ɨ u], ei as [ɐj], ou as
  [o], uvular r, s at the end of a syllable [ʃ].
- `brasileiro`, "Modern Brazilian Portuguese (São Paulo norm)": final e and o as [i u], t and d before [i] as
  [tʃ dʒ], syllable-final l as [w], initial r as [h].

All three read one normalized spelling per word, written by hand in `pipeline/weft/data/pt_lexicon.yaml`
with the stressed e and o marked for quality; a stressed e or o left unmarked is reported.

**What it rests on.** Fernão de Oliveira, *Grammatica da lingoagem portuguesa* (1536), and João de Barros,
*Grammatica da lingua portuguesa* (1540), the first native descriptions of the sounds; Paul Teyssier,
*História da língua portuguesa* (1980), and Ivo Castro, *Introdução à história do português* (2006), for the
dating of the changes (module). Stress follows the written rule of modern Portuguese.

**Where it is weakest.** The final unstressed o read u in 1540, which Teyssier dates to that century but
not to a year; the exact values of the apical and dental sibilants; the metre's elisions, which are not
modeled since each word is sounded alone (manifest). Camões's own speech is not modeled.

**What a specialist could improve.** The quality marks in the lexicon; the unstressed-vowel rules of the
1540 scheme in `portuguese.py`; a rule for synalepha in the decasyllable.

## Spanish

**Schemes.**
- `c1492`, "Castilian about 1492: Nebrija's day (approximate)": six sibilants (ts, dz, s, z, ʃ, ʒ),
  aspirated h from Latin f, b and v distinct, modern stress.
- `rioplata-1918`, "The River Plate about 1918: educated speech of Buenos Aires and Montevideo", for Quiroga's La tortuga gigante:
  s, z and soft c are one sound; y and ll are one sound, the s of measure; s before a consonant is a light breath (written ʰ: estaba is
  ehʰ-TAH-bah).
- `granada-1931`, "Granada about 1931: an educated reader of the city (approximate)", for Lorca's Poema del cante jondo: s, z and soft c are one
  sound; s at the end of a syllable is a light breath, before a pause too (los ríos is lohʰ RREE-ohʰ); j is h; y and ll are one sound, as in yes.
- `modern`, "Modern Castilian".

**What it rests on.** For `c1492`, Nebrija, *Gramática de la lengua castellana* (1492) and *Reglas de
orthographía* (1517), and his *Vocabulario* for aspirated h; Lapesa, *Historia de la lengua
española*; Penny, *A History of the Spanish Language* (module). The sound comes from
`pipeline/weft/data/es_lexicon.yaml`, a normalized period spelling per word.

For `rioplata-1918`, two descriptions close to the time: Pedro Henríquez Ureña, *Observaciones sobre el español en América* (1921), who
calls a y like the French j characteristic of Argentina and Uruguay and names Argentina where s is weakened at the end of a syllable, and
Tomás Navarro Tomás, *Manual de pronunciación española* (3rd edition, 1926), whose list of unstressed words is used too. The history of the y is taken from
Canale and Coll (2016): a witness of 1867-1868 already heard the French j, and the voiceless sound of Buenos Aires today is dated from about 1930. The
sound comes from the modern spelling by rule, and the edition marks what follows each word, because a final s depends on it.

For `granada-1931`, Navarro Tomás again, for Andalusian speech in general, and for the city Moya Corral and Sosiński, *La distinción s/θ en
Granada* (2021), who quote the survey of 1933: the common people said z for s, and seseo and the distinction of s and z were gaining on them.
The same authors treat the Castilian j as a later arrival in Granada.

**Where it is weakest.** For `granada-1931`, how much of the Andalusian sound an educated reader kept in verse. It is a judgment, and some will
have kept z apart from s. Navarro Tomás says that the reading of verse asks for that distinction, and he does not accept the breathed final s in correct speech. The scheme is not Lorca's voice, of which no confirmed recording is known. For `rioplata-1918`, the s: that an educated reader of 1918 let it go to a breath when reading aloud is likely
and not proved, since Navarro Tomás calls the habit popular. Schools taught ll apart from y, and some readers may have kept it.

For `c1492`, the value of h from Latin f, the b and v distinction, and the quality of the
sibilants (manifest). How far ts and dz had lost their stop element by 1492 is uncertain (module).
Columbus's own Genoese and Portuguese-colored speech is not modeled.

**What a specialist could improve.** Lexicon entries; the b and v assignments word by word.

## Dutch

**Schemes.**
- `h1596`, "Holland Dutch about 1596: Linschoten's day (approximate)": ij as [ei] kept apart from ei,
  ui [øy], ou and au [ɔu], g [ɣ], -en with its n, final devoicing, trilled r. The Wilhelmus (about
  1570), the Plakkaat van Verlatinghe (1581), Bredero (1617) and Vondel (1654) use the same scheme
  under their own labels; each manifest states how far its date lies from the model and what had
  probably changed (ui opening toward [œy] and ij falling together with ei by the 1650s).
- `nl1860`, "Dutch of the 1860s read aloud: Multatuli's day (approximate)": the modern vowels (ij and
  ei merged as [ɛi], ui [œy]) with what formal reading kept and the grammars of the day prescribe: the n
  of -en, ou [ɔu], g voiced, w [ʋ], a tongue-tip r. A scheme for the page read out, not for conversation.
- `modern`, "Modern Standard Dutch".

A token may carry `d`, a dialect spelling: where the print records a speaker's own dialect (the
Antwerp Brabantic of Bredero's Jerolimo, moor for maar), the historical schemes sound `d` by the same
letter rules and the modern scheme sounds the standard word `n`.

**What it rests on.** The *Twe-spraack vande Nederduitsche letterkunst* (1584); de Heuiter,
*Nederduitse orthographie* (1581); Schönfeld, *Historische grammatica van het Nederlands*, revised
by van Loey (1959); de Vooys, *Geschiedenis van de Nederlandse taal* (1952) (module). For `nl1860`,
Brill, *Nederlandsche spraakleer* (1846-1849) and te Winkel and de Vries, *Grondbeginselen der
Nederlandsche spelling* (1863). Syllables and stress come from `pipeline/weft/data/nl_lexicon.yaml`.

**Where it is weakest.** Whether ij was a diphthong or still [iː] in Amsterdam in 1596; the n of -en;
the stress of French and Latin loans (manifest). The sound is computed from modern spelling, so the
sharp-long and soft-long ee and oo are not shown. The Brabantic of Bredero is the playwright's comic
respelling read by Holland letter rules, not a record of Antwerp speech.

**Dutch of 1596 beside Afrikaans.** Afrikaans descends from the colloquial Hollandic of the Cape
settlers of the 1650s to 1700s, two generations after Linschoten, so the 1596 scheme sits between it
and modern Dutch, and the features split three ways. Closer to Afrikaans than modern Dutch is: the
rounded ou [ɔu] (Afrikaans [œu], where the Netherlands has lowered it), the tongue-tip r, and two Holland
features the module leaves unmodeled, initial s for z (the 1596 print wavers between seer and zeer;
Afrikaans fixed seer, see, sewe) and the North Holland sk for sch (Afrikaans skip, skool). Closer to
modern Dutch: the merger of ij with ei (Afrikaans y and ei are one sound), the lost n of -en (Afrikaans
loop, mense), and the voiceless g. Matching neither: Afrikaans w as [v], ee and oo as the glides [iə]
and [uə], aa backed to [ɑː], and the lost t of nag and lug. The Afrikaans merger of y and ei, both
diphthongs, is consistent with the diphthongization of long i being well advanced in Holland speech by
the mid-1600s; it supports the choice of [ei] over [iː] for 1596 only weakly, since the settlers' speech
was already mixed. Sources: Schönfeld and van Loey (1959) on the Hollandic of the 17th century; le Roux
and Pienaar, *Afrikaanse fonetiek* (1927), and de Villiers and Ponelis, *Afrikaanse klankleer* (1987),
for Afrikaans. The Afrikaans module below sounds Marais's Winternag by the same descriptions.

**What a specialist could improve.** Lexicon entries; the two long ee and oo, if a per-word source
exists; the 1860 scheme's r and the date at which ou lowered.

## Middle Dutch

**Schemes.**
- `mnl1260`, "Middle Dutch of Flanders about 1260: Willem's day (approximate)": the sound is read from
  the medieval spelling itself, not from a modern form. ij, y and i in an open syllable still [iː]; uu
  and u in an open syllable [yː]; ie [iə] and oe [uə]; ou [ɔu]; ei [ɛi]; a, e and o lengthened in open
  syllables; sc and sch [sk] at the start of a word, sch after a vowel already [s] (malsch, dietsche); g
  and gh [ɣ], ch [x], h sounded where etymological, w bilabial; s voiced before a vowel at the start of a
  word, between vowels and after a prefix; final -e a full syllable, -en with its n; trilled r.
- `classroom`, "As read in Dutch classrooms today (not a reconstruction)": the modern Dutch letter
  values applied to the medieval spelling, ij as [ɛi], ie as [i], oe as [u], sc as [sk].

The token's `n` is the modern Dutch cognate, shown as a row and never sounded. `s` gives a normalized
reading form (u for v, i for j, and u for the scribe's hu: the unetymological h of coastal Flemish writing
is not sounded); `syl` gives syllables and stress where the rule errs, which it does on prefixed words
(onghemaket against dinghen).

**What it rests on.** Schönfeld and van Loey (1959); van Loey, *Middelnederlandse spraakkunst II,
Klankleer* (1976); Franck, *Mittelniederländische Grammatik* (1910) (module). Syllables and stress
come from `pipeline/weft/data/dum_lexicon.yaml`.

**Where it is weakest.** The manuscripts of Van den vos Reynaerde (Comburg, Dyck) are a century
younger than the poem. The glide values of ie and oe, the voicing of s, the date at which sch after a
vowel simplified, and the quality of unstressed vowels other than e are the historical grammars'
judgments, not readings any one scribe attests. A skeptic review on 2026-11-06 corrected the clitics te
and ne, the medial s, the final sch, the n before x and the hypercorrect h; what remains is listed here. The Flemish lowering of i and u before r and l and the sharp-long against soft-long e and o are
not modeled.

**What a specialist could improve.** Lexicon entries; the vowel values for East Flanders against
Brabant; a check of the rhymes against the scheme.

## Old Dutch

**Schemes.**
- `odt1100`, "Old Dutch about 1100 (approximate)", for Hebban olla vogala: the sound values of the
  Wachtendonck Psalms applied to the two lines. th still [θ], h sounded where etymological (hebban) and
  silent where the scribe added it (hic, hinase: the edition's reading form drops it), u the back [u],
  unstressed vowels not yet reduced (olla, nestas keep their a), length from the edition's macrons (nū, wē).
- `classroom`, as for Middle Dutch.

**What it rests on.** Quak and van der Horst, *Inleiding Oudnederlands* (2002); Schönfeld and van
Loey (1959) (module).

**Where it is weakest.** Two lines, in a hand writing at Rochester in Kent, with readings disputed word
by word (hic, enda, unbidan) and features that may be West Flemish or Kentish Old English rather than
Old Dutch; the vowel lengths are the edition's, since the scribe wrote none. `sound_confidence` is
`low`.

## Afrikaans

**Schemes.**
- `standard`, "Standard Afrikaans (the handbooks of 1927 and later)", the only scheme: y and ei [əi],
  ui [œy], ou [œu]; ee and oo and e and o in a stressed open syllable [iə] and [uə], but the plain long
  [eː] and [oː] before r (meer, oor), as eu is [øə] and [øː] before r; aa and stressed open a [ɑː]; short
  i [ə], and the -ig- syllable [ə]; ê and ô [ɛː] and [ɔː]; g [x], voiced [ɣ] after r or l before a vowel
  inside a root (berge) but not across a prefix or compound boundary (vergeet, weergalm); v [f]; w [v]
  except after a consonant in the same onset (kwaad, twee); tj and dj the palatal stop [c], with n before
  them [ɲ] (windjie); sj [ʃ]; final devoicing; trilled r. A lexicon entry may mark the second element of a
  compound with ˌ, which keeps its full vowel and closes the root-internal rules at the boundary. The sound is computed from the standard spelling (`n`), which the Afrikaanse
  Woordelys en Spelreëls fixed from 1917; Marais's 1905 print spells some words otherwise (wijd).

**What it rests on.** Le Roux and Pienaar, *Afrikaanse fonetiek* (1927); de Villiers and Ponelis,
*Afrikaanse klankleer* (1987); Wissing, "Afrikaans phonology" (Taalportaal) (module). Syllables and
stress come from `pipeline/weft/data/af_lexicon.yaml`; compounds need an entry because the rule
divides them as simple words.

**Where it is weakest.** There is no description of Afrikaans before 1927, so the pronunciation of
1905, when Winternag was written, is not separately recoverable and the scheme models the educated
northern speech the first handbook records. The Western Cape uvular r, the raised northern a and e,
vowel length before r and the casual loss of final t are not modeled. The adverb so is given the open
[sɔː]; the dictionaries also record [suə], and a reader may prefer it. A skeptic review on 2026-11-06
corrected the vowels before r, the w after t and d, the g across a prefix boundary and the -ig- syllable;
the Meurant page sounds the Cape Dutch of 1861 with these standard values and says so. `sound_confidence` is `medium`:
the sounds are documented, but by a generation later than the text.

**What a specialist could improve.** Lexicon entries; a note on what the 1905 Transvaal speech of
Marais's circle would have differed in, if a source exists.

## French

**Schemes.**
- `m1580`, "French about 1580: Montaigne's day (approximate)": liaison, s before a consonant silent,
  oi as [wɛ], un as [ỹ], nasal vowels before a following vowel, e caduc counted, tongue-tip r.
- `fr1791`, "French of 1791: a Paris reading (approximate)", for Olympe de Gouges's Declaration of the Rights
  of Woman: the modern values for nearly everything, after Féraud's dictionary of 1787-88 (oi already [wa] in
  loi and droit, the Paris uvular r, final consonants silent as today), with l mouillé, the palatal l of filles,
  still a lateral; written in the lexicon only where a word differs.
- `fr1885`, "French of the 1880s: formal Paris reading", for the General Act of the Berlin Conference
  (1885): close to modern French, with the differences the period's phoneticians record: long
  vowels in a final syllable closed by r, z, zh or v and in many words with a circumflex; a back a
  where Littré marks one (pas, droits); more liaisons in formal reading (marked `zf` in the
  edition); a few words whose final consonant was then silent (but); the uvular r.
- `modern`, "Modern French".

No syllable is capitalized: the module states that French has no distinctive word stress.

**What it rests on.** For `fr1791`: Féraud, *Dictionnaire critique de la langue française* (1787-88), and the
grammarians of the decade as collected by Thurot (module). For `m1580`: Meigret (1542, 1550), Peletier du Mans (1550), Ramus (1562, 1572), Bèze
(1584) and Henri Estienne (1578), as collected by Thurot (1881-1883); Palsgrave (1530) on final
consonants (module). For `fr1885` the evidence is direct, not reconstructed from rhymes or spelling:
Passy, *Les sons du français* (1887), the transcriptions of *Le Maître phonétique* (from 1886), and
Littré's *Dictionnaire de la langue française* (1863-1872), which gives a pronunciation for each
word (module). The sound comes from `pipeline/weft/data/fr_lexicon.yaml`; where the lexicon has no
`fr1885` form, the word is taken from its modern form with the length rule applied.

**Where it is weakest.** `m1580`: the value of oi, the r of -er infinitives, and the strength of the e caduc
(manifest). Montaigne's Gascon-colored speech is not modeled. `fr1885`: vowel length is shown for
the word said alone and was reduced inside a phrase; the optional liaisons of formal reading are
marked by judgment, following Littré where he gives a note; the scheme models the Paris norm of the
language the Act was written in, not the accents of the delegates, who were not French (manifest).

**What a specialist could improve.** Lexicon entries, including `fr1885` forms from Littré; the
liaison exceptions (`nz`) and formal liaisons (`zf`) in the editions; the length rule in `french.py`.

## German

**Schemes.**
- `northern`, "Educated northern German before the stage norm (approximate)", relabelled per work
  (Königsberg in the 1780s for Kant; the 1880s for Nietzsche): final g a fricative, trilled r,
  long ä kept apart from long e, modern vowel length.
- `ecg1545`, "East Central German of the 1540s, Wittenberg (approximate)", for Luther's Bible:
  new diphthongs, ie as long [iː], lenis p and t, bilabial w, final -e said. Computed from the
  1545 form of each word.
- `prague1912`, "Prague, about 1912: educated German read aloud (approximate)", for Kafka's Betrachtung: g at the end of a syllable is
  k, also in -ig (Tag, wenig); s at the start of a word or stem is voiceless; the vowel of an unstressed syllable is a full e, not a
  murmur; in -er, -el, -en the r, l or n is the syllable; r is the tongue-tip r.
- `modern`, "Modern Standard German" (Duden).

**What it rests on.** For `northern`: Viëtor, *Die Aussprache des Schriftdeutschen* (1885); Siebs,
*Deutsche Bühnenaussprache* (1898); von Polenz, *Deutsche Sprachgeschichte*, vols. 2 and 3. For
`ecg1545`: Luther's own spelling and the Saxon chancery usage; Ickelsamer (1527, about 1534);
Frangk, *Orthographia* (1531); von Polenz, vol. 1; Besch, *Luther und die deutsche Sprache* (2014)
(module). Syllables and stress come from `pipeline/weft/data/de_lexicon.yaml`. Kant's Latin phrases
are given in the German school pronunciation of Latin (manifest).

For `prague1912`: Augustin Ritschel, *Das Prager Deutsch* (Phonetische Studien 6, 1893, pages 129 to 133, with texts in phonetic script), and
Karl Luick, *Deutsche Lautlehre mit besonderer Berücksichtigung der Sprechweise Wiens und der österreichischen Alpenländer* (1904).
Ritschel describes people born in Prague, and says that their consonants agree closely with those of Austria, which Luick describes.
The northern scheme could not stand for this speech: its fricative in Tag and its voiced s in sie are what both authors say
Austrians do not have. Theodor Siebs's stage norm also has the k in Tag, but the voiced s and -ig with ch. Ritschel adds that
the upper circles kept close to the stage, and that anyone with schooling could read a sentence as correctly as a North German, so the
features he gives to easy talk alone are left out.

**Where it is weakest.** `northern`: postvocalic r and long ä (manifests); no description of either
author's speech; regional features not modeled. `prague1912`: how much of the local sound an
educated reader kept, the ending -ig, which Luick finds wavering, and long ä. `ecg1545`: the diphthong values, the extent of the
p/b and t/d merger, the value of w, and whether unrounding of ü and ö reached a reading of
Scripture (manifest). Dauid with f is a judgment (manifest).

**What a specialist could improve.** Lexicon entries, including old vowel lengths where they differ
from modern ones; the lenis rule and w in `german.py`.

## Swahili

**Schemes.**
- `z1870`, "Zanzibar Swahili about 1870: Steere's day (approximate)": Steere's letters read by the
  values his Handbook gives them. Five vowels, each its own syllable, e and o open; a and e run
  together into a long e where they meet before a consonant; m and n before most consonants form a
  syllable of their own and can carry the accent; double consonants in Arabic loans sounded as
  written; the accent on the last syllable but one.
- `modern`, "Modern Standard Swahili": the same rules applied to the modern standard form of each
  word, typed by hand in `n`, without the a + e coalescence. The standard was fixed in the 1930s on
  the Zanzibar town dialect, so the two schemes differ mainly where the spelling of a word has
  changed (hatta/hata, assubui/asubuhi). The modern form changes spelling and the shape of a word,
  never its grammar (module).

**What it rests on.** Steere's own account of his spelling in *Swahili Tales* (1870), preface,
p. xiv ("the vowels are pronounced as in Italian, the consonants as in English, and ... there is
always an accent on the last syllable but one"), and the letter values in *A Handbook of the Swahili
Language as Spoken at Zanzibar*, third edition (1884), pp. 8-15 (module). The text is Weft's
transcription from the page scans, checked against the Wikisource transcription and the OCR, with the
OCR's misreadings declared token by token (manifest).

**Where it is weakest.** The Handbook used is the third edition, revised by Madan after Steere's
death, and no recording exists (manifest). Not modeled: the aspirated p, t and k Steere hears where
a nasal has been lost; the implosive b, d and g that later descriptions report; tone and intonation
(module). The long consonants of Arabic loans are uncertain, since the Handbook notes a tendency to
drop one of them (module and manifest).

**What a specialist could improve.** The syllabic-nasal rule and the a + e coalescence in
`swahili.py`; the modern forms in `texts/swahili-tales-steere/edition.yaml`; aspiration where a
nasal was lost.

## Cherokee

**Schemes.**
- `c1828`, "Cherokee of the New Echota press, 1828 (approximate)": each sign of Sequoyah's syllabary
  read by the values Samuel Worcester gives in 1828. The g-row and d-row are unaspirated stops,
  between English g and k, d and t; ka and the t-row (ta, te, ti) are aspirated; v is a nasal
  vowel; the ts-row is ts; tl and dl are laterals.
- `modern`, "Cherokee as read in Oklahoma today": the same signs with the ts-row as j (dʒ), the
  g- and d-rows as plain k and t, and w as an unrounded glide.

Both schemes give one syllable per sign. A lone s (Ꮝ) closes the syllable before it, or begins
the first syllable of a word. A romanization row under the text is generated from the signs in
the transliteration that descends from Worcester's chart and that the Unicode character names use.
The module reads its sign table from those names, so no sign value is typed by hand (module).

**What it rests on.** Worcester's answer to Rafinesque's questions, *Cherokee Phoenix*, vol. 1,
no. 23 (6 August 1828), p. 2, as transcribed by Western Carolina University's Hunter Library. Of the
gi in the nation's name he writes "G. as pronounced by Germans represents it best", and of five
g-signs that "the sound of German G is most common". Of six signs that write English D, "the
consonant sound of the three first of which is always, and that of the three latter often, better
represented by D. than by T."; the letter does not name the six, and the module takes them to be
da, de, di and do, du, dv from the recitation order. v has "nearly the sound of *un* French". English
*J*, *Ch* and soft *G* in proper names are written with the ts-row (*Tsa-tsi*, George), and the
press's dialect has *l* where "one dialect" has *r*. Everything else in the first scheme (ka and the
t-row aspirated, hna voiceless, the laterals, w and y) and all of the modern scheme follow present
descriptions of the syllabary's values (module).

**Where it is weakest.** The syllabary does not write tone, pitch accent, vowel length, a
syllable-final h or glottal stop, or whether a written vowel is said. A vowel may be written only
to carry a consonant cluster (ᏧᎾᏍᏗ is said with no vowel after n). The sound row therefore says
every written vowel, carries no accent, and gives no length or pitch. It is a reading of the signs,
not a record of a speaker. Worcester notes that many syllables are "sometimes aspirated" (*hwi*,
*hli*, and no "as if written *hno*"); the row does not model this. The ts-row is read as ts in the
first scheme, as Worcester spells it, but his letter does not settle between ts and the j of jam,
and present descriptions give both by dialect. The obsolete sign Ᏽ is read as mv, after its Unicode
name. Worcester's letter describes two aspirated nasal syllables without naming the signs, and
Walker and Sarbaugh (1993), as cited by Wikipedia, read him as placing this one near hv; the press
cast no type for it (module).

**The first work.** The preamble of the Constitution of 1827, from the bilingual printing of 1828,
transcribed by hand and by Tesseract and settled on a scan of about 180 pixels to the inch. Two
habits of the 1828 type matter for any reader of it, by eye or machine: Ꮩ (do) is cast as a Λ, an
A without its crossbar, and Ꮅ (li) as a plain F; Tesseract's model reads them as Ꭺ (go) and Ꮲ (tlv).
Where the scan alone did not settle a sign, the word was looked for in the 1860 New Testament and
the dictionaries at cherokeedictionary.net, and two signs are left uncertain on the page. The
glosses are drafted against Feeling's dictionary, the New Testament and Wiktionary, and are held
as a draft until a Cherokee speaker has reviewed them (work).

**Reading the type, measured.** Article I (77 printed lines, 1,280 signs) was read by eye before
any OCR of its pages, the reading frozen with a hash, and then collated with Tesseract and settled
on the scan. The hand reading differed from the settled text at 11 signs (0.9 percent), Tesseract's
witness, as pinned in the edition, at 242 (18.9 percent, by edit distance). The hand figure is a
lower bound: the places where the two readings disagree were settled, and a sign both misread
shows only when something else catches it. One was caught while the article was being glossed:
both readings had Ꭶ (ga) as the second sign of a word the dictionary has with Ꮥ (de), ᏭᏕᎵᎬ,
"west", and the scan, looked at again, is consistent with Ꮥ. The hand reading was blind to the OCR,
not to the lexicon, which chose between look-alike forms. Seven of the eleven hand errors are one
confusion: the type has two U-shaped signs with a bar, a plain one, Ꮜ (sa), as in ᎠᏂᎫᏌ "Creeks",
and one whose left arm curls. The hand reading took the curled sign for Ꮜ in all seven places;
Tesseract read Ꮰ (tlo), and the collation settled on Ꮰ by the curl. Two words later bore it out
by their stems: ᏚᎾᏠᎯᏍᏓᏅ, "they agreed on", beside "the Treaties concluded", shares its stem with
ᎧᏃᎮᏛᏓᏠᎯᏍᏛ, "treaty", in the Cherokee Nation's word list and with ᎧᏃᎮᏛ ᏚᎾᏠᎯᏍᏛ, "covenant", in the
1860 New Testament (Galatians 3:15), and ᏚᏠᏏᎸ, where two rivers join, shares its stem with
ᏕᎬᏩᏠᏏᎴᎢ, "they came out to meet him" (Matthew 8:34). With Ꮜ in its place, neither stem was found.
The other five places where the sign stands are in words not yet found. The same reading found the
other pairs a reader of this type must separate: a G with a straight spur is Ꮯ (tli, as in ᎠᏟᎶᏛ),
with a curled spur Ꮳ (tsa, as in ᏣᎳᎩ), with a spiral inside Ꮆ (lo); Ꮥ (de) has its bar at the
upper right, Ꭶ (ga) through the middle; Ꮲ (tlv) is a P with a closed bowl, and Ꮅ (li) is an F,
flat or with its arm curled down; Ꮔ (nu) has a loop at the upper left, Ꮈ (lv) a tick at the middle
left.

**What a specialist could improve.** Where written vowels go unsaid; the aspiration Worcester
describes; tone, from a dictionary that marks it (Feeling, *Cherokee-English Dictionary*, 1975)
word by word in the edition. Corrections from speakers come first (see
[About Weft](about.md#texts-of-living-communities)).

## Esperanto

The first invented language in the public library, and the second (after Tolkien's, private) whose
author wrote down its pronunciation. Zamenhof's Unua Libro (1887) gives the alphabet with a sound for
each letter and the rule that the accent falls on the last syllable but one; the Fundamento (1905)
fixed both (rules 9 and 10). So the one scheme is the author's rule, not a reconstruction:

- `zamenhof`, "As Zamenhof described it: Unua Libro (1887), Fundamento (1905)": a e i o u one sound
  each; c ts, ĉ ch, ĝ j, ĥ the ch of Bach, ĵ the j of French jour, ŝ sh, ŭ w, j y, r trilled, g and
  s always hard; aj ej oj uj aŭ eŭ one syllable; stress on the penult, an elided final o (kor’, l’)
  leaving it where it was.

What the rule leaves open and Weft decides: the exact vowel qualities (Zamenhof gave them by
comparison with other languages), and where a consonant cluster divides between syllables (es.tas,
pa.tro: s + stop divides, obstruent + liquid holds). No lexicon is needed; the sound follows from the
letters. The module also reads the grammar: the 1887 print divides each word into its parts
(Patr'o ni'a), and `esperanto.analyze` turns the division into lemma and Universal Dependencies
features by the Fundamento's rules, which the overlay declares as an automatic analysis checked by
hand. The 1887 spellings that differ from later usage (Si for Ŝi, tranquil- for trankvil-) are kept
in t with the regular form in n.

## Quenya and Sindarin (Tolkien)

No public work is in either language: Tolkien's texts are in copyright until 2043, so Namárië and
the hymn to Elbereth exist only as private works built from a reader's own copy (`private/README.md`).
The module is public because it states pronunciation rules and holds no text.

**Scheme.**
- `tolkien`, "As Tolkien described it: Appendix E (1955) and The Road Goes Ever On (1967)", the
  only scheme: c always k, qu kw, ch the sound of German bach, dh and th as in these and thin, ng as
  in finger inside a word and as in sing at the end (and, in Sindarin, at the start), r trilled
  everywhere, s always voiceless, f at the end of a word v; a e i o u as in father, were, machine, for, brute, long with the acute
  (Quenya long é and ó closer than the short vowels; Sindarin long vowels the same quality held);
  Sindarin y the French u; the diphthongs ai au eu iu oi ui (Quenya) and ae ai ei oe ui au
  (Sindarin), all falling; every other vowel pair two syllables; final e always sounded. Stress by
  Tolkien's rule: the first of two syllables; otherwise the last but one when it holds a long vowel,
  a diphthong or a vowel before two consonants, else the third from the end. Quenya secondary
  stress (ˌ in the IPA): the first syllable when the main stress is two or more syllables later, or
  is next and the first syllable is long; and the last syllable of a word ending in two short
  syllables after the main stress. Sindarin short vowels as in ah, bed, sick, hot, foot; the long
  diphthongs ae oe au ui with the first vowel prolonged (half-long in the IPA).

**Script row (Tengwar).** Each word also carries a Tengwar row, set in Alcarin Tengwar (SIL OFL 1.1,
bundled in `site/fonts`, loaded only on pages with Tengwar). Quenya follows the classical mode of
Appendix E as Tolkien wrote Namárië in Tengwar on p. 65 of The Road Goes Ever On (3rd ed.): each vowel
sign over the consonant before it, the long carrier for a long vowel but a doubled accent for long é,
yanta and úre for the second part of a diphthong, rómen before a vowel and óre elsewhere. Ten words are
pinned in the tests as read off that page; the rest await a reading against it
(`private/tolkien-namarie/review/`, weft#196). An edition token may carry `tengwar:` to give Tolkien's
own spelling where it departs from the mode. Sindarin follows Appendix E's general use (the vowel sign
over the consonant after it) and is Weft's transcription: Tolkien left no Tengwar of these Sindarin texts.

**Pauses (Namárië).** Tolkien's handwritten copy of Namárië (The Road Goes Ever On, p. 76) marks "the
pauses in the chant in ascending order of time-length and tone-fall" with | || |||. They are kept as a
`pause` field on the word each follows (`private/tolkien-namarie/curated/pauses.yaml`, sixteen marks)
and shown after that word's respelling. The same page divides each line into feet with thin hairlines;
a hairline that falls between words is told from a pause by the iambic scansion. The hairlines are kept
as each line's metre string, the line's own text with | where Tolkien drew one, and only there: he did not
mark every boundary (none after the opening trochee of line 3, one only in line 17). Thirteen lines are
recorded; lines 10, 12 and 14 and the left half of line 4 show only faint traces in the scan and await a
reading against the page (weft#200).

**What it rests on.** Two accounts by the author. Appendix E, part I, "Pronunciation of Words and
Names", in The Lord of the Rings (1955), gives the letter values and the stress rule. The "Notes and
Translations" in The Road Goes Ever On (1967; read from the 3rd edition, HarperCollins 2002, pp.
66-72) add what Tolkien thought Appendix E had given "not perhaps with great clarity": for Quenya,
the tone of the main stress, the secondary stresses, and Namárië printed with every major and
minor stress marked; for Sindarin, the short vowel qualities, the sound of ae, the long diphthongs,
and initial ng. Where the two differ in detail, the later notes are followed. This is the one
language in the library whose author wrote down its pronunciation, so the scheme is a statement of
his rules rather than a reconstruction. The regression tests are the twelve stress examples of
Appendix E and the marks on Namárië: the module's main stress agrees with every major mark, and its
main and secondary stresses together agree with the marked syllables of 36 of 37 words of more
than one syllable. The exception is laurië in line 1, where the rule gives the last syllable a light
stress that Tolkien describes as available to the metre and the line does not use. Lemma and gloss in the private works follow Tolkien's own word glosses through Eldamo's
citations to the page and line; Eldamo's neo-Eldarin forms (fan reconstructions) are never used.

**Where it is weakest.** Appendix E gives letter values "approximately" and only by English
keywords, and the 1967 notes add more keywords (sick, bed, hot, foot) that "may" render the
Sindarin short vowels; the IPA stays broad rather than reading lax English vowels into Sindarin.
The quality of Sindarin oe is not described (the respelling reads it oi, which Appendix E allows);
ae is "very similar to" the vowel of high (1967). How much longer the first vowel of a long
diphthong is, Tolkien says only "somewhat". Written th in Quenya is read θ, though Tolkien says
the sound had become s in speech. In hyphenated compounds the 1967 marks vary (aíre-tári-lírinèn has
three major stresses, ùndu-láve a minor first part); the module gives each part its own main
stress. Secondary stress in Sindarin is not described and not shown. Tolkien's 1952 recordings are not used: they differ from the printed text in
places and are a performance, not a rule.

**What a specialist could improve.** The digraph list and the syllable split in `elvish.py`;
whether ly, ny, ry count as one consonant or two for stress (Tolkien's 1967 marks on ómaryo and
Calaciryo support two, as the module has it); the Sindarin long-vowel qualities; whether the light
final stress should be shown only where a line's metre uses it (laurië).

## Open inconsistencies

Known inconsistencies between the modules, the manifests and other documentation, listed so a
reviewer can weigh them. Several found while this page was written have been corrected (the Koine
and Tang labels on later or earlier texts, the Akkadian and runic language names, the scanner notes,
the README sample respelling, the Grettis saga scheme order, a Spanish key example).

- **Homer.** The Iliad and Odyssey pages open in `restored`, 5th-century Attic, and their labels
  say it stands in for the poet's own Greek; no archaic scheme exists.
- **Confidence by rule.** Until pin 79 (2026-10-30), 41 works set no `sound_confidence`, so a scheme
  could carry the invitation on one page and not on another (`italian-humanist` for Inter caetera
  but not Pico; `old-norse` for Snorri but not the Eddic poems). Each work now sets a value by the
  rule under "Confidence" above, and `weft check` reports one that does not.
- **Swahili manifest.** Its predicted gaps say the morphology display does not decode `NounClass`
  or `Aspect`; `treebank.py` now decodes both, so the page shows the class and the aspect, and the
  gap text is out of date until the work is next drafted.
- **Latin docstring.** The opening docstring of `latin.py` describes two schemes and stress "in both
  schemes"; seven more were added later, and the French method of `as-first-read` puts stress on
  the last syllable.
