# Writing notes on the Aeneid for a general reader

A note helps a reader who knows no Latin or a little, and who has never read the poem, at the place where he or she would stop. It is
not a commentary. Fewer notes, all sourced, beat many. If a line is clear from the gloss and the translation, it needs no note.

## What a note is

One row in `notes/<your file>.txt`, three fields:

    1.16.3 samos | text | what it leans on

- The place: a word (`1.16.3`, book, line, word number in the line) or a whole line (`1.16`). Word numbers: `spec/bNN.txt`.
- A slug, lower case, one or two words with hyphens, that no other note on that line has.
- The text: 25 to 90 words, 110 at the most. Plain words, short whole sentences, calm. No dashes, no semicolons where a full stop will do,
  no emojis, no drama, no rhetorical questions, no "not X but Y" flourishes, no praise of the poet. American spelling. Say the
  point first. Latin words stand in the note as they stand in the text, with their meaning in single quotes, and no other mark: pietas, 'devotion'.
  Names as in the glosses. BC and AD after the year.
- What it leans on: the sources you opened for it, exact enough to find: `Servius on 1.2; Livy 1.1 (tr. Roberts)`. A place in this poem is
  written `1.378`, in another book `6.791` (say `book 6`), in Homer `Iliad 20.307`, `Odyssey 9.19`.

## Facts

- Every fact from outside the lines is looked up when you write it, in a source you opened: the files of `lookup.py files`, read with
  `lookup.py src FILE REGEX`, Lewis and Short (`lookup.py ls`), the poem itself (`lookup.py text`, `find`), the library's own works (`lookup.py lib`).
  Never write from memory. If you cannot find a source, leave the fact out, and tell your caller.
- Say what the source says, in your own words, and no more surely than it does. Where readers disagree, say so and give the readings; do not settle it.
  An ancient source reports a story: `Justin says`, not `it happened`.
- A summary of a later book of this poem: open the lines (`lookup.py text 6.791 6.807`) or Mackail's translation in the pinned file `texts/virgil-aeneid/sources/`.
- The scans of old books are machine read. If a word in one looks wrong, do not quote it.
- Quote no modern translation or commentary. A short quotation from a public-domain book is fine, with its name.
- A pointer to the library: `The Iliad in this library has the passage` only when `lookup.py lib` shows it: Iliad 1, 3, 6, 9, 16, 18, 21 to 24 and Odyssey 1, 9 to 12, 19 to 24 on 2026-12-28
  are built (look in `texts/homer-*/gen` for later ones), and the Res Gestae of Augustus, Ovid's Metamorphoses 1, Catullus.

## What needs a note

Who and where (a name a reader will not know), what a custom or a god's part is, a word that carries the poem (pietas, fatum, imperium, furor), a place
where the Latin does something the English hides (word order, a sound, an ambiguity), a half-line or a line with a strange rhythm, a line editors doubt, an
imitation of Homer that changes the meaning, and what a first reader gets wrong. Not every name: a list of ships' captains needs one note, not five.
