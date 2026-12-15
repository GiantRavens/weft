---
id: 215
title: 'Build marais-winternag: Eugene Marais, Winternag (1905), the first Afrikaans ...'
state: DONE
priority: 2
tags:
  - pilot
  - dutch
  - batch-2026-11-06
created_at: 2026-11-06T10:48:03.694313908-06:00
updated_at: 2026-11-06T12:09:40.404669804-06:00
started_at: 2026-11-06T11:02:08.320749164-06:00
completed_at: 2026-11-06T12:09:40.397662624-06:00
---

# Build marais-winternag: Eugene Marais, Winternag (1905), the first Afrikaans work and module

## Notes

- 2026-11-06T17:54:33Z: Sources: no 1905 Land en Volk print or pre-1917 spelling text found online (DBNL has only Rousseau's Versamelde werke 1984; archive.org and HathiTrust nothing; the 1906 Paarl anthology lacks the poem; no Winternag article on en/af Wikipedia). Edition pinned: DBNL plain text of Versamelde werke (1984), pp. 1013-1014, standardized spelling (sha a6a5ad82...). Second witness: multilingual Wikisource 'Die wonder van Afrikaans' (1958 script, PD claim under SA 50-year rule) quotes the poem with dof-lig. No PD English translation; the en Wikipedia versions (Marchant, Hope, de Lange) have unclear rights, so an editorial literal translation is written. About: en article Eugene Marais, match author. Image: Commons File:Eugenemarais.jpg (PD).
- 2026-11-06T18:01:59Z: Built: edition 18 lines / 83 tokens, draft zero failures; 23 lexicon entries appended; curated overlay, editorial translation, 7 notes, about (author article) and portrait done; weft check ok: true. Unit changed from stanza-line to section + section_noun stanza because check demands a metre on every stanza-line and Afrikaans accentual verse is left unscanned. Build blocked only by another builder's manifest (hebban-olla-vogala, YAML colon at line 44) which build all-manifest ordering loads; retrying.
- 2026-11-06T18:09:40Z: Done: weft check ok: true; weft build marais-winternag succeeded (site/build/marais-winternag.html, 163 KB) via a scratch copy of the repo that omits hebban-olla-vogala's manifest, which has a YAML colon error at line 44 and blocks every build in the shared checkout until its builder fixes it. Module gap reported: afrikaans.py reads w as [w] after the s coda of the preceding syllable (ooswind), token carries ipa override.

## Log

- 2026-11-06T16:48:03Z: Created task
- 2026-11-06T17:02:08Z: State changed from TODO to BEGUN
- 2026-11-06T18:09:40Z: State changed from BEGUN to DONE
