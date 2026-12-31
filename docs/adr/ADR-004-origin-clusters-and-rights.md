# ADR-004 Origin clusters and blocked media

Status: accepted

Date: 2026-12-31

## Context

The guide demands connected groups of originals, identities and derivatives, and it blocks media without documented rights. It does not say how a cluster gets its name, whether a blocked file still connects others or when a cluster covers almost the whole dataset.

## Decision

- A cluster is a connected component over parents, authorised groups and files with the same digest. A group must be listed in the inventory with its source, and no group is derived from the content of a file.
- The smallest identifier among the originals names the cluster.
- A file is blocked without a documented origin, without a rights record that permits every use of the dataset or without a known state of consent. Derivatives of a blocked file are blocked as well.
- A blocked file still connects the files around it.
- A cluster with at least 80 percent of the usable media is reported as a limitation. It does not stop the import.
- All usable media of one dataset share one licence, because the manifest of ResearchKit states exactly one.

## Consequences

A file with two originals merges their clusters, so a clean separation can cost many independent groups. A new original with a smaller identifier renames its cluster. This changes the digest, and an older split is then rejected. The limit of 80 percent is a convention and was not derived from data.

The check trusts the inventory. A missing relation between two files is not noticed unless the files are identical.

## Origin

The rules on groups and rights come from chapters 4 and 8 of the guide. The details were chosen during MF-01-01. The maintainer confirmed them on 2026-12-31.
