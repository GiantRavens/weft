---
id: 244
title: Review and commit the 2026-11-06 Dutch-family batch
state: TODO
priority: 2
tags:
  - release
  - dutch
  - afrikaans
created_at: 2026-11-07T05:12:33.466312559-06:00
updated_at: 2026-11-07T05:32:52.263422961-06:00
---

# Review and commit the 2026-11-06 Dutch-family batch

## Problem

Uncommitted at 2026-11-07, about 64 paths. Ten works; the new middledutch.py and afrikaans.py with their lexicons; dutch.py (0.2), build.py (plural) and draft.py (registration); docs/languages.md, docs/building.md and README rows and counts; tests/test_dutch_family.py; the Linschoten about and the Afrikaans note; tasks 207 to 220; .claude/settings.json (acceptEdits and the allowlist).

## Approach

Review the diff and commit the weft repo. The one-sentence change to the notebook CLAUDE.md belongs to the notebook repo.

## Acceptance

- [ ] git status is clean after the commit
- [ ] on a fresh clone the suite passes, with draft checks skipped where sources are absent

## Notes

## Log

- 2026-11-07T11:12:33Z: Created task
