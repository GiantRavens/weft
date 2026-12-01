---
id: 200
title: Record Tolkien's foot divisions for Namárië from The Road Goes Ever On p. 76 ...
state: TODO
priority: 4
tags:
  - tolkien
  - metre
created_at: 2026-10-30T09:03:29.018072577-05:00
updated_at: 2026-11-29T20:51:24.194908201-06:00
started_at: 2026-10-30T09:15:59.752792819-05:00
---

# Record Tolkien's foot divisions for Namárië from The Road Goes Ever On p. 76 as the line metre

## Problem

Tolkien's handwritten Namárië divides every line into iambic feet with thin hairlines (line 5: Àndú|ne pél|la Vár|do tél|lumàr), matching his note that the metre is iambic in lines of 5 or 6 feet (The Road Goes Ever On, page 68). The page showed no metre row.

## Approach

Read each hairline at 600 dpi and record a curated line field 'metre', status draft; the existing metre row splits on |.

## Acceptance

- [x] lines 1, 2, 3, 5, 6 and 7 are recorded in full, and parts of 4, 8, 9, 11, 13, 15 and 17, pinned in test_namarie_feet
- [ ] the remaining lines (10, 12, 14, the left half of 4, and the possible stroke after Namárië!||| in 16) are read against page 76 in print or at higher zoom
- [ ] every line's metre string reproduces the hairlines on the page, with 5 or 6 feet as Tolkien's note gives them

## Notes

- 2026-10-30T14:15:59Z: 2026-10-30: 13 lines recorded in private/tolkien-namarie/curated/metre.yaml (draft): 1, 2, 3, 5, 6, 7 in full; parts of 4, 8, 9, 11, 13, 15, 17. Every clear hairline falls on an iambic foot boundary; Tolkien omits some (line 3 after Yéni; line 17 only él|yë). Automatic detection failed: the printed hairlines break into runs no longer than ascenders. Not recorded (faint dotted traces only): lines 10, 12, 14, the left half of 4, and the possible thin stroke after Namárië!||| in 16. Page shows the dividers (CSS .metre-text .ft + .ft::before). test_namarie_feet pins the strings. Remaining: a reading of those lines against p. 76, in print or the PDF at higher zoom.
- 2026-11-30T02:51:24Z: Triage 2026-11-29: back to TODO. Waiting on a person (captain) to read lines 10, 12, 14, the left half of 4 and the stroke in 16 against RGEO p. 76 in print or at higher zoom.

## Log

- 2026-10-30T14:03:29Z: Created task
- 2026-10-30T14:15:59Z: State changed from TODO to BEGUN
- 2026-11-30T02:51:24Z: State changed from BEGUN to TODO
