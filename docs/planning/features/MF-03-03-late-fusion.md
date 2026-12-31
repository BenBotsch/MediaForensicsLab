---
id: MF-03-03
title: "Late fusion with missingness mask"
epic: MF-03
status: planned
priority: p2
owner: unassigned
depends_on: [MF-03-01, MF-03-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# MF-03-03 Late fusion with missingness mask

Epic [MF-03](../epics/MF-03-fusion-and-provenance.md) Fusion, abstention and C2PA

## Goal

Test whether fusion beats single signals.

## Scope

- Mean of available calibrated channels as baseline
- Logistic late fusion on out-of-fold scores
- Cross-attention as later candidate

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] A missing channel is never set to a probability of zero
- [ ] Insufficient quality, unknown modality or strong disagreement lead to abstention with a reason

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `missing_channel_masked`
- `disagreement_abstains`

## Expected artifacts

- `comparison.json`
- `reports/fusion.md`

## Depends on

- [MF-03-01](MF-03-01-c2pa-provenance.md) C2PA validation and trust status
- [MF-03-02](MF-03-02-calibration.md) Calibration per channel

## Source

[Chapter 8](../../source/08-mediaforensicslab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
