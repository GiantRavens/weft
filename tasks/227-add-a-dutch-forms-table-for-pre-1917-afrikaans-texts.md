---
id: 227
title: Add a Dutch-forms table for pre-1917 Afrikaans texts
state: TODO
priority: 3
tags:
  - module
  - afrikaans
created_at: 2026-11-07T05:12:32.720039566-06:00
updated_at: 2026-11-07T05:32:40.063834885-06:00
---

# Add a Dutch-forms table for pre-1917 Afrikaans texts

## Problem

Meurant keeps Dutch function words (de, het, je, myn, segge) that standard Afrikaans lacks. Each one needs a per-token ipa.

## Approach

Add a table of the Cape values of the Dutch function words, keyed by the printed form. afrikaans.py would use it when n keeps a Dutch form.

## Acceptance

- [ ] the Meurant overrides for de, het and je are removed, and those words sound by the table
- [ ] the table is documented in docs/languages.md

## Notes

## Log

- 2026-11-07T11:12:32Z: Created task
