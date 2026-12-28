# Adding a book of the Aeneid

These scripts made book 1 of the Aeneid. They turn a new book into a page of the same work: the text and the treebank come from
pinned files, one pass annotates the words, a second reviews them, and scripts check everything a script can check. With
`--work NAME` they serve another Latin poem in hexameters that is set up the same way.

What is published lives in `texts/virgil-aeneid/`. The working files (worksheets, annotated batches, audits) live in one folder for
each book, `private/latin-epic/virgil-aeneid-bookNN/`, which git ignores. The environment variable `LATIN_WORK` names another
place. Run every script from this folder with `uv run --project ../.. python SCRIPT`.

## What differs from book 1

**Treebank.** Book 1 has a whole treebank, in four files of the Harrington Trees (CC BY-SA 4.0). For other books that
collection has only selections, seen on 2026-12-28 in the same commit: 2.40-56 (file 4577), 201-249 (4578), 268-297 (4600) and 559-620 (4601);
4.160-218 (4793, a later copy of 4778), 259-361 (4779) and 659-705 (4780); 6.295-332 (4808), 384-425 (4809), 450-476 (4810) and 847-901 (4824, a later copy of 4811). It has nothing of book 3. Name each file under `treebank.parts` with its lines, and open it to
see that it holds them. The run file counts the lines that no part covers (`lines_without_treebank`). They are not failures, but every word in
them needs a lemma and a tag from the annotator, and one without them is reported as `no-treebank-word`. The worksheet offers a first guess
for such a word, from the same form elsewhere in the library, marked `GUESS`. A guess takes the commonest reading of the form and is often wrong
for *qui*, *hoc*, *quae* and the like: read each as if it were empty.

**Text.** The Perseus file holds all twelve books. It has slips, and so has the book it was made from: the file and the page images of
Greenough's edition (Internet Archive, `bucolicaaeneisge00virguoft`) must be read side by side, and each difference goes under
`edition.corrections`. In book 1 that gave seventeen, in book 2 eleven. `text_diff.py 2` lists where the file differs from the scan texts of Greenough and
Hirtzel, in words and in stops. Most rows are misreadings of the scan, so look at the page: its image is
`https://archive.org/download/bucolicaaeneisge00virguoft/page/nLEAF_w1200.jpg`, where the leaf is the printed page and 21 (page 59, where book 2
begins, is n80; book 3 begins on page 84, book 4 on page 106, book 6 on page 155). The leaves of pages 156 to 159 are bound in another order (156, 158, 157, 159), so go by the printed page number. The file may hold what book 1 did not: a `<note>` inside a line, which is left out, a `<choice>` of two spellings, of which the
printed one is taken, and a passage of several lines in brackets, which gets one pair (2.567-588).

**Vowel lengths.** Each book has its own table, and all of them are read as one. A form that another book already has is left out of the new table, and a word whose
lengths differ from it there stands under its own id. That holds for later books too, when a book fills a gap as book 3 did.

## Steps

1. **Manifest.** Under `pilot.also` add `{book: 2, first: 1, last: 804}`, and put the book into `extent`. Add a page (`number: 2`), the treebank parts, the
   corrections, the half-lines and the lines that run on (`line_metres`), and the new table under `quantities:`. Create the table as an empty file. Run
   `uv run weft draft virgil-aeneid`: this writes `gen/book02.yaml`, and `gen/book01.yaml` must not change. The failures should be `quantity-unknown`,
   `metre-ambiguous`, `no-treebank-word` and a few `form-mismatch`, and all go when step 8 has written the words. Declare a word that the
   treebank spells or splits otherwise under `treebank.differences`.
2. **Worksheets.** `mkws.py 2` cuts the book into batches of about 55 lines at sentence ends. `ws/bNN.txt` is for reading and `spec/bNN.txt` is
   for filling in. The lengths in it are a proposal from Lewis and Short, the library's other tables, the endings and the verse. A spec that exists is
   not written over: after a change to the text move the old ones aside first.
3. **Credits.** Copy `by.yaml` from book 1's folder and make it say who did what for this book.
4. **Annotation.** One pass fills in the batches by `words.md`. `check_spec.py 2 b01` must say OK: every word has a gloss, a headword, a
   whole tag and its lengths, and every line scans, or has a row that says which licence it takes.
5. **Review.** A second pass, which has not seen the first one's reasoning, reads every row against the Latin and corrects in place.
6. **Translations.** `tr_units.py 2` cuts Mackail and Williams into units and compares each with a scan of the printed book. Look at each difference in
   `tr/*.diff.txt` on the page and put slips right in `tr/<name>.fix.yaml`. The Williams file had 37 in book 2: a capital I for l, a word
   misread, a first word of a line lost, a comma where the page has an apostrophe (*Pallas, grace*). Do this before the alignment: a comma ends a unit, so a later
   fix renumbers the units. The diff files list words only. `stops.py 2` lists the places where a stop differs, or where a sentence of the file opens with a
   small letter. In book 4 nearly half of the 60 slips in Williams were of that kind. Its page images are at `neidofvirgil00virg_0`, where the leaf is the page and 35. Mackail prints three
   points where Virgil left a line unfinished; they stay. His italics are `_marks_` in the file, and the script drops them. Write `al/<name>.all.txt` (`1-4 = E1-E5`; a file called only `<name>.txt` is not read), have a second pass review
   it, and check it with `build_sense.py 2 --check`. The page images of Mackail are at `bub_gb_XooOAAAAQAAJ`, where the leaf is the page and 8. In book 6 the Williams file had 113 slips, 42 of
   them the figure 0 for the word O.
7. **Notes.** Write `notes/*.txt` by `notes.md`, with the source open. A second pass checks each fact against its source.
8. **Build.** `finish.py 2` writes `curated/`, `notes/`, `sense/` and the table, then drafts, checks and builds the work, and runs `sensors.py`. Read every row of
   `audit/sensors.txt` and settle it. S13 lists each form that an earlier book reads otherwise: keep the difference only where the sense differs, and if
   the earlier book is the one that is wrong, put that right in a commit of its own. `rows.py 2 WORD` shows a word wherever it stands, and `setrows.py 2 FILE` applies a list of fixes.
9. **Audit.** `mkaudit.py 2` writes samples for readers who correct nothing and only count what is wrong and what is doubtful; `--whole` gives them the whole book, in runs of lines. When two errors are of one
   kind, look for that kind in the whole book, and add a sensor for it.
10. **The rest.** The picture, `weft about`, the README row, `docs/languages.md`, a test and the changelog, as for any work.

## What book 1 taught

- **Scan early.** A line that does not scan is often a wrong word and not a licence. Line 656 has *ita* in the file and in the printed book,
  and only the meter showed that Greenough's printer had dropped *iter*.
- **The meter cannot see everything.** It tests a vowel only where the syllable is open. The other lengths rest on the dictionary and the list in
  `words.md`, and they need the reviewer's eye.
- **Marks for the scanner.** U+0361 ties two vowels into one syllable (`aure͡is`), and U+0308 keeps two apart (`danaüm`). `jj` makes a syllable heavy
  before one i (`trojjae`), and `hocc` does the same for *hoc*.
- **The treebank is students' work.** Its word division is sound. Its tags and headwords are a start and need reading, each one.
- **Participles** that the dictionary treats as adjectives were the audit's most common finding. `sensors.py` now lists those whose article quotes
  the very line.
- **Names of peoples** need one rule from the first batch on, or every batch makes its own.

## What book 2 taught

- **Lewis and Short quotes many lines.** S15 lists a word that the dictionary quotes from its own line under another headword, as *Hesperiam*
  (2.781) under *Hesperius*. The sense it gives there counts too: *iamdudum* at 2.103 is "at once".
- **One spelling can have two lengths.** The table holds one form for each spelling, so *oris* "shores" once took the short *i* of
  *oris* "of the mouth" (1.1). After the draft, run `uv run python tools/latin-epic/endings.py virgil-aeneid`: it compares the ending
  of every noun, adjective and pronoun with its case and number. Give the odd word its own entry, `"aen.2.171.7": "mōnstrīs"`.
  Then read each line the scanner lengthened: *mora* that must be long is "mulberries", and *venit* with a long e is the perfect. A
  short u in *fugit* makes it present, whatever the treebank says.
- **One phrase, one treatment.** The audit's doubtful rows were mostly a word glossed in two ways in different batches. Read S6 and S13 with that in mind.
- **Lines the treebank leaves out** had no more wrong words than the lines it covers, once each guess was read as if it were empty.

## What book 4 taught

- **A name can hide a false length.** *Iarbas* was measured with two syllables. The scanner accepted it, because a spondee in the fifth foot is
  allowed, though rare. S16 lists such lines: there was one in book 1 and one in book 2, and both are sound. Greek names with *i* before a vowel need U+0308 (`iärbās`).
- **Endings that the meter hides.** `endings.py` now also looks at accusative plurals in *-īs* and at passive infinitives. Nothing else in the build tests them.
- **A line in brackets inside a speech.** The file writes some deletions inside the tag of the speech (4.126, 4.273). They are now shown in brackets like the others.
  Compare the brackets of the page with `<del>` in the file.
- **Notes that name a commentator.** The audit's findings in the notes were of one kind: Servius, Conington or Greenough made to say a little more than he does. Open the
  passage again for every sentence with a name in it.

## What book 6 taught

- **Read every licence as a question.** Line 684 ends in *videt* in the file and in the printed book. The first pass kept it and called its short syllable a licence. It is
  a misprint for *vidit*, which Conington, Hirtzel and Butler print. A licence that no commentary mentions is probably an error.
- **The scanner can hide a wrong foot.** It takes the cheapest way through a line. At 507 the real reading keeps *te* before *amice* and shortens it, which costs more than a
  false one, so the feet came out wrong and nothing failed. `metre_licences` in the run file counts such lines: compare the feet of each with its commentary. A scansion the
  scanner misses goes into `curated/zz-metre.yaml`, under the line's id.
- **Editions differ from commentaries.** Butler's text is not Greenough's. A note must hang on the word this text has (383, 806), and say what the other reading is.

## What book 3 taught

- **Notes on the verse are nobody's job unless you give them out.** The writers of the notes divide the lines by story. Write the notes on hiatus and on lengthened
  endings yourself, after `finish.py`, from the lines under `metre_licences`.
- **A licence row silences the checker.** A `~` row lets any scansion of its line pass, so a false one is not seen (3.211). Work out the feet of each such line.
- **Two marks the scanner now reads.** *dehinc* is one syllable, and U+0308 makes it two (`dehïnc`, 3.464). *suasit* begins like *suadeo*, with sw.
- **Repeated notes.** Reviewers cut or rewrote about ten notes because another book, or the next writer's file, had already said the same. Give each writer the notes of
  the published books that speak of this one.

## The scripts

| Script | What it does |
|---|---|
| `text_diff.py BOOK` | the Latin file against the scans of the printed editions |
| `mkws.py BOOK` | batches, worksheets and empty specs |
| `lengths.py` | proposes the vowel lengths of a form (used by `mkws.py`) |
| `lookup.py` | Lewis and Short, the poem, the library's Latin works, and any source put in the work folder's `ref/` |
| `check_spec.py BOOK bNN` | checks one batch |
| `tr_units.py BOOK` | units of the translations, and their differences from the scans |
| `build_sense.py BOOK [--check]` | the alignments, checked and written |
| `build_curated.py BOOK` | words, notes and the length table, checked and written |
| `finish.py BOOK` | all of it, with draft, check and build |
| `sensors.py BOOK` | lists that show a class of error across the book |
| `stops.py BOOK` | stops and capitals of the translations against the scans |
| `endings.py WORK` | lengths of endings against case, number and voice (run it from the repository) |
| `rows.py`, `setrows.py` | find words, and apply fixes |
| `mkaudit.py BOOK [--whole]` | samples for an audit, or the whole book |

A quick start for the lookups: `uv run weft lexica` fetches Lewis and Short once.
