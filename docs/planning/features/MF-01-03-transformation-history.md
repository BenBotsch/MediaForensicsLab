---
id: MF-01-03
title: "Normalised copies with transformation history"
epic: MF-01
status: planned
priority: p1
owner: unassigned
depends_on: [MF-01-02, RK-02-06]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# MF-01-03 Normalised copies with transformation history

Epic [MF-01](../epics/MF-01-origin-and-import.md) Origin groups and isolated import

## Goal

Keep the original unchanged and make each derivative reproducible.

## Scope

- Provenance check on the unchanged file first
- Copies with codec, resampling and export path
- Same post-processing for all classes

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] The digest of the original never changes
- [ ] Each copy names its transformations

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `original_unchanged`
- `history_complete`
- `same_export_path`

## Expected artifacts

- `data/synthetic_examples/`

## Depends on

- [MF-01-02](MF-01-02-isolated-decoder.md) Isolated decoder with resource limits
- [RK-02-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-02-06-cli.md) Command line for validate, run and compare

## Source

[Chapter 8](../../source/08-mediaforensicslab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: RK-02-06 is `done` in ResearchKit. [CI run 53025679940](https://github.com/BenBotsch/ResearchKit/actions/runs/53025679940) passed on Windows and Linux with the command `research`. The command is not part of the tag v0.1.0 that this repository pins. It belongs to version 0.2.0.dev0, so using it needs a newer pin of the contracts and the bench package. This feature becomes `ready` when MF-01-02 is done.
