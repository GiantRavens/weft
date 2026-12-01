---
id: 196
title: Generate a Tengwar script row for the Elvish works, verified against Tolkien'...
state: TODO
priority: 3
tags:
  - tolkien
  - script
  - sound
created_at: 2026-10-30T07:46:11.974337289-05:00
updated_at: 2026-11-29T20:51:24.177894399-06:00
started_at: 2026-10-30T08:02:26.745611023-05:00
---

# Generate a Tengwar script row for the Elvish works, verified against Tolkien's own Tengwar

## Problem

The Elvish pages show only Tolkien's Latin-letter spelling. Weft has a per-word script row (runes, cuneiform) but no Tengwar. A Tengwar row that disagreed with Tolkien's own hand would present Weft's transcription as his, so it has to be checked against his. Ground truth: The Road Goes Ever On, 3rd edition, page 65 (PDF page 81), Tolkien's Tengwar of the whole of Namárië in the Quenya mode. No full Sindarin Tengwar of the Elbereth hymn was identified in the book. Font: Alcarin Tengwar (Toshi Omagari, SIL OFL 1.1), on the Free Tengwar mapping.

## Approach

elvish.py gains a tengwar() per language. Quenya follows the classical mode of Appendix E: tehta on the preceding consonant, short carrier otherwise, long carrier for long vowels, yanta and úre for i- and u-diphthongs, rómen before vowels and óre elsewhere, the calma series for k, quessë for qu, two dots below for y after a consonant, and a doubling bar or essë for long consonants. Sindarin follows Appendix E's general usage and is marked approximate. The font ships in site/fonts with its OFL.

## Acceptance

- [ ] every word of Namárië's Tengwar row matches Tolkien's page 65 letter by letter, in a test that lists each word's code points as read off the manuscript by a person
- [ ] the Sindarin row is labelled as Weft's transcription, not Tolkien's
- [ ] the pages still work from file:// and print

## Notes

- 2026-10-30T13:02:26Z: 2026-10-30: built. elvish.py tengwar(): Quenya classical mode from App. E and Björkman's account of DTS 20 (= RGEO p. 65), Sindarin general use; token field 'script' (+ edition override 'tengwar:'), LAYERS src, key entries; Alcarin Tengwar woff2 + OFL in site/fonts (unicode-range PUA). Read off p. 65 so far and pinned in test_elvish_tengwar: laurië lantar súrinen yéni únótimë ve rámar aldaron yuldar avánier; one rule found and applied from the page: long é is a doubled accent, not the long carrier. Remaining acceptance: the other words read against the page by a person; private/tolkien-namarie/review/tengwar-review.html shows the page above and Weft's row per word, numbered line.word. Known departure (Björkman): caita, a-mark on calma. Stays open until that reading is done.
- 2026-11-30T02:51:24Z: Triage 2026-11-29: back to TODO. Waiting on a person (captain) to read the remaining words against RGEO p. 65 via private/tolkien-namarie/review/tengwar-review.html.

## Log

- 2026-10-30T12:46:11Z: Created task
- 2026-10-30T13:02:26Z: State changed from TODO to BEGUN
- 2026-11-30T02:51:24Z: State changed from BEGUN to TODO
