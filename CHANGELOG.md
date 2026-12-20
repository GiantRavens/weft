# Changelog

This file records changes to Weft that a reader of the library would notice,
newest first. Weft has no version numbers. The library at
[weftlibrary.org](https://weftlibrary.org/) is rebuilt whenever a change is
published, so each entry here carries the date it went live. The full history
of every change is in the git log; this file explains the ones that matter to
someone reading or studying the texts.

## Unreleased

### The whole of Odyssey book 1, Metamorphoses book 1 and Gylfaginning

Three works that held only a short opening now hold a complete unit. The
Odyssey page gives all 444 lines of book 1, from the proem to Telemachus
lying awake at the end of the first day. The Metamorphoses page gives all 779
lines of book 1, from the creation through the flood, Daphne and Io. The
Gylfaginning page gives Snorri's whole text, 54 chapters and about 17,600
words, with the verse he quotes from Völuspá, Grímnismál and the other poems.
Every word has its sound, its dictionary form, its grammar and a literal
English gloss, and every line or passage has two public-domain translations
aligned to it: Butler (1900) and Butcher and Lang (1879) for Homer, Golding
(1567) and More (1922) for Ovid, Brodeur (1916) and Anderson (1880) for Snorri.

The grammar comes from different places in each work, and the pages say so.
For Homer it starts from the Ancient Greek Dependency Treebank; about one word
in ten was corrected by hand. For Ovid the Latin treebank covers only parts of
book 1, so about 1,000 words were parsed by hand against Lewis and Short, and
the rest corrected where the treebank was wrong. Old Norse has no treebank:
every word of Gylfaginning was parsed by hand against Zoëga's dictionary. For
each work an independent reading of a random sample found few errors (one or
two in a hundred), and those it found are fixed. Everything is marked as a
draft until a reader of the language has reviewed it.

Ovid's lines now carry a meter row, as Homer's do. A new scanner for the Latin
hexameter fits all 779 lines, using a new table of vowel lengths for every word
of book 1 taken from Lewis and Short. Eleven lines scanned by hand agree with
it. About 80 new reader's notes cover names, customs and places
where Snorri's quotation differs from the poem as the library prints it.

## The library so far, December 5, 2026

Weft is a library of interlinear editions of classical texts. An interlinear
edition sets each line of a text in its original language and places help
beneath every word. In Weft that help is a row showing how the word most
likely sounded when the text was written, and a row giving a literal English
gloss, which is a word-for-word rendering kept in the original word order.
Published translations follow each line or group of lines, each with its
translator and year.

This entry summarizes the first ten weeks of work, from the first build on
September 29, 2026 to the start of this changelog. Later entries will each
describe a single change.

### What the library holds

The library holds 97 works in 30 languages, counted from the published
catalog on December 5, 2026. It opened on September 29, 2026 with eight
works. The earliest text is the Pyramid Texts of Unas, from about 2350 BC,
and the latest is the General Act of the Berlin Conference of 1885. Most
works are represented by a passage and not by the whole text, and each page
says how much of the work it covers.

The collection grew in groups. The runic inscriptions of Kylver, Gallehus and
Rök and two chapters of Magna Carta arrived on the first day. The Völuspá,
Marcus Aurelius, Aristotle and the first Sanskrit text followed on
September 30. The complete Hávamál was finished on October 5. Texts of the
French Revolution, the Communist Manifesto, the Nicene Creed and passages
from Italian and German opera were added between October 2 and October 4.
More Norse poems and sagas came through October, and the first Old Irish and
Welsh texts were published on October 31.

Two additions carry a caution. The Cherokee language module and the Cherokee
Constitution of 1827, added on October 13 and October 16, are provisional.
Their glosses are held as drafts until a fluent Cherokee speaker has reviewed
them, and the notes on the work say so.

### Reading and finding

The library page gained an index by language on October 2, and categories
for browsing by kind of text on October 8. Figures on a page open in a larger
view when selected.

Long works became easier to move through on October 16. A table of contents
lets you jump to a stanza, chapter or section, and the page shows where you
are in the work. A side rail for navigation was tried the same day and
removed because it proved awkward to use.

Pages were adjusted for iPhone and other small screens on October 8 and
October 9, mainly so that the type for each script displays correctly.

Mathematical notation is supported as of October 4, which made it possible to
add Einstein's 1905 paper on mass and energy with its equations intact.

### How to try it

Open [weftlibrary.org](https://weftlibrary.org/) and choose any work. Select
a word to see its dictionary form, its grammar, its sound and where each of
those came from. The settings panel, called the Loom, turns rows on and off
and can hide the gloss and translations so that you read the original first.
[About Weft](docs/about.md) explains each part of a page.
