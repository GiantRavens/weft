---
id: 205
title: 'Culhwch ac Olwen opening (Arthurian prose, c. 1100): find a verifiable Welsh ...'
state: TODO
priority: 3
tags:
  - later
  - welsh
  - arthur
created_at: 2026-10-31T06:56:38.612066074-05:00
updated_at: 2026-11-07T06:15:39.681448428-06:00
---

# Culhwch ac Olwen opening (Arthurian prose, c. 1100): find a verifiable Welsh text

## Problem

No verifiable Welsh text of the Culhwch ac Olwen opening is pinned. The Rhys and Evans 1887 diplomatic text of the Red Book (archive.org textofmabinogion00evanuoft) has r rotunda, long s and ỽ, which the OCR mangles (z for r, f for s, broken words). Welsh Wikisource 'Kulhwch ac Olwen' names no source edition and differs from Rhys (a geffyt against ageffynt), probably following the White Book.

## Approach

Pin J. G. Evans, The White Book Mabinogion (1907), or hand-transcribe the opening from the Rhys page images and declare verify_fold and verify_wildcard for ꝛ, ſ and ỽ, as preiddeu-annwn does. Guest's translation is Project Gutenberg 5160 (KILHWCH AND OLWEN, near line 3948). The welsh.py module exists.

## Acceptance

- [ ] weft check culhwch passes
- [ ] every line is verified against a pinned source
- [ ] the Guest spans are verbatim

## Notes

## Log

- 2026-10-31T11:56:38Z: Created task
