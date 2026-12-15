---
id: 235
title: Fix weft about --suggest returning nothing for valid titles
state: TODO
priority: 4
tags:
  - tooling
  - about
created_at: 2026-11-07T05:12:33.12220193-06:00
updated_at: 2026-11-07T05:32:51.84820677-06:00
---

# Fix weft about --suggest returning nothing for valid titles

## Problem

--suggest printed {} for wilhelmus, linschoten-japan and marais-winternag, though the named articles exist.

## Approach

Reproduce with the three works and check the search query and the title source (it may read the scaffold TODO title).

## Acceptance

- [ ] weft about --suggest lists the article for wilhelmus, linschoten-japan and marais-winternag

## Notes

## Log

- 2026-11-07T11:12:33Z: Created task
