---
id: 236
title: Add VerbForm=Fin and PronType=Prs to the overlay shorthand expansion
state: TODO
priority: 4
tags:
  - tooling
  - overlay
created_at: 2026-11-07T05:12:33.166351577-06:00
updated_at: 2026-11-07T05:32:51.920132626-06:00
---

# Add VerbForm=Fin and PronType=Prs to the overlay shorthand expansion

## Problem

The compact codes omit VerbForm=Fin and PronType=Prs, which the Linschoten overlay carries. The Multatuli builder wrote full UD strings instead.

## Approach

Emit both in weft overlay, then re-expand the Dutch-family specs.

## Acceptance

- [ ] weft overlay emits VerbForm=Fin and PronType=Prs
- [ ] the Dutch-family overlays, re-expanded, agree on both features

## Notes

## Log

- 2026-11-07T11:12:33Z: Created task
