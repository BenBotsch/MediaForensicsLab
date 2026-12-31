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
- Port `Fusion.combine` with a weighted mean and a fixed list of supported channel patterns
- Experiments M4 and M5 of the [transfer study](../../research/transfer-study.md)
- Pilot study `mf-pilot-001` with a protocol that is frozen before the first result

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] A missing channel is never set to a probability of zero
- [ ] Insufficient quality, unknown modality or strong disagreement lead to abstention with a reason
- [ ] Without an available channel or with an unsupported pattern the fusion abstains
- [ ] The comparison with the strongest single channel states the common subset and the end-to-end coverage
- [ ] A fused value is not called a probability without its own calibration check

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `missing_channel_masked`
- `disagreement_abstains`
- `no_channel_abstains`
- `unsupported_pattern_abstains`
- `missing_audio_silence_and_short_sequence`
- `coverage_reported`

## Expected artifacts

- `comparison.json`
- `reports/fusion.md`

## Depends on

- [MF-03-01](MF-03-01-c2pa-provenance.md) C2PA validation and trust status
- [MF-03-02](MF-03-02-calibration.md) Calibration per channel

## Source

[Chapter 8](../../source/08-mediaforensicslab.md) of the guide and [sections 2, 3 and 4](../../source/MediaForensicsLab.md) of the lab guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Scope, acceptance and tests extended from sections 2, 3 and 4 of the lab guide.
