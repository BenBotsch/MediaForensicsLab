---
id: MF-04-03
title: "Independent claim check"
epic: MF-04
status: planned
priority: p2
owner: unassigned
depends_on: [MF-03-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# MF-04-03 Independent claim check

Epic [MF-04](../epics/MF-04-external-transfer.md) External transfer and claim check

## Goal

Assess a claim about the medium apart from its technical state.

## Scope

- BM25 with display of sources as baseline
- GraphRAGLab, cross-encoder and NLI as candidates
- FEVER, SciFact and reviewed counterexamples

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] A genuine image can carry an unsupported claim
- [ ] The claim result never changes the technical result

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `genuine_image_false_claim`
- `independent_results`

## Expected artifacts

- `protocols/claims/v1/`
- `reports/claims.md`

## Depends on

- [MF-03-04](MF-03-04-three-versions-demo.md) Demo with original, compressed copy and documented edit

## Source

[Chapter 8](../../source/08-mediaforensicslab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
