---
id: 229
title: Add a draft sensor for per-token ipa overrides that equal the rule output
state: TODO
priority: 2
tags:
  - pipeline
  - sensor
  - shift-left
created_at: 2026-11-07T05:12:32.83753949-06:00
updated_at: 2026-11-07T05:32:40.199675261-06:00
---

# Add a draft sensor for per-token ipa overrides that equal the rule output

## Problem

The module fixes of 2026-11-06 made many edition overrides redundant. They include the clitics me, ge, je, we, den, 's, d' and 'k; the ü vowel; the Afrikaans 't, 'k and d'; and weergalm. Examples: Vondel luc.6.3.3, luc.7.1.3, luc.2.1.6; Bredero 'k, me, je, ge, den; 14 elided tokens in Celliers. A redundant override hides any later rule change.

## Approach

Draft computes each overridden token by rule as well and reports the class ipa-override-redundant with samples. Then remove the hits.

## Acceptance

- [ ] weft draft reports ipa-override-redundant, with samples, when an override equals the rule output
- [ ] every Dutch-family work drafts with zero hits after the cleanup
- [ ] a test covers the sensor

## Notes

## Log

- 2026-11-07T11:12:32Z: Created task
