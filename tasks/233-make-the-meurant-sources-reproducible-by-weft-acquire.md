---
id: 233
title: Make the Meurant sources reproducible by weft acquire
state: TODO
priority: 3
tags:
  - tooling
  - sources
  - afrikaans
created_at: 2026-11-07T05:12:33.003792674-06:00
updated_at: 2026-11-07T05:32:40.477428055-06:00
---

# Make the Meurant sources reproducible by weft acquire

## Problem

Google Books refuses the Weft User-Agent on the text view and serves thumbnails to weft pin. The Meurant text and scans are mdbrowse captures whose sha256 another clone cannot reproduce.

## Approach

Find another witness (a library scan of the 1861 pamphlet or of the 1973 facsimile, or HathiTrust full view). Failing that, add a per-source fetch method with a deterministic text converter.

## Acceptance

- [ ] weft acquire meurant-zamenspraak --accept-licenses verifies every sha on a clean clone

## Notes

## Log

- 2026-11-07T11:12:33Z: Created task
