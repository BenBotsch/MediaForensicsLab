---
id: MF-04-04
title: "Separate effects of generator, source and compression"
epic: MF-04
status: planned
priority: p2
owner: unassigned
depends_on: [MF-04-01, MF-04-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# MF-04-04 Separate effects of generator, source and compression

Epic [MF-04](../epics/MF-04-external-transfer.md) External transfer and claim check

## Goal

Attribute a loss to the generator, the source or the compression.

## Scope

- Experiments M1, M2 and M3 of the [transfer study](../../research/transfer-study.md)
- Table of generator and source with the number of independent origins per cell
- Compression of both classes on identical pairs of originals

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Each experiment changes only the factor that is named for it
- [ ] Missing cells are shown, and no separate effect is claimed when generator and source do not occur independently
- [ ] The false positive rate is reported per source and the true positive rate per generator, both with denominators

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `one_factor_changed`
- `missing_cells_shown`
- `compression_applied_to_both_classes`

## Expected artifacts

- `reports/separate-effects.md`

## Depends on

- [MF-04-01](MF-04-01-held-out-generator.md) Held-out generator family
- [MF-04-02](MF-04-02-external-evaluation.md) Internal and external evaluation of one frozen model

## Source

[Section 2](../../source/MediaForensicsLab.md) of the lab guide.

## History

- 2026-12-31: Created from the lab guide. No implementation and no measurement yet.
