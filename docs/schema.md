# Data schema v0 (frozen 2026-09-29)

All files are YAML. IDs are CTS-style short forms: `od.1.1` is Odyssey book 1 line 1,
`od.1.1.5` its fifth word. The manifest's `urn` and `prefix` map short forms to full CTS URNs.

A work lives in `texts/<work>/`:

| Path                 | Written by        | Holds                                                    |
|----------------------|-------------------|----------------------------------------------------------|
| `manifest.yaml`      | human             | what, from where, hashes, licenses, schemes, predicted gaps |
| `sources/`           | `acquire` (later) | raw fetched files, never edited                           |
| `gen/bookNN.yaml`    | `weft draft`      | text, lemma, morph, sound. Regenerable. Never hand-edited |
| `gen/bookNN.run.yaml`| `weft draft`      | run telemetry: counts, failure classes, shift-left flags  |
| `curated/bookNN.yaml`| humans            | overlay changesets; win over gen on conflict              |
| `sense/<tr>.yaml`    | align (hand in phase 0) | one file per translation, spans keyed to line IDs  |
| `notes/bookNN.yaml`  | harvest + humans  | notes attached to token or line IDs                       |
| `about.yaml`         | `weft about`      | what the work is: Wikipedia lead and Wikidata subjects. Regenerable |

`private/<work>/` mirrors this layout for licensed material, with its own `manifest.yaml`
listing private translations. Only `weft build --private` reads it.

## Provenance encoding (decision)

Provenance is data, not comments, so tools can read it.

1. **File-level defaults.** `gen` files open with a `layers` map giving the default `src` for
   each field: `lemma: {src: agdt-2.1}`.
2. **Per-token exceptions.** A token carries `prov: {field: "src string"}` only where it differs
   from the default, e.g. a sound layer that used the quantity table.
3. **Human changes carry their changeset.** The build stamps every curated field with
   `curated: {field: {by, date, status}}`, so the page can show who changed what.
4. **Judgment carries confidence.** When a generated step makes a judgment call (the future gloss
   step), it writes `conf: {field: 0.0-1.0}` beside the value. Below the review threshold the item
   goes to the review queue.

## gen/bookNN.yaml

```yaml
work: homer-odyssey
pipeline: {weft: 0.1.0, greek: '0.1'}
layers:
  text: {src: perseus-grc2}
  lemma: {src: agdt-2.1}
  morph: {src: agdt-2.1}
  sound: {src: weft.greek 0.1}
lines:
- id: od.1.1
  cite: urn:cts:greekLit:tlg0012.tlg002.perseus-grc2:1.1
  text: ἄνδρα μοι ἔννεπε, μοῦσα, πολύτροπον, ὃς μάλα πολλὰ
  tokens:
  - id: od.1.1.5
    surface: πολύτροπον
    punct: ','                 # trailing punctuation, kept apart from the word
    lemma: πολύτροπος
    morph: a-s---ma-           # AGDT 9-position tag; the build adds readable morph_text
    tb: 2185541/7              # treebank sentence/word
    sound:
      restored: {ipa: po.lý.tro.pon, respell: po-LÜ-tro-pon}
      erasmian: {ipa: po.ˈly.tro.pon, respell: po-LÜ-tro-pon}
    prov: {sound: weft.greek 0.1 + quantity table}   # only when it differs from layers
  phrase:                      # Greek: the line spoken whole (layer src: weft.greek connected speech)
    restored: {ipa: "án.dra‿moj én.ne.pe, ...", respell: "AN-dra‿moy˘ EN-ne-pe, ..."}
    erasmian: {ipa: "ˈan.dra‿moi ˈen.ne.pe, ...", respell: "AN-dra‿moy EN-ne-pe, ..."}
```

`phrase` joins with ‿ the words sounded as one (an elided word and the next, a clitic and its host) and,
in the first scheme of a hexameter, reads short the final long vowels the scan shortens (correption),
marked ˘ in the respelling. It is built from the tokens' sound in the same draft, so a curated change
to a token's sound does not reach it until the work is drafted again.

## curated/bookNN.yaml

A list of changesets. Each is one person's one act of judgment, so it maps onto one pull request.

```yaml
- by: A. Scholar
  date: 2026-10-02
  why: keep the etymology visible; the smooth reading belongs in sense
  status: reviewed           # draft | reviewed
  set:
    od.1.1.5: {gloss: much-turned}
    od.1.1: {metre: "—◡◡|—◡◡|—◡◡|—◡◡|—◡◡|—×"}
```

Keys under `set` are line or token IDs. Later changesets win over earlier ones.
**Quote any value YAML 1.1 would read as a boolean**: `on`, `off`, `yes`, `no`. `weft check`
flags the class as `gloss-not-string`.

## sense/<translation>.yaml

```yaml
translation: butler1900      # must match an id in the manifest's translations
aligned_by: hand, phase 0
spans:
  - lines: [od.1.1, od.1.2]  # first and last line covered, inclusive
    text: "Tell me, O Muse, of that ingenious hero ..."
```

Spans must not overlap and should cover every line. `weft check` reports `sense-overlap` and
`sense-gap`. The page shows a span after the last line it covers.

## Translations: partial and editorial

A translation entry may carry `partial: "<reason>"` when it covers only some lines (Stephens
predates the Kylver find), and `kind: editorial` when the text is Weft's own translation rather
than a published one. The page labels editorial translations "editorial, draft" with a dashed rule.

## Section images

A section in a Weft edition file may carry `figure: {file, caption, alt, credit, license, source}`,
with `file` a path from the repository root (for example `art/works/<work>/scene-57.jpg`). The build
embeds it, so the page stays one file, and shows it under the section heading. Use it for an image that
belongs to that passage only: a tapestry scene, a manuscript page, an inscription. Images must be
public domain or openly licensed, like every other source.

## The date in the library

`written: {year, display, label}` in the manifest. `year` sorts the library and places the work in an
age (negative for BC). `display` is the short date shown in bold in the library's left column, above
the language: a single year ("1517"), a range ("1755–1750 BC"), or an approximate date ("c. 2350 BC",
"4th–3rd c. BC"). Without it the column shows the year. `label` is the longer sentence under the
title. A work can override the language name shown there with `lang_name`.

## About the work: wikipedia and about.yaml

`wikipedia: {title, match, lang}` in the manifest names the Wikipedia article that describes the work.
`match` is one of `work` (the article is on this text, or on the work an excerpt comes from), `author`,
`parent` (a collection or book containing the text) or `none`; `lang` defaults to `en`. A human names
the article; `weft about` never guesses one. The page and search label an `author` or `parent` article
as such, so an article on Enheduanna is never presented as an article on the Temple Hymns.

`weft about <work>` writes `about.yaml`:

```yaml
work: inter-caetera-1493
src: weft.about 0.1
fetched: '2026-10-09'
match: work
wikipedia:                  # quoted verbatim, CC BY-SA 4.0 (the license of texts/), pinned by revision
  title: Inter caetera
  lang: en
  revision: 1367216393
  url: https://en.wikipedia.org/w/index.php?title=Inter_caetera&oldid=1367216393
  license: CC BY-SA 4.0
  attribution: From the Wikipedia article “Inter caetera” (en.wikipedia.org, revision 1367216393), CC BY-SA 4.0
  lead: Inter caetera ('Among other [works]') was a papal bull issued by Pope Alexander VI ...
wikidata:                   # CC0; English labels, ids kept so a missing label is never invented
  id: Q1134342
  revision: 2489002486
  license: CC0
  description: papal bull by Alexander VI (4 May 1493) ...
  instance_of: [{id: Q189867, label: papal bull}]
  main_subject: [{id: Q127834, label: New World}]
```

The lead is the article's first paragraph, with the second when the first is under 200 characters.
Unlike `sources/`, the file is committed: the build reads only what is committed, and the text is
under the same license as `texts/`. It is regenerable, so it is never edited by hand; correct the
manifest and rerun. `weft check` fails a bad `wikipedia` field or an incomplete or stale record, and
warns where the field is missing, the record not yet fetched, or `match: none` leaves the about to
be written by hand.

### When no article fits: curated/about.yaml

A work with `match: none` gets its about by hand, in `curated/about.yaml`, marked draft until a
reviewer lifts it. The same file on a work that has an article is an overlay: its subjects are added
to the Wikidata ones and its summary replaces the Wikipedia lead.

```yaml
by: A. Scholar
date: 2026-10-09
status: draft                # draft | reviewed
leans_on: "what the summary rests on: the text, a preface, the notes on the page"
summary: "Weft's own words: what the work is, scoped to what the text and its sources say"
subjects: [fable, animal tale, folk tale]
```

`weft check` fails a curated about that lacks `by`, `date`, `status`, `summary` or `subjects`, and
warns while a `match: none` work has none. `weft.about.load` merges the fetched and the curated record
into the one that search reads.

## Search: search-index.js

`weft build all` ends by writing `search-index.js` and `search.html` beside the pages (`weft index`
writes them alone). The index is a script (`window.WEFT_INDEX = {...}`), not JSON, so the search page
works from `file://`. It is built from the same assembled data as the pages, so the public index holds
only what the public pages show: no private work, no `kind: reference` translation. A private build
indexes into `private/build`. Per work it holds the about record, each line's text with every token's
surface, lemma and gloss, the translation spans and the notes. Token IDs are not stored: a token's ID is
its line's ID and its position from 1.

A public index also records the EPUB books found in `epub/` beside the pages: `e` on a work (`[href, version]`)
and `c` at the top, one entry per collection (title, `e`, member titles). A work with a book matches the
query words epub and ebook, so run `weft epub` before `weft build all`, as the deploy does.

The matching is in `site/search.js`, shared by the page and the tests. Text and query are folded the
same way (accents and marks dropped, ß ss, þ th, ð d), words match whole with a plural -s or -es, and
Chinese and Japanese match within the text. A link to a line or a word, `work.html#od.1.1.5`, opens
the page scrolled to it with the line marked.

## The kind of a work

`kind` in the manifest places the work in one of seven groups on the library page, under "By kind":
`epic-and-myth` (narrative verse and prose, and the Norse poems with Snorri), `scripture`, shown as "Sacred texts" (scripture,
hymn, creed), `philosophy` (thought, including the Daodejing, the Yijing and Sunzi), `poetry`, shown as "Poetry,
literature and music" (lyric, song and the opera libretti), `law`, shown as "Law and politics" (codes,
charters, bulls, declarations and manifestos),
`correspondence` (letters, chronicles, travel accounts and inscriptions) and `science`. One value per
work; `weft check` refuses a manifest without one. A translation record's `kind: reference` or
`kind: editorial` is a different field and unrelated.

## The extent of a work

`extent: {is, of}` in the manifest says how much of the work the page holds, and the page and the
library card show it as a pill. `is` takes one of three values. `whole`: the work, as the edition
defines it, is all here (Völuspá, the 95 Theses, the Zhouyi core text without the Ten Wings).
`section`: a self-contained unit of a larger work (a canto, a chapter, a hymn, a sonnet from a
collection, a number from an opera). `excerpt`: an opening or a selection that is not a unit of the
work (Iliad 1.1 to 52, the Cherokee preamble and Article I). `of` is the denominator in words, shown
when the pointer rests on the pill: "canto 1 of the Inferno's 34", "lines 1 to 10 of 444". When more
of a work lands, its extent changes with it; the field is a reading of the current build, not a plan.
`weft check` refuses a manifest without a valid extent. Gloss coverage is not part of it: every
built line is glossed, so the only variable is how much of the work is built.

## A long work on several pages: pages

A work of many books is built as one page per book, or per group of sections, when the manifest lists
them (pin 282). Each entry is a label and the first and last section of a run, section ids as the
edition gives them; the runs must cover every section once and in order.

```yaml
pages:
- {label: "Book 1", first: '1.1', last: '1.17'}
- {label: "Book 2", first: '2.1', last: '2.17'}
```

The first page keeps the work's address (`marcus-meditations.html`); the others are numbered from 2
(`marcus-meditations-2.html`). Every page carries the list of pages and of all the work's sections, so
the bar of pages above and below the text, the section navigator and the byline speak for the whole
work. A work that is published book by book, out of order, gives each page after the first a `number`
(`{label: "Book 6", first: '6', last: '6', number: 6}` is `homer-iliad-6.html`), so that a book added
later moves no address; two pages with one address are reported. A link to a line or a word on another page (`marcus-meditations.html#med.5.3.1`, made before the
work was divided) goes on to the page that holds it, and the search index records each section's page,
so a hit links there directly. A page shows the translation spans that begin on it and the notes
attached to it; `weft check` reports a span that runs from one page onto the next (`sense-crosses-page`)
and a list that skips, repeats or reorders sections (`pages`). Line and token ids do not change.

A poem in books drafted from a treebank (the Iliad) names its books in the manifest: the first under
`pilot: {book, first, last}` and each further one under `also: [{book, first, last}]`. `weft draft <work>`
drafts them all into `gen/bookNN.yaml`; `weft draft <work> --book N` drafts one. With `pages`, each
book is a section named by its number (`{label: "Book 6", first: '6', last: '6'}`), read from the line
id, so `gen/` carries no section field. Each book has its own files beside book 1's:
`curated/bookNN.yaml`, `notes/bookNN.yaml`, and one sense file per translation,
`sense/<translation>-bookNN.yaml` with the same `translation:` id. The build reads a translation's
files as one alignment in the order of the text.

## Translations still in copyright: kind: reference

A translation that is still in copyright can be cited without being reproduced. In the manifest,
give it `kind: reference` with `translator`, `year`, `title`, `publisher` and an optional `note`, and
no file or url. The page shows a notice naming it; the gloss row carries the meaning. If you own the
translation, put it in `private/<work>/` under the same id: `weft build --private` then shows it inline
and drops the notice.

```yaml
translations:
  - id: harris1974
    kind: reference
    translator: Victor Harris
    year: 1974
    title: A Book of Five Rings
    publisher: Overlook Press
```

## Stewardship: texts of living communities

A work in the language of a living Indigenous community carries a `stewardship` block in its manifest.
The language module marks the strand with `INDIGENOUS = True`, and `weft check` then refuses a manifest
without the block. A work in any other language may carry the block too, and is held to the same rules.
The doctrine behind it is in [About Weft](about.md#texts-of-living-communities).

```yaml
stewardship:
  community: Cherokee Nation, Eastern Band of Cherokee Indians, United Keetoowah Band
  content: secular                # secular | ceremonial
  transcription:
    by: Weft (Skip Levens)
    relation: outsider            # community | outsider | mixed
    method: read by hand and by Tesseract OCR, the two readings collated against the scan
  translations:
    original1828: {relation: mixed}
  position:
    none_found: searched the Cherokee Nation language department and EBCI Kituwah sites, 2026-10-13
    # or: source: <url>, summary: <the community's stated position, in a short quotation or paraphrase>
```

Every translation in the manifest needs a `relation` here. `position` is either a `source` with a
`summary` or `none_found`, which names what was searched and when. `content: ceremonial` needs
`consent: {source, summary}`, the community's recorded consent; without it the check fails. The page
shows the block in a notice above the text.

## Audio: audio/recordings.yaml

The audio layer records who read a work aloud, how, and on what terms. Each record is one reading by one
person. Two kinds are kept apart. A `scheme` reading follows one of the work's pronunciation schemes and
names it. A `speaker` reading is a fluent speaker's own reading in a named dialect: a modern witness to
the language, not a reconstruction of how the text sounded when it was written, so it names a dialect
and never a scheme. The page labels the two differently.

```yaml
recordings:
- id: chcon-speaker-1
  kind: speaker                   # speaker | scheme
  dialect: Oklahoma               # speaker: required; scheme: absent
  # scheme: c1828                 # scheme: required, one of the work's schemes; speaker: absent
  reader: {credit: "Name as the reader asks", anonymous: false}
  license: rights-retained        # CC BY-SA 4.0 | CC0 | rights-retained
  conditions: [no-ai-training, display-by-permission]
  consent: {date: 2026-10-20, sheet: docs/speakers.md}    # speaker: required
  files: {chcon.pre.1: private/texts/cherokee-constitution-1827/audio/chcon.pre.1.webm}
  # withdrawn: true               # files removed; the record stays as a note that the reading was withdrawn
```

`files` maps a line or token id to a file or a URL; a token id is a single word said in isolation.
`rights-retained` means the reader keeps every right and Weft displays the reading by the reader's
permission only, so it requires the condition `display-by-permission`, and its files live under
`private/` or at a URL, never in `texts/`, which is public. Audio formats are gitignored for the same
reason. `no-ai-training` is required on every speaker's reading: Weft honors it in its own work and
states it beside the recording, though it cannot enforce it on others. A withdrawn reading keeps its
record and loses its files. `weft check` enforces each of these rules; it does not yet confirm that a
listed file exists. The terms a speaker is offered are in [For speakers](speakers.md).

## Verses set into a treebank edition, and passages inside a treebank citation

Two manifest fields handle a treebank whose units do not match the passage.

- `edition.verses: {file: verses.yaml}`, for an edition read from a treebank (`format: conllu`) that
  leaves out verse, as IcePaHC leaves out the stanzas of the sagas. The file names the source the verses
  are checked against (`verify_in`, a pinned file; a MediaWiki API envelope is unwrapped) and lists
  `verses: [{after: <sentence>, lines: [...]}]`. Each line becomes a line with the id
  `<sentence>v<k>`, placed after that sentence and marked `verse: true` (the page sets it off with a rule).
  A line may be `{text, say}`: `say` gives the normalized form the sound is read from, word for word,
  where the print's spelling would mislead it. Lemma, morphology and gloss of verse lines are
  hand-annotated in `curated/` (rule 3 exception), and a partial draft skips verses outside its range.
- `treebank.sentences: [first, last]`, for GLAUx: the first and last sentence ids of the passage, where a
  passage begins or ends inside one of GLAUx's `subdoc` citations (which follow the Perseus page
  divisions, not the printed page breaks).

## A speaker or a citation mark on a prose line

A plain line of a `weft-edition` file may be written `{text: "...", speaker: Meletus, ref: 24d}`. `text` is the
line, checked against the source like any other. `speaker` is the English name of the person who begins to speak
there, and the page sets it above the line, as it does in a play; it is given only where the speaker changes.
`ref` is the place in the work's standard citation that begins in the line (Stephanus 24d), and the page prints it
under the line number. Both are optional (plato-apology).

A line of verse inside prose is written `{v: "..."}` as plain text, or `{verse: true, tokens: [...]}` where its words need fields of
their own (paston-margery-brews). The page sets it in, with a rule beside it.

A line of tokens may carry a `ref` too, `{ref: "87", tokens: [...]}`: the line of the manuscript that begins in it. It is of use
where an edition is set out in verses that the manuscript does not mark. In an Egyptian work whose lines are verses,
`line_unit: verse` in the edition file changes the check on a line. Its words need not come from one line of the papyrus, but they
must follow one another in the TLA file with none skipped (`verse-not-continuous`) (man-weary-of-life).

## A long Latin poem in books

`texts/virgil-aeneid` adds these keys to those above. All are optional.

```yaml
edition:
  quotes: true                 # the file tags speeches and leaves out the marks: set double ones around each <q>
  dashes: apart                # a dash that stands between two words is a mark, not a joint
  show_deleted: true           # print the lines the editor brackets; several in a row share one pair of brackets
  corrections:                 # the file put right from the printed page: text of the line, text in print, printed page
    - {at: "1.40", file: "Argivum", print: "Argivom", page: 37}
treebank:
  format: ldt-stream
  differences: ...             # as above; `treebank` may hold several words, passed over with take: false
  parts:                       # a treebank in several files, each for a run of lines, matched to the text in order
    - {id: "7422", book: 1, first: 1, last: 222, file: sources/harrington-7422.tb.xml, url: ..., sha256: ...}
line_metres:                   # the lines that are not one whole hexameter
  "1.332": hexameter~          # the last vowel is elided before the next line
  "1.534": hexameter-part      # a line the poet left unfinished
```

A quantity table may hold a word's id as a key (`"aen.1.8.6": ...`): that word then has these lengths and not those of its form.
In a table a tie, U+0361, joins two vowels that
the verse runs into one syllable (`aure͡is`), and a diaeresis, U+0308, keeps two vowels apart (`danaüm`). A correction that matches nothing is
reported as `edition-correction-not-found`. A line outside every part of the treebank is counted in the run file as `lines_without_treebank`. Its
words take lemma and morph from curated/, and a word that has not both there is reported as `no-treebank-word`.

## Keyed treebanks

A corpus that names each word by an identifier (Oracc's word references, the TLA's token ids) is read as
`format: keyed`. Each edition token carries that identifier in the field `treebank.key` names, and the
language module reads the file the manifest names into a table of rows:

```yaml
treebank:
  id: oracc-epsd2-literary
  format: keyed
  key: ref                       # the edition token field that holds the corpus identifier
  file: sources/P346196.json     # the one place the file is named, relative to the work
```

The module supplies `load_treebank(path, spec) -> {identifier: {form, lemma, postag, ref, extra?,
lemma_missing?}}`; `extra` holds fields only that corpus has (Oracc's `oracc_morph`, `oracc_sense`), which
draft copies onto the token. Draft looks each token up, sets `lemma`, `morph` and `tb`, and reports under
the core names: `no-treebank-word` (no row for the identifier), `form-mismatch` (the edition's form is not
the corpus's), `treebank-lemma-missing` (a row the corpus left unlemmatized). The module's `token_fields`
receives the row as `tb_row` for anything else it needs from it (the TLA's sign codes). Design:
`docs/design/keyed-treebanks.md`.

## notes/bookNN.yaml

```yaml
- id: n.od.1.1.polytropos
  attach: od.1.1.5            # token or line ID
  kind: editorial             # quoted | editorial
  status: draft               # draft | reviewed (editorial notes start as draft)
  leans_on: LSJ s.v. πολύτροπος
  text: "..."
- id: n.od.1.1.butler-construe
  attach: od.1.1
  kind: quoted                # verbatim; `source` is required
  source: Samuel Butler, preface to The Odyssey (1900)
  text: "..."
- id: n.ic.1.columbus
  attach: ic.1.10
  kind: editorial
  see: [columbus-letter-1493]   # other works of the library; each becomes a link titled from its manifest
  text: "..."
```

`see` names works by their folder name. A name may be followed by `#` and the id of a line, quoted for YAML:
`see: ["homer-odyssey#od.9.106"]` becomes the link "Odyssey 9.106" to that line, on whichever page holds it. A public work's note may name only public works: a private
work, a name that is no work, or a line the work does not have, is not linked, and `weft check` reports it as `note-see-unknown`.

## Quoting modern scholarship in notes

Notes retell a scholar's argument in Weft's own words and name the source in `leans_on` (author,
title, year, and the line or page). Verbatim words from a work still in copyright are kept to a
short phrase, about fifteen words at most, used only where the wording itself matters (a
translator's rendering, a scholar's key judgment), set in quotation marks with the author named in
the sentence. No note quotes more than two such sources. Longer copyrighted material goes in
`private/` and is never published. Public-domain scholarship (Leaf, Monro, Jebb, Bellows's notes)
may be quoted at length as `kind: quoted`.

To measure the notes of a work against a commentary they draw on, give the commentary's text as a local
file: `weft notes-check <work> --against <file>`. It reports each editorial note that shares a run of six
words or more with the file (`note-shares-run`) or quotes fifteen words or more (`note-quote-too-long`), and
exits non-zero if any does. Run it against copyrighted commentary; a short shared run with a public-domain
source (a common phrase such as "in the tenth year of the") is not a breach.

## Conventions for the gloss layer

- One source word, one cell. English that needs several words is hyphenated: `of-many-turns`.
- Grammar rides in the English: `to-me` (dative), `of-Troy` (genitive), `O-Muse` (vocative),
  `he-sacked` (3rd singular aorist).
- Word order is preserved. The sense layer does the repairing.
- Compounds get their literal etymology, not a smooth reading.
- Split compounds (tmesis) gloss each piece where it stands and carry a note.

## Conventions for the sound layer

- IPA is canonical; respelling is a projection of it. Switching scheme changes both.
- Hyphenated syllables. Medial consonant clusters split before the last consonant, except
  stop plus liquid (muta cum liquida), which goes whole to the next syllable.
- Length is shown: doubled letters (aa, ee, üü) or a dedicated long symbol (ê, aw, ay, oo).
- CAPS marks the accented syllable. In `restored` that means raised pitch on acute and
  circumflex only; a grave is not raised. In `erasmian` every written accent is stress.
- Long alpha, iota and upsilon not marked in the orthography come from
  `pipeline/weft/data/grc_quantities.yaml`, each entry citing LSJ and the metrical foot.
- Each word is phonemized alone. Sandhi, elision across words and correption are not modeled.
- A pointed Hebrew or Aramaic text without cantillation (a prayer book) has no accent to read the stress
  from. Its `edition.yaml` declares it: `stress_default: 1` puts the stress on the final syllable, and a
  token's own `stress: 2` (syllables from the end) overrides it. An accent in the word, where there is one,
  wins. The manifest's `predicted_gaps` says the stress is supplied by rule.

## A play: edition.format tei-drama

```yaml
edition:
  format: tei-drama
  parts:                       # each runs to the line before the next
    - {id: prologue, first: 1, title: "Prologue (1–133): Athena, Odysseus, Ajax"}
  speakers: {Ἀθήνα: Athena}    # the edition's label: the name the page shows
  delivery:                    # optional: where the file's divisions give the wrong delivery for a run of lines
    - {first: 531, last: 581, as: spoken}
  metres:                      # optional: runs of spoken lines in the trochaic tetrameter, the rest being trimeters
    - {first: 155, last: 175, as: tetrameter}
    - {first: 736, last: 736, as: none}         # a spoken line that keeps to no measure as it is printed: no pattern
  speaker_once: true           # optional: name a speaker only where the voice changes
  show_supplied: true          # optional: print an editor's supplement (<add>) in angle brackets
  corrections:                 # optional: where the transcription departs from the page it was made from
    - {at: "125", file: "ἀντιπάλῳ", print: "ἀντιπάλου", page: 324}
  splits:                      # optional: where the file runs two printed lines together under one number
    - {at: "735", before: "ὦ θεοί.", as: "735a", page: 424}      # the words from `before` on become the line `as`
    - {at: "673", before: "χωροῖς ἂν εἴσω.", as: "674", next: "674a", page: 420}   # next: the number the file's own line 674 then takes
treebank:
  format: agdt-stream          # matched in order, not by line citation
  differences:                 # take: false when it is another word, which is then parsed by hand
    - {at: aj.645.1, treebank: δίων, take: false, why: "..."}
    - {at: ant.591.4, treebank: "", take: false, why: "..."}   # empty: the treebank has no word there
  extra:                       # optional: words the treebank has and the edition lacks, by the line they precede
    - {before: ant.1335, words: "μέλειν"}
metre: trimeter                # scans the spoken verses
```

A line in `gen/lines.yaml` then carries `stanza` and `stanza_title` (its part), `speaker` and
`speaker_printed` on the first line of each speech, `delivery` (`spoken`, `chanted` for anapaests, `lyric`
for sung verses), `bracketed: true` for a verse the editor brackets, and `gap: true` for a marked loss. The page names the
speaker above the speech and sets chanted and sung lines in from the margin. An unnamed speaker, a missing or
repeated line number and a part that begins at no line are reported by the draft, and so is a correction, a
delivery, a measure, a split or a treebank entry that matches nothing. The daggers an editor prints around corrupt words (†)
are kept as marks beside the word and take no part in its sound. A line that is only a marked loss is printed as `…`.
A word the edition divides between two lines of a song is given whole on the first of them.
A verse divided between speakers, into two parts or more (753, 753a, 753b, 753c), is scanned as one verse, and each part
carries its share of the pattern.

## Meter

A line-level string: `—` long, `◡` short, `×` anceps, `|` between feet. For Greek hexameter the
scanner in `greek.py` generates it into gen; the hand scansions in the curated overlay are its
regression test (62 lines, Odyssey 1.1-10 and Iliad 1.1-52). In an iambic trimeter the bars divide
metra, and × marks an anceps whose syllable the spelling leaves open, or the last. Other meters are generated by their
language modules or scanned by hand in `curated/`.
