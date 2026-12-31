---
id: MF-02-01
title: "Image baseline from frequency and noise statistics"
epic: MF-02
status: planned
priority: p1
owner: unassigned
depends_on: [MF-01-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# MF-02-01 Image baseline from frequency and noise statistics

Epic [MF-02](../epics/MF-02-image-and-audio-baselines.md) Image and audio baselines

## Goal

Provide a transparent reference for images.

## Scope

- DCT, wavelet and noise statistics with SVM
- Resampling, screenshot, re-encoding and noise on genuine images
- Port `Detector.score` that yields `Signal` records with window_id, detector_rev, raw_score, quality and abstention_reason

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] The false positive rate on genuine, processed images is reported per codec
- [ ] A window that cannot be evaluated has its own state and no score
- [ ] No signal covers a time span outside the source

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `genuine_reencoded`
- `metrics_have_denominators`
- `unusable_window_has_state`
- `signal_within_source`

## Expected artifacts

- `plugins/baseline/`
- `reports/image-baseline.md`

## Depends on

- [MF-01-03](MF-01-03-transformation-history.md) Normalised copies with transformation history

## Source

[Chapter 8](../../source/08-mediaforensicslab.md) of the guide and [sections 2 and 3](../../source/MediaForensicsLab.md) of the lab guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Scope, acceptance and tests extended from sections 2 and 3 of the lab guide.
