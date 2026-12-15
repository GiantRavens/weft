---
id: 223
title: Model apocope and elision across words in Dutch verse
state: TODO
priority: 3
tags:
  - module
  - dutch
  - metre
created_at: 2026-11-07T05:12:32.594405412-06:00
updated_at: 2026-11-07T05:32:39.762287422-06:00
---

# Model apocope and elision across words in Dutch verse

## Problem

Apocopes (naem', mann', t'zamen) and elisions across words (heene op, offere u) in Vondel carry per-token ipa. The Wilhelmus t'aller needed an override because a consonant-only clitic is said apart from its host.

## Approach

Join a vowelless clitic to the next word in phonemize. Add a phrase-level elision mark for verse, on the model of the Greek phrase layer.

## Acceptance

- [ ] t'aller is sounded ˈtɑ.lər by rule, with no override
- [ ] the Vondel apocope overrides (naem', mann', t'zamen) are removed
- [ ] the elision mark is documented in docs/languages.md

## Notes

## Log

- 2026-11-07T11:12:32Z: Created task
