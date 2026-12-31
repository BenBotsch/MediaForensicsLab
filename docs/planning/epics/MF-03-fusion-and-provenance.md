---
id: MF-03
title: "Fusion, abstention and C2PA"
status: planned
priority: p2
depends_on: [MF-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# MF-03 Fusion, abstention and C2PA

## Goal

Combine calibrated signals and abstain when the evidence is insufficient.

## Acceptance

Missing provenance alone never yields a verdict of manipulation.

## Not in scope

No public accusation and no automatic sanction.

## Depends on

- [MF-02](MF-02-image-and-audio-baselines.md)

## Features

| Feature | Title | Depends on |
|---|---|---|
| [MF-03-01](../features/MF-03-01-c2pa-provenance.md) | C2PA validation and trust status | [MF-01-03](../features/MF-01-03-transformation-history.md) |
| [MF-03-02](../features/MF-03-02-calibration.md) | Calibration per channel | [MF-02-04](../features/MF-02-04-video-aggregation.md) |
| [MF-03-03](../features/MF-03-03-late-fusion.md) | Late fusion with missingness mask | [MF-03-01](../features/MF-03-01-c2pa-provenance.md), [MF-03-02](../features/MF-03-02-calibration.md) |
| [MF-03-04](../features/MF-03-04-three-versions-demo.md) | Demo with original, compressed copy and documented edit | [MF-03-03](../features/MF-03-03-late-fusion.md), [MF-03-05](../features/MF-03-05-command-line.md) |
| [MF-03-05](../features/MF-03-05-command-line.md) | Use cases and command line | [MF-03-03](../features/MF-03-03-late-fusion.md), [RK-02-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-02-06-cli.md) |
| [MF-03-06](../features/MF-03-06-http-api.md) | HTTP API for cases and reports | [MF-03-05](../features/MF-03-05-command-line.md), [RK-06-01](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-06-01-http-api.md) |

## Source

The epic comes from [chapter 12](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/12-backlog.md) of the guide. Section 7 of the [lab guide](../../source/MediaForensicsLab.md) confirms its prerequisite, deliverable and acceptance.
