---
id: 287
title: Review the Meditations books 3 to 12 annotation and alignment
state: TODO
priority: 2
originator: agent:claude@futhark
tags:
  - review
  - marcus-meditations
created_at: 2026-12-16T12:51:40.090629568-06:00
updated_at: 2026-12-16T12:51:40.090908776-06:00
---

# Review the Meditations books 3 to 12 annotation and alignment

## Problem

Books 3 to 12 of the Meditations were glossed, parsed and aligned by hand on 2026-12-16 and are draft. An independent reading of about 2,800 tokens found 3 tag errors in what it read (classes then scanned work-wide); errors no scan finds (neuter nominative vs accusative, masculine vs neuter) likely remain at about 1 in 1,000. Open questions: line division in 9.40 (prayer introducers end the preceding line); Long 6.41 'thou wilt not blame' where the Greek has no negative; 12.11 ὃν reading; the slips of the electronic text listed in the manifest are not a collation against the printed Leopold; the page is 18 MB (2.7 MB gzipped).

## Approach

A reader of Greek samples each book against LSJ and Smyth, checks the listed slips against a printed Leopold, decides the 9.40 line division, and lifts status: draft where the reading holds; consider splitting the page if load time on a phone is poor.

## Acceptance

- [ ] Each of books 3 to 12 has a recorded review sample with its error count
- [ ] The manifest's slip list is checked against the printed Leopold and corrected
- [ ] weft check marcus-meditations is ok and the test suite passes after any change

## Log

- 2026-12-16T18:51:40Z: Created task [by agent:claude@futhark]
