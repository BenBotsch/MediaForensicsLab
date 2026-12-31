---
id: MF-01-04
title: "Package scaffold with CI on Windows and Linux"
epic: MF-01
status: done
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

- [x] A fresh clone installs from the lockfile and runs the tests on a CPU without a private key
- [x] The built wheel can be imported outside the checkout
- [x] The domain package imports no vendor SDK, and CI checks this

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
- 2026-12-31: Package, lockfile, import check, wheel test and CI jobs added. The status is `review`, because the workflow has not run on GitHub yet. The third criterion stays open until then.
- 2026-12-31: Both tests failed before the package existed. An export of the staged files without an environment then installed from the lockfile and passed all 21 tests on Windows 11 with Python 3.12 and 3.13. The same files passed lint, format, types and all 21 tests in a Linux container with Python 3.12. An added `import c2pa` in the domain made `import_boundaries` fail. pip-audit found no known vulnerability, and actionlint found no problem.
- 2026-12-31: Hatchling builds a wheel without any module and reports no error when the source folder is missing. Only the installation test notices this.
- 2026-12-31: Known limits. The import check reads import statements in `domain/` and does not see dynamic imports. It allows the whole standard library, including network and database modules. The build backend is limited to a version range and is not part of the lockfile. CI does not test Python 3.13.
- 2026-12-31: No effect on ResearchKit. The package has no runtime dependency, and MF-01-01 adds the contracts. The points of the definition of done on demo, baseline, data, results, migration and model card do not apply, because the scaffold contains no function, data or model.
- 2026-12-31: The [first CI run](https://github.com/BenBotsch/MediaForensicsLab/actions/runs/53038456093) of commit e94f47b passed on Ubuntu 24.04 and Windows 2025 with 21 tests each, and the wheel job passed. The third criterion is met and the status is `done`.
