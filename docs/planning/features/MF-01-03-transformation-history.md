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

- [x] The digest of the original never changes
- [x] Each copy names its transformations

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
- 2026-12-31: The maintainer chose to start locally before the CI run of MF-01-02. The status stays `planned`, because the planning check allows no other status until MF-01-02 is done.
- 2026-12-31: Domain records, ports, exporter, storage and use case added. The decoder also returns raw pixels or samples now. The tests failed before the modules existed. `history_complete` repeats each copy only from its recorded steps and compares the bytes. The example copies are in `data/synthetic_examples/copies/`.
- 2026-12-31: All tests passed on Windows 11 with Python 3.12 (180 tests, 4 skipped, because they need Linux) and on Ubuntu 22.04 with Python 3.12 and 3.13 (184 tests each). CI on GitHub has not run yet. Linux on aarch64 was not tested.
- 2026-12-31: Negative findings. The decoder named the version of zlib for every picture, which made the history of the same PGM file differ between Windows and Linux. The revision now names only the library that the format uses. PNG copies are not equal byte by byte between the two systems, so the example copies use JPEG.
- 2026-12-31: Known limits. No provenance validator exists before MF-03-01, so the check states `not_checked`. Colour profiles are ignored. The export path of the examples is no proposal for a study, and each protocol has to freeze its own. Further assumptions are in [ADR-007](../../adr/ADR-007-export-path.md), which is `proposed`.
- 2026-12-31: The command `research` of RK-02-06 was not needed, so the pin of ResearchKit stays. No change in ResearchKit is needed. Model card, baseline and migration do not apply, because there is no model and no earlier version.
- 2026-12-31: The maintainer accepted ADR-007. The CI run is still open.
