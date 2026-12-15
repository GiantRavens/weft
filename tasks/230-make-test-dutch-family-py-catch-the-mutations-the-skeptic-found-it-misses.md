---
id: 230
title: Make test_dutch_family.py catch the mutations the skeptic found it misses
state: TODO
priority: 3
tags:
  - tests
  - dutch
  - afrikaans
  - middle-dutch
created_at: 2026-11-07T05:12:32.869541398-06:00
updated_at: 2026-11-07T05:32:40.280070409-06:00
---

# Make test_dutch_family.py catch the mutations the skeptic found it misses

## Problem

In-memory mutations that no test caught: the classroom values of ou, ei and w; removing final devoicing; sj; ck; the in-syllable ɲ rule, which is dead code for the tested word. No test drafts an edition.

## Approach

Add an assertion for each mutation. Add one small edition-path test, guarded by sources_present.

## Acceptance

- [ ] each mutation listed under Problem, applied in memory, fails at least one test
- [ ] one edition-path test drafts a small Dutch-family edition, guarded by sources_present
- [ ] the full suite passes

## Notes

## Log

- 2026-11-07T11:12:32Z: Created task
