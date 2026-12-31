---
id: MF-02-03
title: "Learned image and audio detectors"
epic: MF-02
status: planned
priority: p1
owner: unassigned
depends_on: [MF-02-01, MF-02-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# MF-02-03 Learned image and audio detectors

Epic [MF-02](../epics/MF-02-image-and-audio-baselines.md) Image and audio baselines

## Goal

Compare pretrained models with the baselines.

## Scope

- ConvNeXt, ViT and frozen CLIP or DINO features
- AASIST, wav2vec 2.0 and WavLM

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Each candidate is compared under the same export path
- [ ] Cost per media minute is stated

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `same_export_path`
- `cost_reported`

## Expected artifacts

- `plugins/candidate/`
- `comparison.json`

## Depends on

- [MF-02-01](MF-02-01-image-baseline.md) Image baseline from frequency and noise statistics
- [MF-02-02](MF-02-02-audio-baseline.md) Audio baseline from cepstral features

## Source

[Chapter 8](../../source/08-mediaforensicslab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
