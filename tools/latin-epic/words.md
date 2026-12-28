# Annotating a batch of Latin hexameters

A batch is about 54 lines, in one file, `spec/bNN.txt`. Under each line stands one row for each word:

    ## aen.1.1  Arma virumque cano, Troiae qui primus ab oris
    1 Arma | arma | arms | arma | n-p---na- |
    2 virumque | virum+que | and-man | vir | n-s---ma- |
    4 Troiae | trojjae | of-Troy | Troia | n-s---fg- | lemma was the inflected form

The six fields are the word, its vowel lengths, the gloss, the lemma, the tag, and the reason. Lengths, lemma and tag come
filled in as a proposal: the lemma and tag from the treebank, which students made and which has errors in perhaps one word in
eight, the lengths from a script. Every field is yours to confirm or correct. `ws/bNN.txt` is the worksheet to read
beside it: the tag spelled out, where the lengths came from, `!TAG` and `!LEMMA` where something is missing, and the
glosses the same form has in the library's Latin works (Ovid, Catullus, Sulpicia).

Read each sentence whole, as Latin, before you gloss a word of it. Settle its grammar first: which noun each adjective goes
with, what each case is doing, who the subject is. The meter helps: a final -a that scans long is an ablative.

    check_spec.py BOOK bNN       run it often; finish only when the last line says OK

## The gloss

What this word means here, in this form, in the order of the Latin: one English word, or a few joined by hyphens.
Lower case except names. American spelling (honor, harbor, plow, scepter).

- Show a case where English needs a word for it: genitive `of-Troy`, dative `to-`, `for-`, ablative `with-`, `by-`, `from-`,
  `in-`, `than-` by its sense. After a preposition the noun is bare (`ab` `oris` = `from` `shores`). A nominative or accusative is
  bare. In a phrase of noun and adjective in an oblique case put the word on the first of the two and leave the
  second bare (`alta mente` = `in-deep` `mind`), and on both when words stand between them (`magno ... murmure`
  = `with-great` ... `with-murmur`). A vocative is `O-queen` only when the Latin has no `o` before it.
- Add no article (`the`, `a`).
- A finite verb whose subject is not expressed in its clause carries the pronoun: `he-came`, `they-were-giving`, `I-sing`. So does a second verb
  joined to it: `he-lifted ... and-he-drank`.
  With a subject expressed it is bare: `came`. Show the tense: imperfect `was-holding-off` or plain past where that reads true,
  perfect `came` or `has-come`, pluperfect `had-heard`, future `will-`. The historic present stays present (`strikes`). Subjunctive by
  sense: `might-found`, `may-`, `let-`, `would-`, or the plain verb in an indirect question or after cum. Infinitive
  `to-found`; in indirect statement `to-be-led`. Imperative `tell`.
- Participles: present `resounding`, perfect passive `tossed`, deponent perfect `having-suffered` or `having-spoken`, future `about-to-come`.
- An enclitic comes first in the gloss: `-que` `and-man`, `-ve` `or-`; `-ne` leaves the word as it is, or `is-it-` where that helps.
- One word, one gloss, unless the sense differs: `et` and, both, even; `atque`, `ac` and; `sed` but; `at`, `ast` but; `nec`, `neque` nor,
  and-not, neither; `iam` now, already; `tum` then; `hic` (adv.) here; `hinc` from-here; `inde` from-there, then; `sic` so; `haud` not;
  `namque` for; `enim` for, indeed; `quoque` also; `ubi` when, where; `cum` when, with; `ut` as, when, so-that; `dum` while, until; `quippe` surely.
- Names in their usual English form, the same everywhere: Troy, Trojans (Troes, Teucri = `Teucrians`, Dardanidae = `Dardanians`,
  Aeneadae = `men-of-Aeneas`, Phryges = `Phrygians`), Greeks (Danai = `Danaans`, Achivi = `Achaeans`, Argivi = `Argives`, Graii = `Greeks`, Pelasgi =
  `Pelasgians`), Aeneas, Juno, Jupiter (every form of Iuppiter, Iovis), Venus, Cytherea, Saturnia = `daughter-of-Saturn`, Carthage, Tyrians, Phoenicians (Poeni),
  Libya, Lavinian, Latium, Alba, Rome, Sychaeus, Dido, Elissa, Achilles, Hector, Diomedes; a patronymic is `son-of-Tydeus`, `sons-of-Atreus`.
- `pius` is `devoted` and `pietas` `devotion` in this work; `deus`, `dea`, `divus` god, goddess (`divom` = `of-gods`); `numen` `divine-power`;
  `superi` `gods-above`; `fatum` `fate`; `imperium` `rule` or `empire`; `moenia` `walls`; `arx` `citadel`; `penates` `household-gods`.
- Never leave a gloss that is only grammar, a question mark, or two choices with a slash.

## The lemma

The headword of Lewis and Short, letters only, with u for the vowel and v for the consonant and i (never j): `iacio`, `voco`, `Iuno`, `vulgus`,
`vultus`, `equus`, even where the text prints volgus, voltus. Nominative singular for a noun; for an adjective the masculine; for a verb
the first person singular present, deponents in -or. A name, or an adjective made from one, takes a capital (`Tyrius`, `Troianus`). Participles go
under their verb (`iactatus` = `iacto`) unless Lewis and Short has them as an adjective or noun of their own and that is the sense here
(`altus`, `profugus`, `natus` son). `nec` is `nec`, `neque` `neque`, `ac` and `atque` `atque`, `ast` `at`; `se`, `sibi` `sui`; `me`, `mihi` `ego`; `mecum`
`ego`; `quis` who `quis`, `qui` who, which `qui`; `quicumque`, `quisquis`, `quisquam` as themselves; `olli` `ille`; `divom` `divus`.

## The tag

Nine letters, the Perseus Latin scheme. 1 part of speech: n noun, v verb and participle, a adjective, d adverb, c conjunction, r preposition,
p pronoun, m numeral that does not decline, i interjection, e exclamation (o). 2 person. 3 number s p. 4 tense p present, i imperfect, r perfect,
l pluperfect, f future, t future perfect. 5 mood i indicative, s subjunctive, n infinitive, m imperative, p participle, g gerund and gerundive, u supine.
6 voice a active, p passive (by form: a deponent is p, but its present and future participle a). 7 gender m f n. 8 case n g d a b (ablative) v l (locative). 9 c comparative, s superlative.

    v3sria--- venit    v--pna--- condere    v-srppmn- iactatus    v-sppamn- dolens    v-spgpnb- tuendo    a-s---fnc maior    d--------

- Pronouns and pronominal adjectives (hic, ille, ipse, is, qui, quis, idem, sui, ego, tu) are p; possessives (meus, tuus, suus, noster), omnis, unus, ullus,
  nullus, solus, totus, alius, alter, tantus, talis, tot (`a-p---..`), and the numerals that decline are a; septem, centum, tot with no noun are m.
- Give a pronoun the gender of the person or thing meant; ego, tu, nos and vos may leave the gender `-`.
- An adjective used as a noun keeps a unless Lewis and Short lists the noun (`superi`, `alii` a; `altum` the deep n; `natus` n).
- Gender follows the noun as Lewis and Short gives it, and an adjective or participle takes that of the noun it goes with.
- Do not change the treebank's reading for taste. Every change has a reason of a few words that a reviewer can check: `agrees with moles`, `ablative: scans long`.

## The vowel lengths

The whole form in lower case, with a macron on every long vowel, the ones the meter cannot test included.

- A diphthong (ae, au, oe) takes no mark. Two vowels that are not one take a mark if either is long (`āere` air, `aēnīs`, `trōes`).
- Long before ns and nf (`īnsignem`, `cōnfidere`, `mōns`), short before nt and nd (`montis`, `amantem`). Final -m, -t and -nt leave the vowel short, and so does final -r
  except in a few monosyllables. A vowel before another vowel is short, but `diēī`, `illīus` or `illius` as the verse wants, `fīō`, and the Greek names (`Aenēās`, `Cytherēa`).
- Endings: -ā ablative singular, imperative; -ae; -ārum, -ōrum; -īs dative and ablative plural, and accusative plural of i-stems (`nāvīs`); -ēs plural (Greek plurals short:
  `trōes`, `troas`, `phryges`); -ōs, -ās, -ūs plural and fourth declension genitive; -ī; -ō; -ū; adverbs in -ē and -ō. Short: `mihi`, `tibi`, `sibi`, `ubi`, `ibi` when the verse
  has them short, else `mihī`; `ego`, `modo`, `bene`, `quasi`, `nisi`. Verbs: -ās, -ēs, -īs (fourth conjugation), -ēre and -ērunt perfect, -ābat, -ēbat; -āmus.
- Stems from Lewis and Short (`lookup.py ls WORD` shows its marks). It marks a vowel in an open syllable; for one before two consonants (a hidden length)
  mark what is commonly agreed: `rēx`, `lūx`, `vōx`, `tēctum`, `rēctus`, `āctus`, `lāpsus`, `scrīptus`, `iūnctus`, `sānctus`, `ōrdō`, `āter`-`ātrum`, `mīlle`, `nūllus`, `ūllus`, `vīxit`, `dīxit`,
  `duxit` as `dūxit`, `trīstis`, `nōsco`, `crēscō`, `ūsque`, `ōrō`, `fōrma`, `fīrmus`, `ārdeō`, `Mārs` with its `Mārtis`, `sēstertius`; leave short what is not (`multus`, `terra`, `arma`, `magnus`, `passus`, `missus`, `fessus`).
- A perfect stem has its own length: `vēnit` came, `venit` comes; `fūgit`, `fugit`; `vīdit`, `cēpit`, `iēcit`, `mōvit`; `dedit`, `stetit` short.
- Letters: j for a consonant i inside a word (`conjunx`, `injūria`, `disjectus`, `adjuvat`); at the start of a word leave i (`iūnō`, `iam`). jj where one i
  between vowels makes the syllable before it heavy (`trojjae`, `ejjus`, `hujjus`, `cujjus`, `majjor`). `cuj` and `hujc`; `hocc` for hoc before a vowel when it scans heavy. v for u sounded w after s
  (`svādet`, `svāvis`, `dēsvēta` where the verse has three syllables). `urgvet`.
- + before an enclitic (`prīmā+que`, `tantae+ne`), not in words that merely end so (`atque`, `quoque`, `quisque`, `undique`, `namque`, `mēcum`).
- A tie, U+0361, joins two vowels the verse runs into one syllable, in names with eu (`te͡ucrī`, `e͡urus`, `īlione͡us`) and in synizesis (`aure͡is`, `oīle͡ī`).
- The checker scans each line with your lengths. Where a line will not scan cleanly, first look for your own error. Where the poet really takes a licence (an ending lengthened at the
  main pause, hiatus, a Greek ending), keep the natural lengths and write under the line `~ aen.1.16 hiatus after Samo at the pause`. Do not bend a length to please the meter.

## Settled after the first pass

These go before anything above.

- **Peoples.** A people's name that stands alone is a noun `n`, with the plural headword as lemma: `Teucri`, `Danai`, `Achivi`, `Argivi`, `Graii`, `Pelasgi`, `Poeni`, `Tyrii`, `Itali`,
  `Rutuli`, `Romani`, `Penates`; `Tros`, `Phryx`, `Dardanides`, `Aeneades` in the singular. Beside a noun it is an adjective `a` with the masculine singular: `Tyrius`, `Argivus`, `Troianus`, `Teucrus`.
- `nos`, `nobis`, `nostrum` (of us): lemma `nos`; `vos`, `vobis`: `vos`, as in the library's Ovid and Catullus.
- A supine is `v---u--b-` (`dictu`) or `v---u--a-`. summus, imus, plurimus, maximus, optimus carry `s` in the ninth place; their lemma is `superus`, `inferus`, `multus`, `magnus`, `bonus`.
- A new mark: a diaeresis, U+0308, says that a vowel begins a syllable of its own where the scanner would join it to the one before: `danaüm`, `simoëntis`, `trōïus`, `trōïa` (the adjective), `typhōïa`, `dēïopēa`.
  Troianus has the consonant: `trojjān-`.
- `hocc` is accepted, and `hicc` for *hic*, 'this man', where it is heavy before a vowel (2.554). A compound of *iacio* that is written with one i has its j in the lengths where the verse needs it: `objiciunt` (2.444). Write `suādet`, not `svādet`; the scanner knows the sw.
- Hidden lengths, the same in every batch: long in `flūctus`, `lūstrō`, `cīnxit`, `vīnctus`, `vīctus` (conquered; food), `dīlēctus`, `collēctus`, `lēctus`, `tēxī`, `vēxī`, `trāxī`, `flūxī`, `frūctus`, `lūctus`, `strūctus`, `īnstrūctus`, `ūnctus`,
  `cūnctus`, `ūndecimus`, `quīntus`, `rēgnum`, `pāscō`, `vāstus`, `ōstium`, `ōsculum`, `vēndō`, `nūntius`; short in `signum`, `iussus`, `cessit`, `mixtus`, `gessit`, `pressus`, `dictus`, `captus`, `factus`, `raptus`, `victor`, `victōria`.
- The prefixes ē-, prō-, intrō- and dē- keep their long vowel before two consonants, where the meter hides it: `ēgressus`, `ēgregius`, `prōspectus`, `intrōgressus`.
- **Participle or adjective.** Where Lewis and Short gives a participle a paragraph of its own (`P. a.`) and that is the sense in the line, take the adjective: `apertus` open, `aversus`
  turned away, `ardens`, `latens`, `quietus`, `notus`. The same for its own nouns: `dictum`, `ferina`, `hiberna`, `Saturnia`, `divus` a god. Its article often quotes the very line.
- An asking word beside its noun is `qui` (`quem finem`), and alone it is `quis`. The form `quis` is always `quis`.
