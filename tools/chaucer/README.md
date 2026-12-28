# Adding a tale by Chaucer

These scripts are the working tools behind the Chaucer pages in the library. They take a tale from Skeat's printed text to the
files that `weft draft` reads: the words with their sounds, glosses, dictionary forms and grammar, the notes, and the prose
translation set under the lines. This page says how a tale is made, step by step.

The scripts do the counting and the comparing. The reading is yours: what a word means in its line, how a line is said, which
clause of the translation renders which verse, and what a reader needs to be told.

Before you start, read `docs/building.md`, and look at one finished tale (`texts/chaucer-pardoners-tale/`): its manifest, the
comment at the top of each file, and a page of its notes.

## The parts

| Script | What it does |
|---|---|
| `extract.py` | cuts the tale out of the pinned source into numbered lines, and checks the numbers in the margin |
| `compare.py` | sets the lines beside other transcriptions of the same print and lists every difference |
| `worksheets.py` | proposes a gloss, lemma and grammar for every word from the Chaucer already in the library |
| `check.py` | checks the annotation, the notes and the alignment as you write them |
| `align.py` | cuts the translation into numbered pieces, and checks how you have set them under the lines |
| `sweep.py` | finds the spellings the sound lexicon lacks, and the spellings that are two words |
| `sound.py` | checks syllables, rhymes and stress |
| `sample.py` | prints a random sample for someone else to check |
| `assemble.py` | writes the finished files into `texts/<work>/` |

`tale.py` holds what they share. Each script explains itself: run it with `--help`.

## 1. A working folder

Make an empty folder outside the repository. It will hold your worksheets and fetched files, and none of it is ever committed.
Copy `tale.example.yaml` into it as `tale.yaml` and fill it in: the work, its source, its sections and its last line. The example
is the Reeve's Tale. Every command below is run from the repository, and takes the folder as `--dir`:

    uv run python tools/chaucer/extract.py --dir ~/work/reeve

## 2. The text

Skeat's edition of 1894 is on English Wikisource, one page for each tale. Make the folder in `texts/`, write its manifest, and
pin the page and the translation by revision and hash (`docs/building.md`, steps 1 to 3). Then:

    uv run python tools/chaucer/extract.py --dir DIR
    uv run python tools/chaucer/compare.py --dir DIR

Give `compare.py` a second transcription, such as Project Gutenberg eBook 22120, and the text layer of a scan from the Internet
Archive. Most of what the scan reports is misread type. For the rest, open the image of the printed page and read it: the page
decides, not the number of copies that agree. Two transcriptions can share a slip, in a letter or in a stop: the Reeve's Tale had
one of each. The Friar's and the Summoner's Tales had "shall" for the printed "shalt" in three places, in both
copies: search the lines for "thou shall" and "thou" with other verbs, and read the page. So look at the stops in the scan as well, line by line, which `letters: true` passes over.
`letters: true` also takes i, j and l as one letter, so it cannot show "Justin" where Skeat prints "Iustin", or "fill" where he prints
"ful": both stood in the Merchant's Tale. `compare.py` lists every word with a j for that reason. For the rest, read the words that
`worksheets.py` finds new, and look up on the page each one that does not suit its sentence.

A word cut in two has all its letters, so it looks the same to a comparison of letters: the page had "convey en" for "conveyen" in the
Clerk's Tale. `compare.py` lists such lines apart, for a transcription that is not marked `letters: true`. When a run of lines is "(not
found)", the other copy most likely sets them in another place. Look for them there and compare them yourself.

Skeat printed lists of corrections to his own volume 4, one at the front of that volume and a longer one in volume 6. Look for
the lines of your tale in both, and put what you find under `corrections` in `tale.yaml`. If no correction falls in your lines,
say so in the manifest. Run `extract.py` again after every change to `corrections`.

A tale in stanzas, such as the Clerk's, needs three more settings in `tale.yaml`. `stanza: 7` on a section cuts it into stanzas of seven
lines, each a section of its own on the page, numbered 1, 2, 3 through the tale. `rhyme: ABABBCC` tells `sound.py` which lines rhyme;
without it lines rhyme in couplets. `linked: true` says that the same rhymes run through every stanza, as they do in the Clerk's
Envoy. A stanza that stands outside the numbering can be counted from 1 with `count_from: 1`. If the parts stand in several `<poem>`
blocks, give `start` and `end` as lists of the same length. A span of the translation may run from one stanza into the next.

## 3. The words

    uv run python tools/chaucer/worksheets.py --dir DIR

This writes `ws/01.txt` and so on. Under each line stands every word with a proposed gloss, lemma and grammar. A question mark
is a guess; a dash is a word the library has not met. Read every word in its line, also those without a question mark: `that`,
`as` and `ther` mean three things each, and the proposal is only the commonest.

In `ann/01.txt` write the words that need changing, and nothing else. An equals sign keeps what was proposed:

    3921.2 | Trumpington | Trumpington | PROPN,Number=Sing
    3923.5 | = | = | ADJ,Number=Plur

The gloss is one modern word, or a few joined by hyphens, for what the word means here. The lemma is the word as a Chaucer
glossary heads it: verbs in -en, nouns in the singular, names in their modern form. The grammar is Universal Dependencies.
`check.py` finds what is missing or malformed. `check.py --spread` lists words that have been given two lemmas.

If the lines are shared among several people, let each take whole worksheets, and settle the names and the common words first. In
the Reeve's Tale that was the miller (`miller` in the tale, `Miller` on the road) and the coarse words, which are glossed as they
were in the Miller's Tale. When all are done, run `check.py --spread` over the whole.

Then someone else reads it all again, against the text, and writes corrections in the same form in `review/01.txt`. Those are
applied last.

## 4. The translation

    uv run python tools/chaucer/align.py --dir DIR

This cuts the prose translation into pieces, a clause or a sentence each, in `english.txt`. In `align/01.txt` say which pieces
render which lines:

    3921-3924 = E31
    3925 = none

Keep the spans short, one to four lines where you can, and true: the English under a span renders those lines and no others.
`none` is for a line the translators left out. The translation of 1912 leaves out or softens what it finds coarse, and each such
place gets a note. `align.py --check` finds gaps and overlaps.

A sentence that runs on over lines left out, with its first words before the gap and its last words after, can be cut in two: name
the words where the second piece begins under `cut` in `tale.yaml`. Headings such as "Here beginneth the Reeve's Tale" are pieces
too, and `rubric` sets them aside. If any line has `none`, put `partial: true` on the translation in the manifest, or `weft check`
reports a gap. A row of asterisks in the book is a piece, and stands under the lines it replaces.

## 5. The notes

In `notes/01.txt`, one block for each note, on a line or on one word of it:

    @ 3921.2
    source: Skeat, Complete Works 5, note to A 3921
    A village near Cambridge.

Write what a first reader needs: who a name is, a custom, a word that misleads, a knot in the grammar. A note that says anything
from outside the poem is looked up as you write it, in a source you have open, and names that source. What you cannot find,
leave out. If `tale.yaml` names a commentary, `ws/01.notes.txt` holds its notes on your lines.

## 6. The sounds

    uv run python tools/chaucer/sweep.py --dir DIR

lists in `lex/missing.txt` the spellings that the shared lexicon (`pipeline/weft/data/enm_lexicon.yaml`) does not have, with
known spellings that look the same. Give each its sound in `lex/new.txt`: the spelling, a tab, the sound. A new spelling of a
known word takes the sound that word already has. A third column, after another tab, is kept as a comment in the lexicon: use it to
mark a dialect form, with the word it stands for (`swa`, tab, `swaː`, tab, `northern, so`). The notation is explained at the top of `pipeline/weft/middleenglish.py`. Then:

    uv run python tools/chaucer/sweep.py --dir DIR --homographs
    uv run python tools/chaucer/sound.py --dir DIR

The first shows every spelling that is two words, such as `see` (the verb, and the sea). Read that list for the vowel, not only the
sense. Pairs that slipped through before: `rome` (roam, and the city), `grete` (greet, and great), `moste` (must, and most), `leve`
(leave, and believe), `seeth` (boiled, and sees), `thoughte` (thought, and seemed). The second lists the lines that do not
come to ten syllables, the lines that do not rhyme as `rhyme` says (couplets, if it says nothing), and the words stressed against the beat. Look at each one. Usually a weak
-e is silent, a word is run together, or a French word has moved its stress. Write what you decide in `sound/fix.txt`:

    3921.6 e-                   the final -e of word 6 is silent here
    3921.6 e+                   it is sounded, against the rule
    3930.2 say /ˈkaun.tər.bri/  the word is said this way here
    3930.2 m 1                  it counts for one syllable here
    ok 3957 a true nine-syllable line

Skeat prints I for J. The rule takes the I of `Iuge` or `Ioye` for a vowel and drops the -e before it, so a word such as `trewe`
in `trewe Iuge` may need `e+`. A word that is said one way in one line should be said the same way in the next, unless the verse
asks otherwise.

Do not force a line. Chaucer has short lines and inexact rhymes, and `ok` with a reason leaves them as they are.

When nothing is left to decide, `sweep.py --add` puts the new spellings into the shared lexicon. It only adds. If an entry
already there is wrong, that is a separate change, because it alters the pages already published.

## 7. Putting it together

Write the comments that open the four files in `head/edition.txt`, `head/curated.txt`, `head/notes.txt` and `head/sense.txt`.
Take a finished tale as the pattern: they say where the text comes from, what was compared and corrected, and who annotated it.
Copy the lines of YAML that stand between the comment and the first entry as well, because `assemble.py` adds only the entries:
`format:` in `edition.txt`, `- by:` down to `set:` in `curated.txt`, and `translation:` and `aligned_by:` in `sense.txt`. Without
them the draft still reports no failures, and `weft check` stops with an error.
Then:

    uv run python tools/chaucer/assemble.py --dir DIR
    uv run weft draft chaucer-reeves-tale
    uv run weft check chaucer-reeves-tale
    uv run weft build chaucer-reeves-tale

The draft must report no failures. Draft the other Chaucer works again as well: `git status` should show no change in them.

## 8. A check by someone else

    uv run python tools/chaucer/sample.py --dir DIR --kind words --n 40

prints a random sample; `notes`, `align` and `sound` are the other kinds. Give it to someone who did not do the work. When two
errors are of one kind, look for that kind in the whole tale and mend all of it, not only the lines in the sample. Keep the
counts, and say in the changelog what was checked and what was not.

What remains is the About text, a picture, a test, and the rows in `README.md` and `docs/languages.md`: steps 9 to 12 of
`docs/building.md`.
