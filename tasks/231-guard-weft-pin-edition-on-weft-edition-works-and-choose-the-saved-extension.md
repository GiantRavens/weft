---
id: 231
title: Guard weft pin --edition on weft-edition works and choose the saved extension
state: TODO
priority: 3
tags:
  - tooling
  - pin
created_at: 2026-11-07T05:12:32.915578352-06:00
updated_at: 2026-11-07T05:32:40.344669596-06:00
---

# Guard weft pin --edition on weft-edition works and choose the saved extension

## Problem

Five builders ran weft pin --edition on a weft-edition work. It points edition.file at the fetched text, which draft then parses as the edition. Non-Wikisource files keep the URL's extension, so DBNL text lands as .php.

## Approach

Refuse --edition when the manifest format is weft-edition, unless --as is given. Take the extension from the content type, or from a --ext flag.

## Acceptance

- [ ] weft pin --edition on a weft-edition work prints a clear error and changes nothing
- [ ] a DBNL page pins as .txt or .html, not .php

## Notes

## Log

- 2026-11-07T11:12:32Z: Created task
