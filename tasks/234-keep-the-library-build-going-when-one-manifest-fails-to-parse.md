---
id: 234
title: Keep the library build going when one manifest fails to parse
state: TODO
priority: 2
tags:
  - tooling
  - build
created_at: 2026-11-07T05:12:33.064312831-06:00
updated_at: 2026-11-07T05:32:40.557852781-06:00
---

# Keep the library build going when one manifest fails to parse

## Problem

Build.library_order loads every manifest, so one unquoted colon in hebban-olla-vogala blocked weft build for every work for hours on 2026-11-06.

## Approach

Catch the YAML error per manifest, report the work and the line, and leave that work out of the ordering. weft check names the class manifest-unparseable.

## Acceptance

- [ ] a deliberately broken manifest makes only that work fail, with the work and line named
- [ ] every other work still builds
- [ ] a test covers it

## Notes

## Log

- 2026-11-07T11:12:33Z: Created task
