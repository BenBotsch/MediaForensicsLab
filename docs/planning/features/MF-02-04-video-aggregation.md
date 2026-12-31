---
id: MF-02-04
title: "Video scores with temporal aggregation"
epic: MF-02
status: planned
priority: p1
owner: unassigned
depends_on: [MF-02-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# MF-02-04 Video scores with temporal aggregation

Epic [MF-02](../epics/MF-02-image-and-audio-baselines.md) Image and audio baselines

## Goal

Aggregate frame scores to one decision per origin.

## Scope

- Median and quantiles as baseline
- Temporal CNN, video transformer and synchronisation features as candidates
- FaceForensics++, Celeb-DF and DFDC after an access check

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Results are aggregated per origin
- [ ] Many frames never count as many independent cases

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `aggregation_per_origin`

## Expected artifacts

- `reports/video.md`

## Depends on

- [MF-02-03](MF-02-03-learned-detectors.md) Learned image and audio detectors

## Source

[Chapter 4](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/04-benchmarks.md), [chapter 8](../../source/08-mediaforensicslab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
