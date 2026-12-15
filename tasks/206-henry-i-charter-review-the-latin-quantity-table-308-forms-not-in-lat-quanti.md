---
id: 206
title: 'Henry I charter: review the Latin quantity table (308 forms not in lat_quanti...'
state: TODO
priority: 3
tags:
  - latin
  - quantities
  - henry-i
created_at: 2026-10-31T07:16:30.571500841-05:00
updated_at: 2026-11-07T06:15:39.733924217-06:00
---

# Henry I charter: review the Latin quantity table (308 forms not in lat_quantities.yaml; 477 of 688 tokens unmarked)

## Problem

The Henry I charter's Latin has 308 forms not in lat_quantities.yaml, and 477 of its 688 tokens are unmarked for vowel length. weft quantities henry-i-charter proposes 80 stem quantities from Lewis and Short (gen/quantities-proposed.yaml); 228 forms have no marked headword.

## Approach

Follow 'A Latin quantity table' in docs/building.md: check each proposal, add the ending lengths, write pipeline/weft/data/lat_quantities_henry-i-charter.yaml, and list it in the manifest's quantities after lat_quantities.yaml, as saer-de-quincy-charters does.

## Acceptance

- [ ] weft draft henry-i-charter reports quantity-unknown on fewer than 5 percent of tokens
- [ ] weft check henry-i-charter passes

## Notes

## Log

- 2026-10-31T12:16:30Z: Created task
