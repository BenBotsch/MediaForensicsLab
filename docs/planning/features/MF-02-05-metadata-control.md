---
id: MF-02-05
title: "Control with metadata alone"
epic: MF-02
status: planned
priority: p1
owner: unassigned
depends_on: [MF-01-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# MF-02-05 Control with metadata alone

Epic [MF-02](../epics/MF-02-image-and-audio-baselines.md) Image and audio baselines

## Goal

Find out whether a trivial baseline only recognises the export path.

## Scope

- Experiment M0 of the [transfer study](../../research/transfer-study.md)
- Classifier that sees metadata and no media content
- Same split as the image and audio baselines

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] The control uses the same split as the detectors
- [ ] A control that separates the classes is reported as a limitation of the dataset

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `no_media_content`
- `same_split`

## Expected artifacts

- `reports/metadata-control.md`

## Depends on

- [MF-01-03](MF-01-03-transformation-history.md) Normalised copies with transformation history

## Source

[Section 2](../../source/MediaForensicsLab.md) of the lab guide.

## History

- 2026-12-31: Created from the lab guide. No implementation and no measurement yet.
