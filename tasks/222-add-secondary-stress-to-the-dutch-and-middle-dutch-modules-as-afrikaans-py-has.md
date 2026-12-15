---
id: 222
title: Add secondary stress to the Dutch and Middle Dutch modules, as afrikaans.py has
state: TODO
priority: 2
tags:
  - module
  - dutch
  - middle-dutch
  - phonology
created_at: 2026-11-07T05:12:32.569358876-06:00
updated_at: 2026-11-07T05:32:39.69435151-06:00
---

# Add secondary stress to the Dutch and Middle Dutch modules, as afrikaans.py has

## Problem

Unstressed e and o are reduced in the second element of a compound. Examples: wederkeren, Almogentheden, aengesteegen, hemelklooten (Vondel), ulevellen, deviezen, zevenendertig (Multatuli), staer-blent (Reynaert). The builders worked around it with lexicon IPA maps and about ten per-token overrides.

## Approach

Honour a secondary-stress mark in lex_entry and keep the full vowel in that syllable, as afrikaans.py now does. Then convert the IPA maps to marked entries.

## Acceptance

- [ ] wederkeren, Almogentheden, ulevellen, deviezen and staer-blent come out with full vowels from marked lexicon entries alone
- [ ] the per-token overrides for those words are removed from vondel-lucifer, wilhelmus, multatuli-max-havelaar and reynaerde
- [ ] test_dutch_family.py asserts three secondary-stress cases

## Notes

## Log

- 2026-11-07T11:12:32Z: Created task
