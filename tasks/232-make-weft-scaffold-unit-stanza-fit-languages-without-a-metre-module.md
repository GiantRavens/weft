---
id: 232
title: Make weft scaffold --unit stanza fit languages without a metre module
state: TODO
priority: 3
tags:
  - tooling
  - scaffold
created_at: 2026-11-07T05:12:32.95675487-06:00
updated_at: 2026-11-07T05:32:40.432837321-06:00
---

# Make weft scaffold --unit stanza fit languages without a metre module

## Problem

Scaffold writes unit: stanza-line, and weft check then demands a metre on every line. The Wilhelmus, Winternag and Die Vlakte builders each switched to unit: section with section_noun: stanza.

## Approach

When the module has no line_metre, scaffold writes unit: section and section_noun: stanza.

## Acceptance

- [ ] weft scaffold --unit stanza for a Dutch work writes unit: section and section_noun: stanza
- [ ] the scaffolded work passes weft check with no metre
- [ ] a test covers it

## Notes

## Log

- 2026-11-07T11:12:32Z: Created task
