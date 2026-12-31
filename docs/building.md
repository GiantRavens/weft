# Building a work: the playbook

This page is the working method for adding a text to the library. `CLAUDE.md` gives the rules,
`docs/schema.md` the shape of every file, `docs/lifecycle.md` the steps in principle. This page is
the order in which the work is actually done, the recipes that recur, the patterns in the edition
file that solve the common source problems, and the mistakes already made once. A session that has
read `CLAUDE.md` and this page can build a work without reading the others first.

A work is a folder `texts/<work>/` with a manifest, an edition or a pointer to one, generated
layers, a human overlay, aligned translations and notes. The acceptance gate is `weft check`
reporting `ok: true`, the page building, the test suite passing, and the row in `README.md`. Nothing
is "done" before that.

## The sequence

1. **Recon the source.** Find a public-domain edition of the original and at least one
   public-domain English translation, and establish how lemma and grammar will be had (a treebank,
   an automatic parse, or hand annotation against a named dictionary). Record what you find in the
   Pin task. Do not start the folder until the four things in `CONTRIBUTING.md` ("Proposing a
   text") exist.
2. **Scaffold the folder:** `weft scaffold <work> --lang <code>` writes the manifest skeleton with
   the language's schemes in the right order and the empty folders.
3. **Pin every source by revision:** `weft pin <work> <url>` fetches a page or file, saves it under
   `sources/`, records the sha256, and appends the entry to `sources_extra` (or sets the edition's
   file with `--edition`). A Wikisource page URL is resolved to its current revision and pinned by
   `oldid`, so the citation names a fixed text. Sources are never committed; the manifest's sha is
   how another clone verifies its own copy.
4. **Write `edition.yaml`** in the `weft-edition` format when the source cannot be read line by
   line as it stands (most prose, inscriptions, anything needing Weft's own line division). Each
   token is the word as printed with its punctuation attached; the patterns below handle markup,
   OCR and symbols. Run `weft draft <work>` and read the failure classes before anything else:
   `edition-not-in-source` means a line does not reproduce its source, and that is fixed first.
5. **Annotate.** Where a treebank exists the draft supplies lemma and morphology and you correct in
   `curated/`. Where none exists, write the overlay by hand: lemma, morphology in Universal
   Dependencies features, a gloss, and for verse the staves and meter. The compact spec and
   `weft overlay` (below) make this a page of text rather than a thousand lines of YAML. Reuse
   from sibling works is a hint, not an answer: the same form means different things in context.
6. **Align the translations** in `sense/`: one span per unit, verbatim from the pinned translation
   file; verse-numbered Bibles align with `weft align`; everything else by hand. A translation that
   covers only part of the text is declared `partial: true`; one still in copyright is
   `kind: reference` and is named, not printed.
7. **Write the notes**, five or six for a short work: the text's origin and date, the spelling of
   the print, the two or three passages a reader will ask about, and the connections to works
   already in the library. Every note names what it leans on.
8. **Finish the manifest:** title, `short_title`, author with dates, `lang_name`, `kind` (one of the
   seven in `docs/schema.md`), `extent` (`whole`, `section` or `excerpt`, with the denominator in
   words; `docs/schema.md`), `written` with a
   label, the edition record, schemes and their labels for this time and place,
   `sound_confidence` (`low`, `medium` or `none`, by the rule in `docs/languages.md`; `weft check`
   requires it), translations with licenses, and `predicted_gaps`, which states what the
   work does not yet do and what is approximate.
9. **About:** name the work's Wikipedia article in the manifest, `wikipedia: {title, match}`, then
   run `weft about <work>`. `match` says what the article describes: `work` (this text, or the work
   an excerpt comes from), `author`, `parent` (the collection or book that contains it), or `none`
   when nothing fits. `weft about <work> --suggest` lists search candidates and writes nothing; read
   them, since search returns near misses ("Genesis" finds the album) and a redirect can land on a
   general article ("Old pond" redirects to Haiku). The step writes `about.yaml`: the article's lead,
   quoted verbatim and pinned by revision, and the Wikidata item's description, instance of, genre
   and main subject, which search reads. With `match: none`, write `curated/about.yaml` by hand
   (`docs/schema.md`): a summary in Weft's own words and the subjects a reader would search for.
10. **Image:** `weft image <work> "File:Name.jpg"` fetches a Commons image, writes the two sizes
   under `art/works/`, and appends the credits record; the caption and alt text are yours. A page of a
   work divided into pages can have a picture of its own: run the step with the page's address in place
   of the work (`weft image homer-iliad-24 ...`). A page without one shows the work's picture, and the
   library list always does. For a photograph of an old object the step records the
   photograph's own license (CC BY), not the object's. Read the Commons page all the same.
11. **Rows:** add the work to the table in `README.md` and to the summary table in
    `docs/languages.md` (and a language section there if the language is new).
12. **Gate:** `weft check <work>`, `weft build <work>`, `weft build all`, then the suite. Run the
    suite so a failure cannot hide behind a pipe:

        set -o pipefail; uv run --with pytest pytest -q tests | tail -3; echo rc=$?

    Re-check the other works in the language after any change to a module or a shared lexicon.
13. **Record** the work in its Pin task, and leave the commit to the owner of the repository.

## Recipes

**A Latin quantity table.** Draft the work, then run `weft quantities <work>`: it writes
`gen/quantities-proposed.yaml`, one line per unlisted form with the long vowels Lewis and Short gives its
stem. Check each against the dictionary, add the ending's length, and copy it into the work's own table
(`pipeline/weft/data/lat_quantities_<work>.yaml`, named in the manifest's `quantities`). Run
`weft lexica` once on the machine first.

**A corpus keyed by word (Oracc, the TLA).** Set `treebank.format: keyed` and `treebank.key` to the token
field that will hold the corpus identifier, give each edition token that identifier, and give the language
module a `load_treebank(path, spec)` that reads the file into rows (docs/schema.md, "Keyed treebanks").
Draft then sets lemma, morphology and the reference, and its sensors check the identifier, the form and
the lemma; the module's `token_fields` keeps only what is its own (signs, a script row, the sound).

**Wikisource.** The API gives a page's current revision and the raw wikitext:

    https://<lang>.wikisource.org/w/api.php?action=query&prop=revisions&titles=<title>&rvprop=ids&format=json
    https://<lang>.wikisource.org/w/index.php?oldid=<revid>&action=raw

Prefer the `Page:` or `Seite:`/`Pagina:` scan pages (one per printed page, with a proofreading
level) over the transcluded whole; pin each page you use. A section whose lines cross a page break
names its pages as a list in `verify_in`, and the pages are read together. A word hyphenated across
the break (`{{tiret|recon|nois}}` on one page, `{{tiret2|recon|nois}}` on the next) is rejoined by
the check, so the edition writes it whole and `verify_strip` need not mention it. `weft pin` does the
resolution and the hashing. Always send a User-Agent that names Weft and a contact; the APIs
refuse anonymous bursts.

**heimskringla.no** (the Eddic poems and sagas in Guðni Jónsson's normalized text) refuses `action=raw`
and answers 500 now and then; `weft pin` reads the revision through its API and retries once. A poem page
is pinned as the edition with `weft pin <work> 'https://heimskringla.no/wiki/<Title>' --edition --as
stanza-text`, which converts the wikitext to the stanza-text layout (speaker lines such as `Óðinn kvað:`
and the stanza numbers kept, markup dropped), records the conversion in the manifest, and lets
`weft acquire` reproduce the file and verify its sha. A dialogue poem's speaker lines become the stanza
headings on the page. Scaffold such a work with `--unit stanza --format stanza-text`.
A saga page (prose with verses) is pinned with `--as wikitext`, which keeps the wikitext as plain text
for a hand-built `edition.yaml` in the weft-edition format: a prose sentence is a string, a verse line is
`{v: "..."}` and is marked `verse: true` on the page, and `verify_strip` removes the references, tags and
quote markup before the verbatim check (Ragnars saga loðbrókar, Þáttr af Ragnars sonum).

**Internet Archive.** `https://archive.org/download/<id>/<id>_djvu.txt` is the OCR text of a scan.
Fraktur OCR is usable with the German module's `check` (below); the long s, the superscript-e
umlauts and the Fraktur hyphen are normalized, and the misreadings are declared token by token.

**A scan with no usable text layer** (Cherokee in the New Echota type, which archive.org's OCR
reads as Latin letters) is transcribed by hand and read a second time by machine. Pin the page image
in `sources_extra`, name the Tesseract model by a commit-pinned URL and its sha256 in the manifest's
`ocr` block (the fields are in the docstring of `pipeline/weft/ocr.py`), and run `weft ocr <work>`.
It writes the machine reading to `gen/ocr/<page>.txt` with its provenance beside it, and reports each
edition line against the stretch of the witness that matches it best, sign by sign (`Ꮒ[Ꮧ/Ꮨ]Ꮲ`: the
edition has Ꮧ where the witness has Ꮨ). Settle each difference on the scan. Where the print agrees
with the edition, the token carries the OCR's reading as `ocr`; the edition's `ocr_check: {file}`
then ties every line to the witness, compared by letters only, and an undeclared difference fails
the draft. The two readings fail differently: a hand confuses look-alike signs, and the machine
inserts noise and misses line starts. Keep the first hand reading, made before you look at the
witness, in `curated/` and name it as `hand` in the `ocr` block, so the report can state each reading's
error rate against the settled text. Crop to the column: a crop that clips the first sign of an
indented paragraph's later lines reads as an OCR error on every line. Needs `tesseract` 5 and Pillow.

**Commons.** The imageinfo query returns the original's URL and the metadata (artist, date,
license) that the credits record needs:

    https://commons.wikimedia.org/w/api.php?action=query&titles=File:<name>&prop=imageinfo&iiprop=url|size|extmetadata&format=json

Images are stored as JPEG, the longest side 760 px for the page and 220 px for the library row.
Public domain or CC BY-SA only, and the credits say which.

**Translations.** Project Gutenberg and the English Wikisource carry most of what is public domain.
"Public domain" is judged by the translator's death plus seventy years, not by US publication
alone. A translation that is free only in the United States is cited as a reference, unless it is
the only older English for the work: then it may be printed (Sadler 1918, Schlauch 1930), with the
license line saying US only and a predicted gap saying so again.

## Patterns in the edition file

The verbatim check joins each line's tokens and looks for the result in the source after
`verify_strip` has removed markup and `verify_corrections` have been applied. The patterns:

- **Templates and tags.** `\{\{[^{}]*\}\}` removes a simple template; a nested one needs its outer
  name spelled out, `\{\{CRef\|\|(?:[^{}]|\{\{[^{}]*\}\})*\}\}`. `<[^>]+>` removes tags and leaves
  their content, which is what you want for `<math>` and `<i>`. Put the specific alternatives
  before the general ones; the engine tries them in order. A flag such as `(?s)` or `(?m)` must
  stand at the very start of the pattern or Python rejects it.
- **Spaced-type markup** that wraps a word (`{{ss|Maxwell|.2}}`) is stripped in two pieces,
  `\{\{ss\|` and `\|\.2\}\}`, so the word stays.
- **Punctuation the print sets off** (French ` :` and ` ;`, the German dash) goes in the token's
  `p`; an elision (`l’`, `qu’`, `d’`) is its own token with `glue: true`; a dash the print runs
  into the next word stays with the first token with `glue: true`.
- **OCR and transcription slips** are `verify_corrections`, each `{ocr, print, in}`; a correction
  that matches nothing is itself reported, so a stale one cannot linger.
- **A letter the OCR cannot carry** is declared once for the edition, not word by word. `verify_fold`
  maps a printed letter to the one the OCR reads in its place (Skene's dotted `ẏ` read as `y`:
  `{ẏ: y}`), applied to the edition's side before the comparison. `verify_wildcard` maps a printed
  letter the OCR renders inconsistently to a regular expression of its observed renderings (the Book
  of Taliesin's `ỽ`, read as O, C, c, 0, 6, d, Ci or Cr: `{ỽ: '(?:[OoCc06dỽ]|Ci|Cr)'}`); every other
  letter of the line must still match exactly. Settle the class on the page images, and keep it as
  narrow as the observed readings (gododdin, pa-gur, preiddeu-annwn).
- **Finding a page image**: an Internet Archive scan serves each leaf at
  `https://archive.org/download/<id>/page/n<leaf>_w900.jpg`. The leaf is the printed page plus the
  front matter, and plates shift the offset, so fetch one leaf, read its page number, and step from
  there.
- **A symbol or formula** is a token printed as the paper prints it (`E₀`, `L/V²`), with the
  transcription's TeX as `src`, the words a reader says for it as `n`, and its sound given outright
  in `ipa`. A displayed equation is a line of its own, `{equation: {tex, say, gloss}}`: the TeX is
  checked against the source, the page builds MathML from it, and `say` is sounded in each scheme.
- **Liaison and sound marks** are per language: French `z` and `zf`, Italian `m` and `dialefe`,
  German `src` and `ipa`, Middle English `e`, `n`, `m`, `weak` and `extra`, Norse nothing. The module's docstring lists its fields; read it before
  the first token.
- **Line numbers of a larger whole.** A section may carry `first: N`, the number of its first
  line; its lines then count from N and not from 1. Chaucer's Miller's Tale uses it so that
  `ct.mit.3187` is line 3187 of Fragment A, the number every edition cites.
- **An OCR source** for German uses the section field `check: {file, format: fraktur-ocr, strip}`
  instead of `verify_in`; the comparison is without spaces and each token's `src` is the OCR's
  reading where it differs from the print.

### A verse text with headings (Beowulf)

`format: verse-text` reads a plain-text edition whose lines carry their numbers in the margin. Two options
serve an edition that prints section headings between the lines, as Harrison and Sharp's Beowulf does:
`headings: true` takes a line in capitals as a heading, not a verse (a heading may run onto a second
line), and gives every line after it a `stanza` and a `stanza_title`, which the page shows as the section
title; `end_before: "APPENDIX"` stops reading before the back matter. The reader checks each margin number
against its own count and reports `margin-number-mismatch:N printed M` instead of trusting the print: the
edition misprints 2475 as 2175, and the manifest's `predicted_gaps` says so.

Three print habits become punctuation, not word: a dash after a stop (`eorðan.--`), an editor's `(?)`
query, and for Old English an inner quotation's single marks (`'Meaht`, `sceoldest!'`); an elision such as
`Wēn'` keeps its mark. A token of dots alone is a printed gap: it has no sound, and the overlay codes it
`lacuna`, `X`, `damaged`. The caesura (a run of three or more spaces) is counted after these merges.

### A Greek play (Sophocles, Ajax, Antigone and Philoctetes; Aeschylus, Persians)

`format: tei-drama` reads a play in Perseus TEI. Each `<l>` is one line, under its printed number, which may
carry a letter (591b, the second half of a verse divided between two speakers). The manifest supplies what
the file does not say: `edition.parts`, the parts of the play by first line, and `edition.speakers`, the
English name for each speaker label. Delivery (spoken, chanted, sung) comes from the file's divisions. The
fields are in `docs/schema.md`.

- `treebank.format: agdt-stream` matches the treebank to the edition as one run of words, because its line
  citations follow another print in the songs. A word the two texts print differently is declared in
  `treebank.differences`; an entry that matches nothing is reported.
- Compare the file with the printed page. The Perseus Antigone gives Storr's text but keeps Jebb's reading in
  places. Each such place was read on an image of the page and is declared in `edition.corrections`, with its page.
- Read the delivery of a last scene line by line. In the Antigone the file runs sung stanzas and the spoken
  verses between them together; `edition.delivery` tells them apart.
- `metre: trimeter` scans the spoken verses. Read every resolution and every rarer licence the draft
  counts: a name whose long alpha the spelling hides (Μενέλᾱος, Λᾱομέδων) scans as a false resolution
  until the quantity table lists it. Porson's law, which the scanner does not use, is a free check on it.
- `edition.metres` names the runs of spoken lines that are trochaic tetrameters. In the Persians the Queen and
  Darius change from one measure to the other, so read where each run begins and ends. A line
  that fits no measure as the edition prints it is declared `as: none`, once the page has been read.
- `edition.splits` parts two printed lines that the file runs together. In the Philoctetes these are cries on a line
  of their own and the parts of a verse shared by several speakers. Compare the count of lines with the page.
- A play no treebank covers can start from the automatic parse of GLAUx (`public/xml` of perseids-publications/glaux-trees),
  which has the same format. Read the row for the play in GLAUx's `metadata.txt` first, for the license. In the Philoctetes
  a third of the words needed a new lemma or tag, so every word has to be read, and then read again by another pass.
- Speeches are the natural unit for aligning a prose translation: match speech to speech first, then
  sentence to line inside each.

### Annotating a long poem with no treebank

Beowulf's 17,394 words were annotated in 21 ranges of 120-210 lines, each by one hand working from the
same convention table, then harmonized (`zz-harmonize.yaml`). What made the hands agree:

- **A work sheet per range** that shows each line's tokens beside every glossary entry that cites the
  line. Harrison and Sharp's glossary cites line numbers, so indexing it by line gives each word its
  edition parse at hand. The index is noisy (a citation under the wrong line, an entry cut short), so the
  sheet is evidence, not an answer.
- **Two probe ranges first**, at the start and the end of the poem. Their questions settled the table
  (indefinites, reflexives, the inflected infinitive, comparison, ie spellings) before the other 18
  started.
- **A range check** that reports any token missing a field and tests the declared stave against the
  first sound of every starred word. It strips a prefix only where the glossary prints the headword
  with a hyphen after it, so it still flags some correct lines; each hand reads its flags.
- **Two kinds of note.** ` | note` on a verse line is shown with the meter, so it is kept for what a
  reader needs (a hypermetric or damaged line); ` || comment` is the hand's reason for the reviewer
  and is kept in the overlay as a comment.

## EPUB books

`weft epub` writes a book for each finished major work, and for each collection, into `site/build/epub/`; run it
before `weft build`, which links the books it finds there. It needs the `epub` extra (`uv pip install -e '.[epub]'`).
The deploy runs it with `--seed`, which first fetches the published books so an unchanged work keeps its version.

To add a work: its manifest must say `extent: whole`; add it to `SPEC` in `pipeline/weft/epub.py`; put larger cover
art in `art/epub/<work>.jpg` with an entry in `art/epub/credits.json` if the image in `art/works/` is too small.
A book's About page lists its versions and what each changed. A rebuild works that out by comparing the new text with the
published file that `--seed` fetched, and stores the list in `index.json`. `art/epub/history.json` holds the versions made
before 2026-12-30, and is used when the published index cannot be fetched. Only the newest file of a book is kept.
A Chinese title that uses a new character fails the cover and names it: add the character to the font subset.

## The overlay

Where no treebank exists, the overlay carries lemma, morphology and gloss for every token (and for
verse the meter and staves). Write it in the compact spec and expand it:

    weft overlay <work> <spec.yaml> --out stanzas-81-110.yaml

The spec is a YAML file: `by`, `date`, `why`, `status`, and `lines`, a map from line id to the line's
annotation. A line is its tokens as `Surface|gloss|lemma|code`, separated by ` ;; `; a stave word
carries a leading `*`; a verse line may begin with its metre, `a g ::` (long line, a-verse, stave g),
`b g ::` or `f sk ::` (full line, staves sk), with ` | note` at the end for an irregular line. The
code is a shorthand for Universal Dependencies features, the grammar the Hávamál overlays were
written in: `N.afp` is a noun, accusative feminine plural; `PN.gms` a proper noun; `A.nms.c` a
comparative adjective; `V.i3s.pr` a verb, indicative third singular present, `V.s2p.pa` subjunctive
past, `.neg` for the suffixed negative, `.m` for the middle voice; `V.inf`, `V.pp.nms` (past
participle), `V.prp.nfs`, `V.imp2s`; `AUX.i3s.pr`; `P.ns1` a personal pronoun by case, number and
person (`P.as3m` adds gender; `P.ds3` is the reflexive); `DEM.nms`, `POSS.ams`, `INDEF.nms`,
`INT.nns`, `REL` for the other pronouns and determiners; `D.fs`, `Di.ms` the definite and
indefinite article; `NUM.dfp`; and `ADV`, `ADP`, `CC`, `SC`, `PART`, `INTJ`, `SYM` bare. A code
already written as UD features is passed through. The expander checks every surface against the
generated text and refuses a spec that does not match it, so the ids cannot drift; it is the same
expansion the Hávamál overlays for stanzas 81 to 164 were produced with.

A ` || comment` at the very end of any line is the annotator's reason for the reviewer: it is kept as a comment
and never shown. On a verse line a ` | note` joins the meter and is shown on the page, so keep it to what a
reader needs (an irregular or hypermetric line). A ` | note` on a prose line has no field on the page; the expander keeps it as a comment above the
line's entries (`# rag.9.17: bæði is the subjunctive of biðja`), so the reviewer reads the reason where
the annotation is.

Method: build a reuse map from the overlays of sibling works (`weft overlay --reuse <work>` prints
the most common annotation for each form), fill the matches, and then read every line in context
and override what the context changes. The overlay's `by:` names the method; `status: draft`
stays until a human reviewer lifts it.

When several annotators work one long text in parallel (Ragnars saga, 20 chapters, seven hands), write
the shared convention table first: the frequent forms with their analysis (er, at, sem, þá, sá, þessi,
ekki, fyrr against fyrri), the headword for each variant (yðvarr, not yðarr), and the fixed English form
of every name. The reviews still found the residue there, in forms the table did not list.

## The Greek lemma sensor

A Greek work drafted from GLAUx, whose parses are automatic, is checked against LSJ: `weft draft` reports
`lemma-not-in-lexicon` for a treebank lemma whose letters match no LSJ headword. Run `weft lexica` once on a
machine to fetch the pinned Perseus LSJ (about 280 MB, into `~/.cache/weft`, never committed); without it
the draft report lists the sensor under `sensors_skipped`. Names and adverbs are not checked. For each hit,
either correct the lemma in `curated/` (the sensor then passes it) or, if the lemma is a real word LSJ
files elsewhere or lacks, add it to `pipeline/weft/data/grc_lemma_ok.yaml` with the reason.

## Gotchas already paid for

- The Italian lexicon sensor reads only the shared `it_lexicon.yaml`; a work-local pronunciation
  table is used for the sound but flags every word as missing. Put Italian words in the shared table.
- German loanwords (Latin `-tion`, French names) cannot be read by the letter rules; give them an
  IPA map entry `{syl, northern, modern}` as Kant's Latin has.
- The German module reads a polysyllable missing from its lexicon by rule and reports it as
  `syllables-by-rule`; add the word, do not ignore the report.
- The gloss convention is one gloss per token; the count must match the token count line by line.
  Check all lines before writing, not one per attempt.
- Test fixtures that need `site/` must link its three files and make their own `build/`; a symlink
  to the whole folder writes the fixture's output into the real library.
- A run that pipes `pytest` into `tail` hides the exit code; use `pipefail` and print the code.
- Bellows's Hávamál, Thorpe's Edda, and the Kerr Manifesto number differently from the standard
  text in places; align by content and say so in the sense file's `aligned_by`.
- In a spec written with Python templates, `.replace("logi|", ...)` on a refrain line hits the lemma field
  as well as the surface; replace a longer key (`"logi|flame"`). `weft overlay` refuses a lemma that
  carries punctuation, which is how that slip shows itself.
- The CLTK copy of the heimskringla Hávamál stops at stanza 145. Check a "complete" file against
  the standard count before building on it.
- GLAUx, the automatic Greek parse, errs most on agreement with a word outside the phrase: neuter
  "things" and feminine "arts" or "sciences" parsed as masculine, subjects and predicates parsed as
  accusatives, and οἷον or an adverbial accusative parsed as a nominative. Metaphysics A.1 needed 57
  corrections in 748 tokens. Read every token of a GLAUx work, not a sample.
- The UD conversion of IcePaHC is automatic: it drops or adds person and case features (a case on the
  verb mun), converts þú and þetta as proper nouns, and now and then gives a wrong lemma. Grettis saga
  chapter 14 needed 54 corrections in about 1,100 tokens.
- A `verify_corrections` entry replaces every match in the source, so key it on context unique to the
  line (EXERCITU WILLELMI, not WILLELMI). The Bayeux transcription regularizes names the cloth spells
  otherwise; check a caption against the photograph and the 19th-century prints, not only the
  transcription.
- On cherokeedictionary.net, search with searchForExactMatch: the substring search caps its results
  and silently drops Feeling's entries. The result names the word list each entry comes from.
- Long translations read from OCR (Taylor 1801, M'Mahon 1857) need the page image wherever the OCR
  is unclear or the scan has margin notes: `https://archive.org/download/<id>/page/n<leaf-1>_w1400.jpg`,
  with the leaf from `<id>_page_numbers.json`.
- GLAUx's `subdoc` follows the Perseus page divisions, which can fall a few words from the printed
  page break, and a chapter can begin or end inside one (Republic 517, Politics 1252a, Ethics 1094b).
  Name the passage's first and last GLAUx sentence ids in the manifest, `treebank.sentences: [first,
  last]`, so the loader takes only those sentences.
- GLAUx splits crasis into two words (κ- + ἐκεῖνα for κἀκεῖνα, τ- + ἄλλα for τἆλλα). The loader rejoins
  them and gives the token the first part's parse; correct it in curated/ to the content word. When the
  second word opens with a diphthong, the whole diphthong merges into the crasis vowel (ἐγᾦμαι for ἐγὼ
  οἶμαι, its ι kept only as a subscript), and the loader allows for that.
- GLAUx tags the neuter article and adjective that head an item of a list (Marcus 1.1 to 1.17, τὸ
  καλόηθες) now nominative and now accusative. Choose one reading for the whole list and say so; in
  Meditations book 1 that choice accounts for half of the 260 correction entries.
- A long work shows what a short passage hides in the match of edition to treebank (Meditations books 3
  to 12, 25,872 tokens). An editor's sign with no letters (the obelus †) takes no treebank word. A word
  the treebank has and the edition lacks, or the reverse, is skipped and reported (`treebank-extra`,
  `form-mismatch: word|(none)`) and the match resumes at the next word both have; without that one
  missing word shifts every parse after it in the section. A word printed against a stop with no space
  (φύσιν·μὴ) is split at the stop for Greek, and a word printed against a dash (σώματος—τῷ, Republic
  518d) at the dash. Without that split the treebank's next word is taken as an enclitic of the joined
  token, and the word after the dash has no parse of its own.
- Several annotators working on one book choose differently for the same particle (μέν "on-one-hand" or
  "on-the-one-hand") and the same unsure lemma. Compare their glosses per lemma when they finish and
  settle the differences in a last overlay, `curated/zz-harmonize.yaml`.
- An electronic text can print a wrong breathing or accent that makes another real word (ἣ for ἢ, εἶς
  for εἷς, οὗν for οὖν). The treebank then parses the word printed, and the sensors pass it. Only a
  reader finds these: tell each annotator to look for them, parse the word meant, leave the text as
  fetched and list the cases in the manifest.
- The lemma sensor reads the parse's own tag when it skips adverbs. A token whose tag was corrected to
  an adverb in curated/ still fails unless its lemma is set there too.
- A colon followed by a space inside an unquoted YAML value (an alt text such as "Painted page: a
  woman ...") breaks the whole credits file and with it every build. Quote such values.
- When several hands gloss one work in parallel, settle the shared conventions first: the potential
  optative beside ἄν, the substantive article, adverbial accusatives, and the gloss for the key term
  (κοινωνία as "partnership"). The reviews of Republic and Politics found most of their defects there.
- The AGDT writes elision with a combining psili (δ̓, ἄλγἐ, ἄῤ) and splits οὐδʼ into οὐ + δ̓. The
  reconciler reads a psili on a word-final vowel after a consonant, or on a final rho, as elision, and
  rejoins a split pair; where the treebank cites a few words to the neighboring line (Iliad 1.154,
  1.526) it borrows them and reports `tb-line-borrow`. Where the treebank lacks part of a line altogether, borrowing would
  shift every line after it: name the line under `treebank: incomplete:` in the manifest (Iliad 18.604 and 18.605, or 8.548 and 8.552).
- The Latin module reads ngu before a vowel as gw (sanguis, lingua) and eu as one syllable only in seu,
  neu, ceu, heu and leuca; in deus, meus and eum it stays two.
- A Wikisource transcription of an inscription can carry stray marks (tildes in the Res Gestae) and
  spacing slips (a word split by a space, two words run together). Remove the marks with `verify_strip`
  and declare each spacing change in `verify_corrections`, so every token on the page is one word.
- The heimskringla normalized prose prints a dash between words as ` -- `. The drafter joins a free-standing
  dash to the word before it with a no-break space (`inni,\u00a0--`) and strips it as punctuation; the
  trailing-punctuation pattern must accept a dash of more than one character, or the word keeps it.
- Old Norse hj is [hj] in the old-norse scheme and [ç] in modern Icelandic (hjarta, hjörvi). The norse
  module once read it as [j] in both; a change to a sound rule is checked by redrafting every work in the
  language and diffing gen, which should show only the tokens the rule names.
- A word that is a homograph of a convention-table form (bæði the verb, heim the noun heimr, kveðr from
  kveðja) is where parallel annotators depart from the table; ask for a ` | note` on each departure.

- An OCR text with no proofread transcription (Holder's Saxo) is checked by voting, not by reading every word: take
  the OCR of each scanned copy (archive.org often has three or four), align them word by word, and read on the page
  image every word where they disagree or where a later edition differs. The OCRs share some misreadings (I for l,
  e for c), so a majority is not proof; and one copy can have damaged type the others do not (earcerem for carcerem
  in the Toronto copy of Holder), so the edition follows the print, with the copy named in the correction.
- A margin line number that the OCR reads as letters (jo for 40, s for 5) can be "corrected" into a word and double
  one (diu diu). After building the corrections, list every one whose OCR side has a one- or two-letter token, and
  every line with the same word twice in a row.
- A Project Gutenberg translation may be a later reprint, not the first edition (Elton's Saxo is the Norroena
  reprint of 1905, which changes some words); compare it with the first edition's OCR before naming it.
- A Project Gutenberg text can also lack whole passages (Lang, Leaf and Myers, Iliad 16: about 2,600 of 9,300 words, in
  14 places). Compare its word count with a scan's before aligning it, and put back what is missing from the page.
- Parallel annotators diverge on headword spelling (adfirmo and affirmo, se and sui) and on optional UD features
  (Voice on gerundives, NumType, Aspect on sum). Fix these in the convention table before the work starts, and
  harmonize afterwards with one rule per class over every token, not form by form.
- A Wikisource text that cites one edition can carry another's text (the Latin Bede names Migne's Patrologia but
  prints Plummer's 1896 text, down to his run-together utSaxonum). Before verifying against it, diff it word by
  word with the OCR of the edition you name; when every difference is an OCR misreading or a margin note, verify
  against the clean transcription and say so in the edition record (bede-hist-1-15).
- The whole-volume OCR of a collected edition (the Correspondance de Napoléon Ier, 1.4 MB for one 237-token item)
  is a usable verify source: the check is a search for each line, so the rest of the volume does no harm. Find the
  item's leaf from the running heads (`grep` the page numbers around it) before fetching page images.
- A shared pronunciation lexicon loaded as YAML keeps the last of two duplicate keys without a word, which
  would change the sound of every work that uses the word. After adding entries, list duplicates
  (`grep -o -E '^"[^"]+":' <lexicon> | sort | uniq -d`) and redraft the other works in the language.
- A YAML list item that ends in a colon (`- fait un effort et reprend d'une voix ferme:`) is read as a mapping,
  not a string. Quote any line of a spec or edition that ends in a colon. A bare year in a subjects list (1814)
  is read as a number and fails `about-curated-subjects`; quote it too.
- `weft quantities` proposes from lemmas, so it proposes nothing before the overlay exists: annotate first. A
  work's manifest may name several quantity tables (`quantities: [shared, other works', its own]`); the tables
  of the other Latin works covered 155 of Bede's 372 forms before any new entry was written.
- Old English is not yet buildable from archive.org OCR: the scans of Plummer and Earle (1892) and of the EETS
  editions render þ, ð, æ and the Tironian 7 as noise in nearly every word, and the clean electronic texts online
  are under copyright notices. Wait for a high-resolution copy or a proofread transcription (pin 104, 105).

- `weft pin --edition` is for an edition read from the pinned file itself (stanza-text, conllu). On a work in the
  weft-edition format it points `edition.file` at the fetched text, which `weft draft` then tries to parse as the
  edition. Pin a verify source without `--edition` (it lands in `sources_extra`) and keep `edition.file: edition.yaml`.
- The library build loads every manifest in `texts/` for the ordering, so one manifest that fails to parse (an
  unquoted `: ` inside a `name`) blocks `weft build` for every work in the checkout. When several builders work in
  parallel, quote every manifest string that contains a colon as you write it, and run `python -c "import yaml, ..."`
  on the manifest before anything else.
- Several builders appending to one shared lexicon at the same time: append only, in one shell command (`cat >>`
  with a heredoc), with the key check (`grep -c '^"word":'`) run inside the same command, because the file moves
  between the check and the write. Never rewrite the file. Run the duplicate-key recipe once more when the batch is
  done (the 2026-11-06 batch: ten builders, zero duplicates by this rule).
- DBNL (dbnl.org) marks each edition's rights: look for "Auteursrechtvrij" against "mogelijk auteursrechtelijk
  beschermd" on the edition page, and prefer a diplomatic transcription of the old print (Vondel's 1654 Lucifer,
  `vond001luci01`). A modern critical edition (Stutterheim's Bredero, Kuiper's Geuzenliedboek) may still serve as a
  verify source for the public-domain text it prints, with the apparatus set aside, and the manifest says so. The
  whole-edition plain text is at `https://www.dbnl.org/nieuws/text.php?id=<id>`; `weft pin` keeps the URL's
  extension, so a DBNL page lands as `sources/<name>.php` (plain text inside; harmless). Some DBNL editions are
  withheld at the rightsholder's request (Lulofs's Reynaert) or are scans only; Project Gutenberg had the only
  proofread public-domain Comburg text.
- A verse work in a language without a metre module uses `unit: section` with `section_noun: stanza` (La
  Marseillaise, the Wilhelmus, Winternag): `weft check` demands a `metre` on every line for `unit: stanza-line`,
  and a guessed metre is worse than none.
- A Wikipedia title that names a namesake (the journal Itinerario, not Linschoten's book) fetches cleanly and
  wrongly; `weft check` cannot tell. Read the lead of `about.yaml` once after `weft about`. Where no article on the
  text exists, name the author article with `match: author` and write `curated/about.yaml` for search.

## A first pass at Greek glosses

`weft gloss <work> <first> <last>` proposes a gloss for each treebank word from the LSJ entry for
its lemma, after `weft lexica`. The pick is LSJ's first translation and does not read the context,
so a word with several senses or two entries goes to a review queue with its candidates. The
output is `gen/gloss/<range>.yaml`; no page reads it, and it is not committed. On the Odyssey
proem (74 words) 67 are queued. Of 64 words that could be compared with the hand glosses, 53
share a word with some LSJ translation of the lemma and 29 share one with the pick. It can help
an annotator find candidates. It does not replace the hand gloss.

