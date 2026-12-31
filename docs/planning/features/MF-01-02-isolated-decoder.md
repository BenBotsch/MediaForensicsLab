---
id: MF-01-02
title: "Isolated decoder with resource limits"
epic: MF-01
status: planned
priority: p1
owner: unassigned
depends_on: [MF-01-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# MF-01-02 Isolated decoder with resource limits

Epic [MF-01](../epics/MF-01-origin-and-import.md) Origin groups and isolated import

## Goal

Treat each file as untrusted from the start.

## Scope

- Separate worker without network access
- Limits for CPU, memory, runtime, pixels, frames, size and paths
- List of supported formats

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] A damaged file leads to a controlled error
- [ ] A file that exceeds a limit is stopped and reported

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `damaged_file`
- `oversized_file`
- `no_network`
- `path_traversal`

## Expected artifacts

- `src/mediaforensicslab/adapters/decoder.py`

## Depends on

- [MF-01-01](MF-01-01-origin-groups.md) Rights, origin and group manifest

## Source

[Chapter 8](../../source/08-mediaforensicslab.md), [chapter 11](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/11-operations.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
