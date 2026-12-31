---
id: MF-04-01
title: "Held-out generator family"
epic: MF-04
status: planned
priority: p2
owner: unassigned
depends_on: [MF-03-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# MF-04-01 Held-out generator family

Epic [MF-04](../epics/MF-04-external-transfer.md) External transfer and claim check

## Goal

Measure the loss on generators that were not part of the training.

## Scope

- One complete generator family reserved for the test
- Risk-coverage, Brier score, AUROC and AUPRC with class share

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] The reserved family is absent from training, calibration and model selection

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `family_absent_from_training`

## Expected artifacts

- `reports/unknown-generator.md`

## Depends on

- [MF-03-03](MF-03-03-late-fusion.md) Late fusion with missingness mask

## Source

[Chapter 8](../../source/08-mediaforensicslab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
