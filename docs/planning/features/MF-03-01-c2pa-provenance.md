---
id: MF-03-01
title: "C2PA validation and trust status"
epic: MF-03
status: planned
priority: p2
owner: unassigned
depends_on: [MF-01-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# MF-03-01 C2PA validation and trust status

Epic [MF-03](../epics/MF-03-fusion-and-provenance.md) Fusion, abstention and C2PA

## Goal

Report provenance as its own statement.

## Scope

- Standard-compliant validator
- Manifest chain, trust status and editing history
- Fixtures with and without credentials
- Port `ProvenancePort.verify` that yields a `ProvenanceCheck` with manifest_state, validation, trust_policy and validator_version

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Removing the metadata of an otherwise identical file does not turn the result into manipulated
- [ ] A correctly documented edit is reported as an edit and not as a false claim
- [ ] A missing manifest yields the status unknown
- [ ] Missing, invalid and untrusted are three distinct states

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `metadata_removed`
- `documented_edit`
- `missing_manifest`
- `distinct_manifest_states`

## Expected artifacts

- `src/mediaforensicslab/adapters/c2pa.py`

## Depends on

- [MF-01-03](MF-01-03-transformation-history.md) Normalised copies with transformation history

## Source

[Chapter 8](../../source/08-mediaforensicslab.md) of the guide and [sections 2, 3 and 7](../../source/MediaForensicsLab.md) of the lab guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Scope, acceptance and tests extended from sections 2, 3 and 7 of the lab guide.
