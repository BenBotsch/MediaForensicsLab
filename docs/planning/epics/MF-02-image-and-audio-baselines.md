---
id: MF-02
title: "Image and audio baselines"
status: planned
priority: p1
depends_on: [MF-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# MF-02 Image and audio baselines

## Goal

Measure single signals with classical methods before larger models are used.

## Acceptance

Errors are reported per source, codec and language with their denominators.

## Not in scope

Frame level and video level are never mixed.

## Depends on

- [MF-01](MF-01-origin-and-import.md)

## Features

| Feature | Title | Depends on |
|---|---|---|
| [MF-02-01](../features/MF-02-01-image-baseline.md) | Image baseline from frequency and noise statistics | [MF-01-03](../features/MF-01-03-transformation-history.md) |
| [MF-02-02](../features/MF-02-02-audio-baseline.md) | Audio baseline from cepstral features | [MF-01-03](../features/MF-01-03-transformation-history.md) |
| [MF-02-03](../features/MF-02-03-learned-detectors.md) | Learned image and audio detectors | [MF-02-01](../features/MF-02-01-image-baseline.md), [MF-02-02](../features/MF-02-02-audio-baseline.md) |
| [MF-02-04](../features/MF-02-04-video-aggregation.md) | Video scores with temporal aggregation | [MF-02-03](../features/MF-02-03-learned-detectors.md) |
| [MF-02-05](../features/MF-02-05-metadata-control.md) | Control with metadata alone | [MF-01-03](../features/MF-01-03-transformation-history.md) |

## Source

The epic comes from [chapter 12](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/12-backlog.md) of the guide. Section 7 of the [lab guide](../../source/MediaForensicsLab.md) confirms its prerequisite, deliverable and acceptance.
