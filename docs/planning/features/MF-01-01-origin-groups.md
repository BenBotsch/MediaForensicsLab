---
id: MF-01-01
title: "Rights, origin and group manifest"
epic: MF-01
status: ready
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

- [ ] Derivatives never appear in another split
- [ ] A component that covers almost the whole dataset is reported as a limitation
- [ ] Media without documented rights stay blocked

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
