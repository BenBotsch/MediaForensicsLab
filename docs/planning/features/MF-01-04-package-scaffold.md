---
id: MF-01-04
title: "Package scaffold with CI on Windows and Linux"
epic: MF-01
status: ready
priority: p1
owner: unassigned
depends_on: []
created_at: 2026-12-31
updated_at: 2026-12-31
---

# MF-01-04 Package scaffold with CI on Windows and Linux

Epic [MF-01](../epics/MF-01-origin-and-import.md) Origin groups and isolated import

## Goal

Provide an installable package before the first domain code.

## Scope

- `pyproject.toml` for Python 3.12 and a committed `uv.lock`
- `src/mediaforensicslab/` with an importable package
- CI with formatting, lint, types, import boundaries and tests on Windows and Ubuntu
- Job that builds the wheel and installs it in a fresh environment
- Actions pinned to full commit SHAs and the default permission `contents: read`

## Not in scope

Domain records, ports and adapters belong to the features that use them. The limits of the epic apply as well.

## Acceptance

- [ ] A fresh clone installs from the lockfile and runs the tests on a CPU without a private key
- [ ] The built wheel can be imported outside the checkout
- [ ] The domain package imports no vendor SDK, and CI checks this

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `wheel_installs_in_fresh_environment`
- `import_boundaries`

## Expected artifacts

- `pyproject.toml`
- `uv.lock`
- `src/mediaforensicslab/`
- `.github/workflows/`

## Depends on

No dependencies.

## Source

[Sections 3, 6 and 7](../../source/MediaForensicsLab.md) of the lab guide.

## History

- 2026-12-31: Created from the lab guide. No implementation and no measurement yet.
