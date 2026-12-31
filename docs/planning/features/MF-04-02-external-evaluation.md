---
id: MF-04-02
title: "Internal and external evaluation of one frozen model"
epic: MF-04
status: planned
priority: p2
owner: unassigned
depends_on: [MF-04-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# MF-04-02 Internal and external evaluation of one frozen model

Epic [MF-04](../epics/MF-04-external-transfer.md) External transfer and claim check

## Goal

Quantify the gap under conditions of real distribution.

## Scope

- DeepfakeBench, Deepfake-Eval-2024 and BabelFake as candidates
- Check of rights and overlaps before the import

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] The model is identical in both evaluations
- [ ] Possible overlaps are documented

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `same_model_digest`
- `overlap_check`

## Expected artifacts

- `reports/external.md`

## Depends on

- [MF-04-01](MF-04-01-held-out-generator.md) Held-out generator family

## Source

[Chapter 8](../../source/08-mediaforensicslab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
