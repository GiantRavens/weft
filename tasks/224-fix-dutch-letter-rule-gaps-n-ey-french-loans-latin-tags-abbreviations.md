---
id: 224
title: 'Fix Dutch letter-rule gaps: één, ey, French loans, Latin tags, abbreviations'
state: TODO
priority: 3
tags:
  - module
  - dutch
created_at: 2026-11-07T05:12:32.623825154-06:00
updated_at: 2026-11-07T05:32:39.855727851-06:00
---

# Fix Dutch letter-rule gaps: één, ey, French loans, Latin tags, abbreviations

## Problem

Graphemes() splits éé (één) and ey (Bey). REDUCED_CODA reduces full vowels in French and Latin loans (estimeert, gebanketteerd, deliberatie, generaal). Latin inside Dutch (ipso jure) has no language field. TRAIL_P strips the point of voorsz. but keeps it after a digit or degree sign (37., C°.). hert and herten need an override for the old [ɛ].

## Approach

Add the graphemes, limit reduction to native suffixes, add a lang field for foreign tokens, and widen the abbreviation and punctuation patterns.

## Acceptance

- [ ] één and Bey are read as one vowel by rule
- [ ] estimeert, gebanketteerd, deliberatie and generaal keep their full vowels without an IPA map
- [ ] a foreign-language token field sounds ipso jure as Latin
- [ ] voorsz. keeps its point, and 37. and C°. lose theirs
- [ ] each case has a test, and the matching overrides in plakkaat-1581, bredero, multatuli and wilhelmus are removed

## Notes

## Log

- 2026-11-07T11:12:32Z: Created task
