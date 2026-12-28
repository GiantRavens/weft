# Adding a book of the Aeneid

These scripts made book 1 of the Aeneid. They turn a new book into a page of the same work: the text and the treebank come from
pinned files, one pass annotates the words, a second reviews them, and scripts check everything a script can check. With
`--work NAME` they serve another Latin poem in hexameters that is set up the same way.

What is published lives in `texts/virgil-aeneid/`. The working files (worksheets, annotated batches, audits) live in one folder for
each book, `private/latin-epic/virgil-aeneid-bookNN/`, which git ignores. The environment variable `LATIN_WORK` names another
place. Run every script from this folder with `uv run --project ../.. python SCRIPT`.

## What differs from book 1

**Treebank.** Book 1 has a whole treebank, in four files of the Harrington Trees (CC BY-SA 4.0). For other books that
collection has only selections, seen on 2026-12-28 in the same commit: 2.40-56, 201-249, 268-297 and 559-620; 4.160-218, 259-361 and 659-705;
6.295-332, 384-425, 450-476 and 847-901. Name each file under `treebank.parts` with its lines. A line that no part covers is reported
as `no-treebank-line`, and its lemmas and tags are written by the annotator.

**Text.** The Perseus file holds all twelve books. It has slips, and so has the book it was made from: the file and the page images of
Greenough's edition (Internet Archive, `bucolicaaeneisge00virguoft`) must be read side by side, and each difference goes under
`edition.corrections`. In book 1 that gave seventeen.

**Vowel lengths.** Each book has its own table. A form that an earlier book has with the same lengths is left out of the new one, so
the manifest lists the tables in order.

## Steps

1. **Manifest.** Under `also:` add `{book: 2, first: 1, last: 804}`, add a page (`number: 2`), the treebank parts, the corrections, and the new
   table under `quantities:`. Create the table as an empty file. Run `uv run weft draft virgil-aeneid`: this writes `gen/book02.yaml`. The only failures should be
   `quantity-unknown` and the treebank's. Declare a word that the treebank spells or splits otherwise under `treebank.differences`.
2. **Worksheets.** `mkws.py 2` cuts the book into batches of about 55 lines at sentence ends. `ws/bNN.txt` is for reading and `spec/bNN.txt` is
   for filling in. The lengths in it are a proposal from Lewis and Short, the library's other tables, the endings and the verse.
3. **Credits.** Copy `by.yaml` from book 1's folder and make it say who did what for this book.
4. **Annotation.** One pass fills in the batches by `words.md`. `check_spec.py 2 b01` must say OK: every word has a gloss, a headword, a
   whole tag and its lengths, and every line scans, or has a row that says which licence it takes.
5. **Review.** A second pass, which has not seen the first one's reasoning, reads every row against the Latin and corrects in place.
6. **Translations.** `tr_units.py 2` cuts Mackail and Williams into units and compares each with a scan of the printed book. Look at each difference in
   `tr/*.diff.txt` on the page and put slips right in `tr/<name>.fix.yaml`. Write `al/<name>.all.txt` (`1-4 = E1-E5`), have a second pass review
   it, and check it with `build_sense.py 2 --check`.
7. **Notes.** Write `notes/*.txt` by `notes.md`, with the source open. A second pass checks each fact against its source.
8. **Build.** `finish.py 2` writes `curated/`, `notes/`, `sense/` and the table, then drafts, checks and builds the work, and runs `sensors.py`. Read every row of
   `audit/sensors.txt` and settle it. `rows.py 2 WORD` shows a word wherever it stands, and `setrows.py 2 FILE` applies a list of fixes.
9. **Audit.** `mkaudit.py 2` writes samples for readers who correct nothing and only count what is wrong and what is doubtful. When two errors are of one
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

## The scripts

| Script | What it does |
|---|---|
| `mkws.py BOOK` | batches, worksheets and empty specs |
| `lengths.py` | proposes the vowel lengths of a form (used by `mkws.py`) |
| `lookup.py` | Lewis and Short, the poem, the library's Latin works, and any source put in the work folder's `ref/` |
| `check_spec.py BOOK bNN` | checks one batch |
| `tr_units.py BOOK` | units of the translations, and their differences from the scans |
| `build_sense.py BOOK [--check]` | the alignments, checked and written |
| `build_curated.py BOOK` | words, notes and the length table, checked and written |
| `finish.py BOOK` | all of it, with draft, check and build |
| `sensors.py BOOK` | lists that show a class of error across the book |
| `rows.py`, `setrows.py` | find words, and apply fixes |
| `mkaudit.py BOOK` | samples for an audit |

A quick start for the lookups: `uv run weft lexica` fetches Lewis and Short once.
