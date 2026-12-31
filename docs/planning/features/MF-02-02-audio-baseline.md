---
id: MF-02-02
title: "Audio baseline from cepstral features"
epic: MF-02
status: planned
priority: p1
owner: unassigned
depends_on: [MF-01-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# MF-02-02 Audio baseline from cepstral features

Epic [MF-02](../epics/MF-02-image-and-audio-baselines.md) Image and audio baselines

## Goal

Provide a transparent reference for audio.

## Scope

- LFCC or MFCC with GMM or logistic regression
- ASVspoof 5 after a check of its terms
- Separate speakers and generation methods

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Silence yields `insufficient_duration` or another stated reason and no score
- [ ] The equal error rate is reported per language where groups are large enough

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `silence_has_reason`
- `speaker_split`

## Expected artifacts

- `plugins/baseline/`
- `reports/audio-baseline.md`

## Depends on

- [MF-01-03](MF-01-03-transformation-history.md) Normalised copies with transformation history

## Source

[Chapter 8](../../source/08-mediaforensicslab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
