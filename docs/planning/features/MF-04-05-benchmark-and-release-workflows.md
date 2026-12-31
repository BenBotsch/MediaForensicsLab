---
id: MF-04-05
title: "Benchmark and release workflows"
epic: MF-04
status: idea
priority: p3
owner: unassigned
depends_on: [MF-04-02, RK-03-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# MF-04-05 Benchmark and release workflows

Epic [MF-04](../epics/MF-04-external-transfer.md) External transfer and claim check

## Goal

Run benchmarks and releases under control once there is something to release.

## Scope

- Benchmark workflow for released development data on a controlled runner
- Manually started release workflow for the protected holdout
- Limits for cost and runtime

## Not in scope

Unreviewed external pull requests never run on private runners. The limits of the epic apply as well.

## Acceptance

- [ ] Confidential files are never pushed automatically
- [ ] The release contains result review, artifact attestation and changelog
- [ ] The rollback to the previous artifact version is tested

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `holdout_needs_manual_start`
- `rollback_to_previous_version`

## Expected artifacts

- `.github/workflows/benchmark.yml`
- `.github/workflows/release.yml`

## Depends on

- [MF-04-02](MF-04-02-external-evaluation.md) Internal and external evaluation of one frozen model
- [RK-03-04](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-03-04-release-and-rollback.md) Release process with rollback

## Source

[Sections 3 and 6](../../source/MediaForensicsLab.md) of the lab guide.

## History

- 2026-12-31: Created from the lab guide. No implementation and no measurement yet.
