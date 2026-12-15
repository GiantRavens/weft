---
id: 280
title: Lemma sensor misses invented lemmas that collide with real words, and skips a...
state: TODO
priority: 2
originator: agent:claude@futhark
tags:
  - pipeline
  - sensor
  - greek
  - shift-left
created_at: 2026-12-13T14:50:39.611491806-06:00
updated_at: 2026-12-13T14:50:39.611838884-06:00
---

# Lemma sensor misses invented lemmas that collide with real words, and skips adverbs

## Problem

Found 2026-12-13 annotating the Enchiridion: lemma-not-in-lexicon compares bare letters, so ἕγω passes as ἐγώ and μήδέ as μηδέ, and adverbs are skipped, so ἄν for ἐάν tagged d is never checked. The sensor also cannot see a real headword that is the wrong word (ἕψω for ἕψομαι of ἕπομαι, χόω for ἔχου, τεύχω for ἔτυχες, nouns in -σις for futures in -σεις). Of 497 corrections in 4,750 tokens, 74 were sensor hits.

## Approach

Compare with accents and breathings when the bare match succeeds but the accented form is not a headword (warn class lemma-accent-mismatch). Add a second sensor: a verb form whose tense stem cannot come from its lemma, starting with the classes seen here (futures in -σεις/-σῃ tagged as nouns or filed under another verb).

## Acceptance

- [ ] a fixture with ἕγω, μήδέ and θελήσεις-as-noun is flagged; the corrected Enchiridion, Meditations and Metaphysics draft with no new hits or each is explained

## Log

- 2026-12-13T20:50:39Z: Created task [by agent:claude@futhark]
