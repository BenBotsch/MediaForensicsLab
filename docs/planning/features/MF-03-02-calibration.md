---
id: MF-03-02
title: "Calibration per channel"
epic: MF-03
status: planned
priority: p2
owner: unassigned
depends_on: [MF-02-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# MF-03-02 Calibration per channel

Epic [MF-03](../epics/MF-03-fusion-and-provenance.md) Fusion, abstention and C2PA

## Goal

Turn raw scores into probabilities with a defined reference.

## Scope

- Temperature scaling, Platt scaling and isotonic regression
- Separate development data for calibration and threshold
- Target false positive rate such as 1 percent
- `Calibration` record with channel_set, dev_split, calibrator_digest and frozen_threshold
- Lowest admissible threshold within the false alarm budget, with a fixed rule for ties
- Precision together with the assumed prevalence
- [Reference functions](../../research/transfer-study.md#from-raw-values-to-the-operating-point) as the first test case

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] The achieved false positive rate on the test is reported with its interval
- [ ] Raw scores are never displayed as probabilities
- [ ] Nothing is fitted on test sources
- [ ] The stored threshold keeps its full precision
- [ ] Rejected and failed files are counted in the overall report

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `threshold_from_dev_only`
- `raw_scale_labelled`
- `ties_respect_budget`
- `threshold_round_trip`
- `rejected_files_counted`

## Expected artifacts

- `reports/calibration.md`

## Depends on

- [MF-02-04](MF-02-04-video-aggregation.md) Video scores with temporal aggregation

## Source

[Chapter 4](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/04-benchmarks.md), [chapter 8](../../source/08-mediaforensicslab.md) of the guide and [section 2](../../source/MediaForensicsLab.md) of the lab guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Scope, acceptance and tests extended from section 2 of the lab guide.
