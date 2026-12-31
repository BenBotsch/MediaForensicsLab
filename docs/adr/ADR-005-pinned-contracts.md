# ADR-005 Contracts of ResearchKit from a pinned commit

Status: accepted

Date: 2026-12-31

## Context

MF-01-01 needs the dataset and split manifests of `bb-research-contracts`. Version 0.1.0 is tagged in ResearchKit, but PyPI returned 404 for the package on 2026-12-31. The architecture asks for published wheels instead of relative paths.

## Decision

The package requires `bb-research-contracts==0.1.0`. Until the release is on PyPI, uv installs it from the commit of the tag `v0.1.0`, as LexReason does. The domain may import `bb_contracts`, because the package contains only data types and has no dependencies. Every other package outside the standard library stays forbidden there.

## Consequences

A fresh clone gets the same contracts without an account. The installation needs access to GitHub. A plain `pip install` of the wheel fails until version 0.1.0 is on PyPI, so the wheel test takes the contracts from the lockfile. pip-audit skips this package, because it has no entry in the vulnerability database. After the release, the source entry is removed and the lockfile is renewed.

## Origin

The decision follows ADR-005 of LexReason. The maintainer confirmed it for this repository on 2026-12-31.
