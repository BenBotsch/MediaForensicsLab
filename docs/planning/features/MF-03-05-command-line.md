---
id: MF-03-05
title: "Use cases and command line"
epic: MF-03
status: planned
priority: p2
owner: unassigned
depends_on: [MF-03-03, RK-02-06]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# MF-03-05 Use cases and command line

Epic [MF-03](../epics/MF-03-fusion-and-provenance.md) Fusion, abstention and C2PA

## Goal

Run a case, compare variants and export a report without a web interface.

## Scope

- Use cases `run_case`, `compare` and `export_report`
- `Report` record with supported_channels, timestamps, decision, claim_review and reviewer
- Composition root that alone creates concrete adapters
- Command line that calls the same use cases as every other interface

## Not in scope

The commands for studies come from ResearchKit and are not built again. The limits of the epic apply as well.

## Acceptance

- [ ] A case runs offline on a CPU with released fixtures
- [ ] An abstention is exported with its reason
- [ ] The report makes no automatic statement about identity or intent
- [ ] The use cases run with test doubles for all ports

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `run_case_offline`
- `abstention_exported`
- `no_identity_or_intent`
- `use_cases_with_test_doubles`

## Expected artifacts

- `apps/cli/`
- `src/mediaforensicslab/application/`
- `src/mediaforensicslab/bootstrap/`

## Depends on

- [MF-03-03](MF-03-03-late-fusion.md) Late fusion with missingness mask
- [RK-02-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-02-06-cli.md) Command line for validate, run and compare

## Source

[Sections 2, 3 and 4](../../source/MediaForensicsLab.md) of the lab guide.

## History

- 2026-12-31: Created from the lab guide. No implementation and no measurement yet.
