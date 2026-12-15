---
id: 212
title: 'Build multatuli-max-havelaar: Max Havelaar (1860), chapter 1 opening, with Na...'
state: DONE
priority: 2
tags:
  - pilot
  - dutch
  - batch-2026-11-06
created_at: 2026-11-06T10:48:03.649850331-06:00
updated_at: 2026-11-06T19:08:36.340035647-06:00
started_at: 2026-11-06T10:51:31.81760998-06:00
completed_at: 2026-11-06T19:07:14.063593364-06:00
---

# Build multatuli-max-havelaar: Max Havelaar (1860), chapter 1 opening, with Nahuijs 1868, scheme nl1860

## Notes

- 2026-11-06T17:40:34Z: Sources: 1860 first edition (J. de Ruyter, Amsterdam) on archive.org as two Google scans with OCR, bub_gb_0CpAAAAAYAAJ and bub_gb_vC9AAAAAYAAJ; Gutenberg 11024 is the later text (Koffiveilingen, Handelmaatschappy, Mynheer: the author's revised spelling of 1875/1881), not used. Translation: Nahuijs 1868 (Edinburgh, Edmonston and Douglas), PD, archive.org india.history.resource.77827 (OCR at 77827_djvu.txt; a second copy in.ernet.dli.2015.24492); Siebenhaar 1927 (translator d. 1936, PD life+70 since 2007 and PD-US since 2023) transcribed on en.wikisource as Max Havelaar (Siebenhaar), candidate second translation. No treebank; hand annotation. Image: Commons File:Pagina 1 max havelaar 1860.jpg (PD) or the 1864 Mitkiewicz portrait.
- 2026-11-06T18:10:53Z: Edition, lexicon (206 entries appended), overlay (964 tokens), two sense files, 8 notes, about and image done; weft draft clean (no failure classes); weft check ok: true. weft build blocked by a concurrent builder's manifest (texts/hebban-olla-vogala/manifest.yaml, YAML colon-space on its line 44); retrying. Skeptic review of the overlay running.
- 2026-11-06T18:19:31Z: Overlay corrected after skeptic review (14 entries: gelijken, aanvangen 'begin', willen AUX, voortgaan, al wat, zo-even, houden van, ander ADJ, geweest AUX, voor 'ago', meesten under veel, gulden Sing, 1672 lemma, behoeven AUX); weft check ok: true. weft build of this work succeeds in a scratch copy of the repo (page 811 KB, rendered and inspected); in the real checkout it is blocked only by texts/hebban-olla-vogala/manifest.yaml line 44 (an unquoted colon-space in a name:), another builder's file, which weft build reads for the library order. Left BEGUN until that file parses and the real build is run; then pin done.
- 2026-11-07T01:07:14Z: Real build now succeeds (hebban manifest repaired by its builder): site/build/multatuli-max-havelaar.html; check ok: true.
- 2026-11-07T01:08:36Z: Built in place after the hebban manifest was fixed; see log: 2026-11-06 batch

## Log

- 2026-11-06T16:48:03Z: Created task
- 2026-11-06T16:51:31Z: State changed from TODO to BEGUN
- 2026-11-07T01:07:14Z: State changed from BEGUN to DONE
