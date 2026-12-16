---
id: 276
title: 'Complete the Enchiridion: all 53 chapters (depth program, first work)'
state: DONE
resolution: changed
priority: 1
assignee: agent:claude@futhark
originator: agent:claude@futhark
tags:
  - depth
  - greek
  - philosophy
  - wip
created_at: 2026-12-13T14:35:00.165163469-06:00
updated_at: 2026-12-15T17:12:05.824437293-06:00
started_at: 2026-12-13T14:35:04.220317486-06:00
completed_at: 2026-12-15T17:12:05.824404381-06:00
---

# Complete the Enchiridion: all 53 chapters (depth program, first work)

## Problem

The library is mostly passages; the captain asked on 2026-12-13 for depth: complete major secular works. The Enchiridion has chapter 1 of 53 built (236 tokens of about 5,000). Sources for the whole are already pinned: Perseus grc2 (Schenkl), GLAUx 0557-002, Long 1877, Higginson 1865.

## Approach

Extend edition.yaml to all 53 chapters by script from the Perseus XML, keeping chapter 1 ids unchanged. Draft from GLAUx. Gloss every token by hand and correct the automatic parse in curated/, reading every token. Align Long and Higginson by content (they number 52 and 51 chapters against Schenkl's 53). Notes, manifest extent whole, README row, changelog note.

## Acceptance

- [x] weft check epictetus-enchiridion reports ok: true with all 53 chapters
- [x] every token has a gloss; the lemma sensor passes or each exception is recorded
- [x] both translations cover every chapter they contain, verbatim from the pinned files
- [x] page builds, the suite passes, README and changelog updated

## Notes

- 2026-12-13T20:38:31Z: 2026-12-13: edition extended to 53 chapters (105 sections, 393 lines, 4986 tokens), drafted; 23 tokens have no GLAUx word (7.1 sic, 32.2 spelling, 53.3-53.4 absent). Six annotators at work on curated/chNN-MM.yaml, one aligner on sense/; brief at ~/.cache/tmp/weft-ench/BRIEF.md. Orchestrator owes: merge note proposals, manifest extent, README and languages rows, check, build, suite, changelog.
- 2026-12-13T20:51:43Z: 2026-12-13: six annotators and the aligner reported. 4,986 tokens glossed; 497 tokens corrected by the annotators plus 14 lemma and 14 gloss harmonizations (curated/zz-harmonize.yaml). Lemma sensor 74 -> 0 (ἐπιδεικτικός added to grc_lemma_ok.yaml). Sense: Long 281 spans, Higginson 286, verbatim check passed. Page images of Schenkl 1916 read for three readings: τᾶν (12.1) and ἐπεῖ (31.4) are the print's own and are kept; ἑνί (48.3) is the print, Perseus has ἐνί, corrected via verify_corrections. 17 notes added, each resting on the Greek, LSJ, Higginson's notes or the page images. weft check ok: true; page builds (3.3 MB, 393 lines, no script errors). Follow-ups: pins 280 (sensor gap), 281 (scholar review), 282 (page division).
- 2026-12-13T20:54:53Z: 2026-12-13: independent review (skeptic) of a seeded random sample: 0 clear errors in 272 tokens, 1 in about 700 read in all (ἐκτός at 33.13.3.7, fixed, with ἆρον -> αἴρω and ἀφροδίσιος). Suite: 139 passed. Remaining for acceptance 4: weft build all (running), commit (waits on the captain: the tree also holds the uncommitted Dutch batch, pin 244, and README carries both).
- 2026-12-13T21:15:17Z: 2026-12-13: weft build all finished clean: 107 works built, search index 92,053 tokens, no errors. All four acceptance items met. Not committed: waits on the captain's answer about committing together with the Dutch batch (pin 244). Pin stays BEGUN until the commit lands.
- 2026-12-15T23:12:05Z: 2026-12-15: pushed as d14a895; Pages run 49668313934 succeeded (Test and Build steps green, 16m30s); live page shows all 53 chapters.

## Log

- 2026-12-13T20:35:00Z: Created task [by agent:claude@futhark]
- 2026-12-13T20:35:04Z: State changed from TODO to BEGUN [by agent:claude@futhark]
- 2026-12-13T20:35:04Z: Assigned to agent:claude@futhark [by agent:claude@futhark]
- 2026-12-15T23:12:05Z: State changed from BEGUN to DONE [by agent:claude@futhark]
