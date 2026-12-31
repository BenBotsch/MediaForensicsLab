---
id: MF-03-04
title: "Demo with original, compressed copy and documented edit"
epic: MF-03
status: planned
priority: p2
owner: unassigned
depends_on: [MF-03-03, MF-03-05]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# MF-03-04 Demo with original, compressed copy and documented edit

Epic [MF-03](../epics/MF-03-fusion-and-provenance.md) Fusion, abstention and C2PA

## Goal

Show source, technical editing, model signals and claim as separate statements.

## Scope

- Timeline with supported time windows and quality warnings
- Expandable evidence and missing modalities
- Timeline that links audio and image windows, with separate views for origin, model signals and support of the claim

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Four separate statements are visible for each file
- [ ] The demo runs on a CPU with released fixtures
- [ ] All examples are own or explicitly authorised media

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `demo_smoke`
- `separate_statements`

## Expected artifacts

- `apps/web/`
- `README.md`

## Depends on

- [MF-03-03](MF-03-03-late-fusion.md) Late fusion with missingness mask
- [MF-03-05](MF-03-05-command-line.md) Use cases and command line

## Source

[Chapter 8](../../source/08-mediaforensicslab.md), [chapter 11](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/11-operations.md) of the guide and [sections 2 and 3](../../source/MediaForensicsLab.md) of the lab guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Scope, acceptance and tests extended from sections 2 and 3 of the lab guide.
- 2026-12-31: The `Report` record with its acceptance and test moved to MF-03-05, which is a new dependency.
