---
id: 244
title: Review and commit the 2026-11-06 Dutch-family batch
state: DONE
resolution: changed
priority: 2
tags:
  - release
  - dutch
  - afrikaans
created_at: 2026-11-07T05:12:33.466312559-06:00
updated_at: 2026-12-15T17:12:05.837518611-06:00
completed_at: 2026-12-15T17:12:05.837488226-06:00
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

- 2026-12-15T23:12:05Z: 2026-12-15: batch committed as 8df3892 and pushed; Pages run 49668313934 ran the suite on a clean checkout (success) and the ten works are live (wilhelmus.html, multatuli-max-havelaar.html checked). Left untracked on purpose: .claude/ and the library-arrival pins.

## Log

- 2026-11-07T11:12:33Z: Created task
- 2026-12-15T23:12:05Z: State changed from TODO to DONE [by agent:claude@futhark]
