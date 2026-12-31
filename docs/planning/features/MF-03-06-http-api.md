---
id: MF-03-06
title: "HTTP API for cases and reports"
epic: MF-03
status: idea
priority: p3
owner: unassigned
depends_on: [MF-03-05, RK-06-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# MF-03-06 HTTP API for cases and reports

Epic [MF-03](../epics/MF-03-fusion-and-provenance.md) Fusion, abstention and C2PA

## Goal

Offer the use cases over HTTP if a user needs more than the command line.

## Scope

- Decision whether the API of ResearchKit is sufficient
- Thin layer over the existing use cases if it is not

## Not in scope

Endpoints for studies, runs and reviews belong to ResearchKit. The limits of the epic apply as well.

## Acceptance

- [ ] The decision is recorded as an ADR
- [ ] A second test identity cannot read a case or an artifact
- [ ] A report is available as an authorised and redacted view only

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `foreign_case_denied`
- `no_free_file_paths`

## Expected artifacts

- `apps/api/`

## Depends on

- [MF-03-05](MF-03-05-command-line.md) Use cases and command line
- [RK-06-01](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-06-01-http-api.md) HTTP API for studies, runs and reviews

## Source

[Sections 3, 4 and 6](../../source/MediaForensicsLab.md) of the lab guide.

## History

- 2026-12-31: Created from the lab guide. No implementation and no measurement yet.
