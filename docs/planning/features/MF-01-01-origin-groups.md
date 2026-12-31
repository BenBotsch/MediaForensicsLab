---
id: MF-01-01
title: "Rights, origin and group manifest"
epic: MF-01
status: done
priority: p1
owner: unassigned
depends_on: [MF-01-04, RK-01-06]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# MF-01-01 Rights, origin and group manifest

Epic [MF-01](../epics/MF-01-origin-and-import.md) Origin groups and isolated import

## Goal

Document each original and its derivatives before anything is decoded.

## Scope

- Rights and origin per original
- Connected components over original, identity and derivatives
- Existing authorised group IDs only
- `Asset` record with sha256, source, rights_ref, parent_ids and origin_cluster

## Not in scope

The limits of the epic apply.

## Acceptance

- [x] Derivatives never appear in another split
- [x] A component that covers almost the whole dataset is reported as a limitation
- [x] Media without documented rights stay blocked

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `derivatives_grouped`
- `large_component_reported`
- `rights_gate`

## Expected artifacts

- `data/manifests/`
- `protocols/detection/v1/splits.json`
- Test report, manifest of the fixtures and a list of limitations

## Depends on

- [MF-01-04](MF-01-04-package-scaffold.md) Package scaffold with CI on Windows and Linux
- [RK-01-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-06-schema-export-and-compatibility.md) Schema export with valid, invalid and older examples

## Source

[Chapter 4](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/04-benchmarks.md), [chapter 8](../../source/08-mediaforensicslab.md) of the guide and [sections 2 and 7](../../source/MediaForensicsLab.md) of the lab guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Scope extended from sections 2 and 7 of the lab guide.
- 2026-12-31: MF-01-04 added as a dependency, and the evidence of the proposed first issue added to the artifacts.
- 2026-12-31: The maintainer chose `protocols/detection/v1/` and the field `origin_cluster`. The duration moved to MF-01-02, because an asset is documented before it is decoded.
- 2026-12-31: Status set to `ready`, because MF-01-04 and RK-01-06 are done.
- 2026-12-31: Inventory, cluster check and rights gate added in `src/mediaforensicslab/domain/asset/`, with eleven constructed patterns, their manifest, a report with limitations and a split. The status is `review`, because CI has not run yet and ADR-004 and ADR-005 are not confirmed.
- 2026-12-31: The tests failed before the module existed. All 57 tests, lint, format and types then passed on Windows 11 and in a Linux container with Python 3.12, and the tests also passed on Windows with Python 3.13. pip-audit found no known vulnerability. It skips the contracts.
- 2026-12-31: `uv run python scripts/build_fixtures.py --check` reports 11 usable media in 4 clusters. No fixture is blocked and the largest cluster has three media, so the list of limitations is empty. Blocked media and large clusters are only tested with constructed inventories.
- 2026-12-31: Known limits. The inventory is trusted, so a relation that nobody documented stays unnoticed unless two files are identical. Whether a rights record is true remains the task of a review. A blocked file must not lie in the fixture folder, but nothing searches the rest of the repository. The split only checks mechanics and supports no statement about a detector.
- 2026-12-31: No change in ResearchKit is needed. The lab builds `DatasetManifest` and `SplitManifest` of version 0.1.0 and has its own check that a split covers all clusters, as LexReason does. Baseline, model card, migration and hardware of the definition of done do not apply, because there is no model and no earlier version.
- 2026-12-31: The maintainer accepted ADR-004 and ADR-005. The CI run is still open.
- 2026-12-31: CI run [53039760051](https://github.com/BenBotsch/MediaForensicsLab/actions/runs/53039760051) passed on Windows 2025 and Ubuntu 24.04 with 57 tests each, and the wheel job passed as well. The status is `done`. RK-01-06 is still open in ResearchKit. The feature uses the contracts of the tag v0.1.0 and did not need the schema export.
- 2026-12-31: Correction. RK-01-06 is `done` in ResearchKit. The entry above called it open, because the table of dependencies in the backlog shows no status.
