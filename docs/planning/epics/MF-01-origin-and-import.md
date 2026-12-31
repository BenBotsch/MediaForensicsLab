---
id: MF-01
title: "Origin groups and isolated import"
status: planned
priority: p1
depends_on: [RK-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# MF-01 Origin groups and isolated import

## Goal

Accept only media with documented rights and keep all derivatives of one original together.

## Acceptance

Derivatives never appear in another split. Damaged input ends in a controlled way.

## Not in scope

No biometric identification of strangers and no automatic retrieval of referenced URLs.

## Depends on

- [RK-02](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/epics/RK-02-offline-runner.md)

## Features

| Feature | Title | Depends on |
|---|---|---|
| [MF-01-01](../features/MF-01-01-origin-groups.md) | Rights, origin and group manifest | [MF-01-04](../features/MF-01-04-package-scaffold.md), [RK-01-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-06-schema-export-and-compatibility.md) |
| [MF-01-02](../features/MF-01-02-isolated-decoder.md) | Isolated decoder with resource limits | [MF-01-01](../features/MF-01-01-origin-groups.md) |
| [MF-01-03](../features/MF-01-03-transformation-history.md) | Normalised copies with transformation history | [MF-01-02](../features/MF-01-02-isolated-decoder.md), [RK-02-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-02-06-cli.md) |
| [MF-01-04](../features/MF-01-04-package-scaffold.md) | Package scaffold with CI on Windows and Linux | none |

## Source

The epic comes from [chapter 12](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/12-backlog.md) of the guide. Section 7 of the [lab guide](../../source/MediaForensicsLab.md) confirms its prerequisite, deliverable and acceptance.
