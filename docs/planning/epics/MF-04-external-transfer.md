---
id: MF-04
title: "External transfer and claim check"
status: planned
priority: p2
depends_on: [MF-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# MF-04 External transfer and claim check

## Goal

Find out whether a detector remains reliable with unknown generators.

## Acceptance

An unknown generator family is tested and the content is assessed independently.

## Not in scope

Published results of other groups are not expected results of this project.

## Depends on

- [MF-03](MF-03-fusion-and-provenance.md)

## Features

| Feature | Title | Depends on |
|---|---|---|
| [MF-04-01](../features/MF-04-01-held-out-generator.md) | Held-out generator family | [MF-03-03](../features/MF-03-03-late-fusion.md) |
| [MF-04-02](../features/MF-04-02-external-evaluation.md) | Internal and external evaluation of one frozen model | [MF-04-01](../features/MF-04-01-held-out-generator.md) |
| [MF-04-03](../features/MF-04-03-claim-check.md) | Independent claim check | [MF-03-04](../features/MF-03-04-three-versions-demo.md) |
| [MF-04-04](../features/MF-04-04-separate-effects.md) | Separate effects of generator, source and compression | [MF-04-01](../features/MF-04-01-held-out-generator.md), [MF-04-02](../features/MF-04-02-external-evaluation.md) |
| [MF-04-05](../features/MF-04-05-benchmark-and-release-workflows.md) | Benchmark and release workflows | [MF-04-02](../features/MF-04-02-external-evaluation.md), [RK-03-04](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-03-04-release-and-rollback.md) |

## Source

The epic comes from [chapter 12](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/12-backlog.md) of the guide. Section 7 of the [lab guide](../../source/MediaForensicsLab.md) confirms its prerequisite, deliverable and acceptance.
