# Adding a book of Homer

These scripts take one book of the *Iliad* or the *Odyssey* from the pinned Greek text to a finished page: every word
glossed and parsed, the meter marked, two translations lined up with the Greek, and notes for a general reader.

The scripts do the counting, the copying and the checking. People (or language models) do the reading. Each stretch of
the book is read at least twice, by two readers, and then audited by a third. This page says what to do and in what order.
You should know some Greek. You do not need to know the scripts.

## What you start with

- A clone of this repository, with [`uv`](https://docs.astral.sh/uv/) installed. Run every command from the top folder.
- The sources of the work. They are not in git, so fetch them once. The command checks each file:

      uv run weft acquire homer-iliad --accept-licenses

- The Liddell-Scott-Jones lexicon (LSJ), which the draft uses for vowel lengths: `uv run weft lexica`

Every script takes the number of the book first. For the *Odyssey* add `--work homer-odyssey`.

Your unfinished work goes into `private/homer/`, in one folder per book, such as `private/homer/homer-iliad-book06/`.
Git ignores it. To keep it somewhere else, set the environment variable `HOMER_WORK` to that folder.

Three folders under `texts/<work>/` are written for you: `curated/`, `notes/` and `sense/`. Do not edit a book's files
there by hand. Correct your own files and run `finish.py`, and it writes them again.

In the commands below, N is the number of your book.

## Step 1. Name the book and draft it

    uv run python tools/homer/newbook.py N

The first time, the script finds the book, reports any gap in its line numbers, and prints the rows to add to
`texts/<work>/manifest.yaml`. Add them, correct the `extent` line, and run the same command again. It now:

- saves a fingerprint of the books already published, so that step 6 can show they did not change
- drafts the book from the text and the treebank (a published parse of every word)
- cuts the book into batches of about 53 lines, and the translations into short numbered units
- writes a worksheet and a file to fill in for each batch
- lists the lines whose meter needs a person's decision

A gap in the line numbers is not always a fault. The edition leaves out 9.458-461 of the *Iliad*, for example, because no
manuscript has those lines.

Your book's folder now holds:

| Folder or file | What it is |
|---|---|
| `ws/bNN.txt` | the worksheet: each line, the treebank's lemma and tag, warnings, and earlier glosses of the same form |
| `spec/bNN.txt` | the file you fill in: glosses, corrections and notes |
| `tr/` | the translations as running text and cut into units |
| `al/` | the lines of the book, and a proposal for dividing the alignment among readers |
| `metre-todo.txt` | lines the scanner could not settle |

Read the draft's report, which the script prints. If it names `count-mismatch` and then many `form-mismatch` or
`tb-line-borrow` rows, look at the lines in turn: the treebank may lack some words of a line, and the draft then takes
them from the next line and pushes every later parse out of place. The script lists the lines the treebank lacks words of.
Name those it has only in part, and the last line of a stretch it lacks altogether, under `treebank` in the manifest, and
run the script again. *Iliad* 18 needed this:

```yaml
treebank:
  incomplete: ["18.604", "18.605"]
```

## Step 2. Compare the printed translation

An electronic text can lack passages that the printed book has. The file for Lang, Leaf and Myers had lost a quarter of
*Iliad* 16 and a fifth of book 18. Compare each translation with the scan text of the printed book. `<short>` is `butler` or
`lang`:

    uv run python tools/homer/trdiff.py N <short>

It lists each place where one has more than four words that the other lacks. Page headings and footnotes of the print will show up, and so will
misreadings of the scan. Run it again with `0` at the end to see single words. Where the electronic text is at fault, look at
the page image, put the words back in `tr/<short>.restore.yaml`, and run `tr_units.py N`:

```yaml
- lines: "306-351"        # the Greek lines
  page: 323               # the page of the printed book
  old: "words as the file has them"      # must stand exactly once in the book
  new: "the same words, with the missing ones put back"
  why: "passage missing from the transcription"
```

An electronic file and a scan may also come from two printings that differ on purpose. Restore only what is a slip.
If the scan lacks some pages, or has other wording in many places, look for the scan of another printing and compare with that too:
`trdiff.py N <short> --scan FILE`. For *Odyssey* 24 the scan of 1887 had lost two pages of Butcher and Lang, and the printing of 1906 agreed
with the electronic file.

A scan can lack pages too (the pinned scan of Lang, Leaf and Myers lacks pp. 466-467, *Iliad* 23.519-592): `trdiff.py` then says
that words are missing from the scan. Look at the page numbers, and read those pages in another copy on archive.org.

To see one page of a book on archive.org, ask for it by leaf, counted from 0, and not by the printed page number:
`https://archive.org/download/<item>/page/n<leaf>_w1000.jpg`. The leaf is the page number plus a fixed number for each scan, which you
find by looking at one page: 13 for `iliadofhomerdone00home` (Lang, Leaf and Myers) and 19 for `cu31924026468417` (Butler).

The published file lists each passage that was put back. Do this before anyone aligns the translation. Name the scan you used
under `sources_extra` in the manifest.

## Step 3. Credits and sources

Write `by.yaml` in the book's folder. These lines are published, so say plainly who did what:

```yaml
name: the person or model who annotated
annotated: "one annotator pass and one independent reviewer pass per batch, by ..."
aligned: "Aligned by ... and checked by ..."
notes: "Written by ... and checked by ...; no person has yet read them through."
after: "What was changed after the audits, and by whom."     # optional, added in step 8
```

Put the books your notes will lean on in `src/` in the book's folder, or in `private/homer/sources/` if every book can use
them. For the ancient scholia on the *Iliad*, save
[this file](https://raw.githubusercontent.com/OpenGreekAndLatin/First1KGreek/master/data/tlg5026/tlg001/tlg5026.tlg001.1st1K-grc1.xml)
under its own name. `lookup.py` then opens them all:

    uv run python tools/homer/lookup.py il 9.410 416               # lines of the Iliad (od for the Odyssey)
    uv run python tools/homer/lookup.py find "ροδοδακτυλοσ"        # every line with this word, no accents, σ at the end
    uv run python tools/homer/lookup.py schol 9.182 9.186          # ancient notes on these lines
    uv run python tools/homer/lookup.py lsj μῆνις ἄτη 600          # dictionary entries, 600 characters of each

Give it a whole list of words in one call. It reads the dictionary once however many words you ask for.

## Step 4. Annotate

Fill in each `spec/bNN.txt`. A finished stretch looks like this:

    ## il.6.1  Τρώων δʼ οἰώθη καὶ Ἀχαιῶν φύλοπις αἰνή·
    1 Τρώων | of-Trojans |  | n-p---mg- | gender slot empty; Τρώς is masculine
    2 δʼ | and
    3 οἰώθη | was-left-alone
    @ il.6.1.3 gods-gone | In book 5 the gods fought on the field. ... || Iliad 5.846-909

- **A word** is `number word | gloss`. If the treebank is wrong or incomplete, add three fields: `| lemma | tag | reason`. Leave the
  lemma or the tag empty to keep the treebank's. Some rows come with a correction already filled in. Check it, and take it out
  if it does not fit.
- **A note** starts with `@`. Give the word or line it belongs to, a short name for it, the text, and after `||` the sources it leans on.
- **A comment** for the reviewer starts with `#`.

Check a batch as often as you like. It is done when the last line says OK:

    uv run python tools/homer/check_spec.py N b01

To see how a word is treated in this book or in a published one: `rows.py N WORD`.

### Glosses

One gloss for each word: what it means here, in this form. It is one English word, or a few joined by hyphens.

- Lower case, except names. American spelling. One English form for each name, the one the published books use.
- Show the case where English needs it: `of-Trojans`, `to-Zeus`, `with-words`. After a preposition the noun stands bare.
- A verb with no subject of its own carries the pronoun: `he-chose`. With a subject it stands bare.
- Show tense and mood: `was-weeping`, `struck`, `will-be`, `may-know`, `might-go`.
- Gloss small words lightly and the same way each time: δέ `and` or `but`, ἄρα `then`, δή `indeed`, γε `at-least`.
- Epithets literally: `white-armed`, `of-the-flashing-helm`.
- A line that stands elsewhere in Homer gets the same glosses, unless the sense differs.

### Parses

The tag has nine places: part of speech, person, number, tense, mood, voice, gender, case, degree. `v3saia---` is a verb,
third person singular, aorist indicative active. Correct what is wrong and leave the rest, even where you would have chosen
another valid name for the same thing. These points are settled for all the books:

| Word | How it is parsed |
|---|---|
| οὐδέ, οὔτε, μηδέ, μήτε | one word, `d--------` (the treebank splits them) |
| ὁ, ἡ, τό as "he, she, that" | lemma ὁ, pronoun; a true article is `l`; ὅς "who" is lemma ὅς |
| a τ- form used as "who, which" | lemma ὁ, pronoun |
| aorist or future with middle endings | voice `m`; an aorist in -θη- is `p` |
| present, imperfect, perfect in middle-passive form | as the treebank has it; `e` where the place is empty |
| φάτο, ἔφατο | imperfect of φημί |
| Ἴλιος | feminine noun |
| πότνια, γλαυκῶπις and other epithets | adjectives |
| -δε "toward", printed as a word | lemma δε, `g--------`, gloss `to` |
| τοι | the pronoun σύ where someone is addressed and a dative makes sense; else the particle |

### Notes

Write for someone who has not read Homer and knows no Greek. Say who a person is, what a custom or an object is, what
happened earlier or comes later, or why a line is famous. Four to six short notes to a batch are enough. Leave out a note that only
retells the lines.

Look up every fact that is not in the lines in front of you, while you write the note, and name the source after `||`. That
includes "only here" and "three times": count with `lookup.py find`. If you cannot confirm a thing, leave it out.

## Step 5. Align the translations

A row in `al/butler.1.txt` says which units of the English render which lines of the Greek:

    1-3 = E1-E4
    4 = E5

Every line and every unit is used once, in order. Keep the spans short, but only cut where the English really turns with the
Greek. You can divide the book among several files (`butler.1.txt`, `butler.2.txt`). Check them with:

    uv run python tools/homer/build_sense.py N --check

## Step 6. Review, rule on the meter, and build

First compare the batches with each other:

    uv run python tools/homer/sensors.py N

This prints questions, not errors: one word with two lemmas, a name spelled two ways, a repeated line glossed differently. Make
those alike. To change many words at once, write rows of `ID | gloss | lemma | tag | reason` in a file and run `setrows.py N FILE`,
with the full path of FILE (an empty gloss keeps the one that stands).

Then give each batch and each alignment to a second reader who did not write it. The reviewer reads everything again from the
Greek, opens every source, and corrects the file.

For each line in `metre-todo.txt`, decide the scansion and write it in `metre.yaml` in the book's folder:

```yaml
98: {metre: "—◡◡|——|—◡◡|—◡◡|—◡◡|—×", scanner: wrong, why: "ἔασι is three syllables with a long α"}
```

Leave out `scanner:` if the scanner offers your reading among others. Write `scanner: no-fit` if it finds none, and
`scanner: wrong` if it gives a different one. If the scanner's reading is right, the line needs no row.

When the scanner offers two readings, a test in `tests/test_golden.py` still wants its first one to be yours. If it is not,
the reason is mostly a vowel whose length the dictionary gives and the draft missed. Add the word to
`pipeline/weft/data/grc_quantities_lemma.yaml` with what LSJ prints, as for ἐπιθύω at *Iliad* 18.175, and draft again.

Now build. This checks every batch, writes the published files, runs `weft draft`, `weft check` and `weft build`, shows that the
other books are unchanged, and saves the questions in `audit/sensors.txt`. It stops at the first failure:

    uv run python tools/homer/finish.py N

An entry in a quantity table reaches every book that has the word, and `unchanged.py` stops the build when it changes a published
one. When the entry is right, the other books were wrong: draft them again too, and look at each word that changed. If one spelling
has two lengths, give the length by the word's id (see step 7). `sound.yaml` and `phrase.yaml` in the book's folder can still set the
sound of one word and the row "Spoken whole" of one line by themselves. Use them only for what no table can say, because nothing
draws them up again when the tables get better.

A row whose value is the word as printed, with no macron, keeps every vowel of it short. Use it when the dictionary's long vowel is
not in this form: LSJ prints a long α in τραχύς, and the draft gave it to the last syllable of τρηχεῖαν (*Odyssey* 5.425).

Do not change the text under `predicted_gaps` in the manifest for a new book. It is copied into the run report of every book, and
`unchanged.py` then stops the build. Write about the new book in the comments of the manifest.

Do not correct a vowel length by hand first. The draft takes lengths from the dictionary by lemma, and endings from case and
number. When you correct a lemma or a tag, the next draft uses it.

## Step 7. Lay the sound beside the meter

Do this for every book, before the audit:

    uv run python tools/homer/meter_sound.py homer-iliad --book 20 --where 3

Greek spelling does not show whether α, ι or υ is long, so a missing length is silent: the word is sounded, only wrongly. The
verse shows it. The tool takes each line's scansion and looks at every open syllable, one that ends in its vowel. It lists the words
that are sounded short where the verse has a long syllable, and the words that are sounded long where the verse has a short one.
Final vowels before a vowel are left out of the second list (epic correption). With `--ends` it also lists final syllables, where
most rows are only verse.

The first run, in December 2026, was made on 21 finished books. The lists had 311 rows and 924 words, and most were real mistakes, among
them names as common as Poseidon and Tydides. The audits of those books had not found them.

Rule on every row until both lists are empty.

1. Look the word up: `lookup.py` for LSJ, then Cunliffe's *Lexicon of the Homeric Dialect* or Autenrieth. **The dictionary decides
   whether a vowel is long. The verse only shows where to look.** For a name the dictionaries do not mark, the verse is enough if
   the name stands so in every place, or the way it is formed is. Say in the entry which it was.
2. If the vowel is long, add it with its source. Lengths of a word go in `pipeline/weft/data/grc_quantities_lemma.yaml`. Write only the
   letters that are long, `not:` for forms that are short, and `for: epic` when it holds only in Homer. Lengths of one form go in
   the poem's own table, `grc_quantities_iliad.yaml` or `grc_quantities_odyssey.yaml`.
3. If one spelling has both lengths, use the word's id as the key in the poem's table: `"il.1.362.8": "ῑ̔́κετο"`. ἵκετο is long
   there because the augment is in it, and short where there is no augment. Such an entry is the whole word with all its lengths,
   and wins over every other table.
4. If the vowel is short by nature and only lengthened for the verse (the first of Ἀπόλλωνα), leave the sound alone and write the
   lemma in `tools/homer/meter_sound_known.yaml` with the reason. The same file takes words that are heavy for another reason, such
   as a lost digamma, and diphthongs cut short inside a word. The tool then leaves them out and counts them.

What the first run taught:

- Most mistakes come in families. A rule for the ending (-ᾱσι in ἔᾱσι, -ᾱ in προσηύδᾱ) or for a word and its compounds mends many
  rows at once, and mends the words in the unpublished books that no one has looked at yet.
- LSJ often gives the length in a note at the end of the entry or beside one form, not at the headword, and it can hold for one tense only.
  Read the note to its end.
- A rule by lemma reaches every Greek work. LSJ says when a length belongs to Homer only (ῑ in ἰάομαι). After a
  change, draft the other Greek works too, and check every word that changed.
- Pay attention to words that look alike: πῡρός, wheat, and πῠρός, of fire.
- The tool also reads other Greek verse whose lines have a meter: `meter_sound.py sophocles-ajax`.

## Step 8. Audit

    uv run python tools/homer/mkaudit.py N

This writes samples of the finished book: every word in three files, every note in two, and every third span of each
translation. Give each to a reader who has not worked on that part, and ask for a list of what is wrong and what is doubtful, with
the reason. The auditor changes nothing.

For each finding, ask what kind of mistake it is and look for the others of its kind with `rows.py` and `sensors.py`. Correct
words with `setrows.py` and notes with `notefix.py`. Have someone else check your corrections. Add the `after` line to `by.yaml`, and run
`finish.py` again.

## Step 9. Finish

- Do not write in a note that another book is not in the library: the remark goes stale when that book arrives. Give the book and line only.
- Extend the book's test in `tests/test_golden.py`: number of lines and words, one known line, the list of pages.
- Add the book's lines and words to the poem's totals in `test_draft_is_deterministic_and_matches_committed_gen`, and run
  that test. It needs the sources, so it is skipped online, and a stale total shows only here.
- Say in a comment in the manifest what the draft reported and how many parses were corrected.
- Update the work's row in `README.md`, and add a note to `CHANGELOG.md`. Say who annotated, who checked, and whether a person has read it.

## The scripts

| Script | What it does |
|---|---|
| `newbook.py` | starts a book (step 1); safe to run again |
| `mkws.py` | writes the worksheets; `newbook.py` runs it |
| `tr_units.py` | cuts the translations into units |
| `trdiff.py` | shows where a translation differs from the scan of the printed book |
| `check_spec.py` | checks one batch |
| `lookup.py` | opens the poems, the scholia, the dictionary and your sources |
| `rows.py` | shows a word wherever it stands in a book |
| `build_curated.py`, `build_sense.py` | write the published files |
| `sensors.py` | lists questions about the whole book |
| `meter_sound.py` | lists words whose sound does not agree with the meter (step 7); `meter_sound_known.yaml` holds those explained |
| `finish.py` | runs every build and check |
| `unchanged.py` | compares the published books with the fingerprint |
| `mkaudit.py` | writes the audit samples |
| `setrows.py`, `notefix.py` | apply a file of corrections to words or notes |
| `hlib.py` | shared parts of the other scripts |

Some books need more by hand than others. The treebank has no parse for about 130 words of *Odyssey* 9, for example, and the
annotator supplies them.
