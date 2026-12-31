# Source material

These files are the archived German input of this repository and stay unchanged. The English documents are the working version and take precedence when both differ.

| File | Origin | SHA-256 |
|---|---|---|
| [08-mediaforensicslab.md](08-mediaforensicslab.md) | Chapter 8 of the guide "Fünf KI-Forschungsprojekte mit einer gemeinsamen Benchmark-Plattform" of 31 December 2026 | Complete guide `b6fb6d849da2819807729a7e2cb287003ad2d63674134e996d9f1aa9925327ba` |
| [MediaForensicsLab.md](MediaForensicsLab.md) | Lab guide "MediaForensicsLab · Forschungs- und Implementierungsleitfaden" of 31 December 2026 | This file `147a9d8624eabeeb0280289fbe6861307996e9f5588e559fc87e5915362d0ed9` |

The documents call the first one the guide and the second one the lab guide. The chapters of the guide that concern all repositories are in [ResearchKit](https://github.com/BenBotsch/ResearchKit/tree/develop/docs/source).

## Where the lab guide went

| Section | Content | Working version |
|---|---|---|
| 1 | Goal, first demo, detectors, benchmark, measurement plan, interface | Same text as chapter 8. [README](../../README.md), [architecture](../architecture/overview.md), [experiments](../research/experiments.md) |
| 2 | Transfer study, M0 to M5, operating point, reference test, base rate, product limits | [Transfer study](../research/transfer-study.md) |
| 2 | Domain records | [Architecture](../architecture/overview.md#domain-records) |
| 3 | Boundaries, layout, modules, ports, use of ResearchKit | [Architecture](../architecture/overview.md) |
| 3 | Design patterns | [ResearchKit architecture](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/overview.md) |
| 3 | Use cases, applications and workflows | [MF-01-04](../planning/features/MF-01-04-package-scaffold.md), [MF-03-05](../planning/features/MF-03-05-command-line.md), [MF-03-06](../planning/features/MF-03-06-http-api.md), [MF-04-05](../planning/features/MF-04-05-benchmark-and-release-workflows.md) |
| 4 | Study plan `mf-pilot-001` | [Transfer study](../research/transfer-study.md#study-plan) |
| 4 | Shared data model, metric format, API, CLI, MCP, run states, SQL | [ResearchKit data contracts](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/data-contracts.md) |
| 5 | Fair comparison, suites, statistics, new methods | [ResearchKit benchmarks](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/benchmarking.md) |
| 5 | Review of new papers and register fields | [ResearchKit register process](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/research/register-process.md), entries in the [register](../research/register.md) |
| 6 | Operating profiles, threat model, CI/CD, observability, recovery | [ResearchKit operations](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/operations-and-security.md) |
| 7 | Epics MF-01 to MF-04 and the first issue | [Backlog](../planning/backlog.md) |
| 7 | Instructions for coding agents | [AGENTS.md](../../AGENTS.md) |
| 7 | Definition of done, report template | [Definition of done](../planning/definition-of-done.md), [report template](../research/report-template.md) |

The proposed first issue has the ID MF-01-01 and the title "Validate source groups and decoder failure states". The backlog already splits this content, and existing IDs never change. `shared_origin` is covered by `derivatives_grouped` in MF-01-01, `corrupt_asset` by `damaged_file` in MF-01-02 and `missing_manifest` by the test of the same name in MF-03-01. The evidence `test_report`, `fixture_manifest` and `limitations` is listed as artifacts of MF-01-01. The proposed labels are `type:feature`, `scope:mediaforensicslab` and `priority:high`. The planning files use `p1` for this priority, and no labels were created on GitHub.

## Open differences

The maintainer has not decided these points yet. The feature that is affected first has to settle them.

| Topic | Lab guide | Current repository | First affected |
|---|---|---|---|
| Fixtures | `data/fixtures/` | `data/synthetic_examples/` | MF-01-03 |
| Adapters | `adapters/ffmpeg/`, `adapters/c2pa_sdk/` | `adapters/decoder.py`, `adapters/c2pa.py` | MF-01-02 |
| Strategies | Adapters and entry points | `plugins/baseline/`, `plugins/candidate/` | MF-02-01 |

## Settled differences

The maintainer decided these points on 2026-12-31. The archived guides keep their original wording.

| Topic | Lab guide | Decision |
|---|---|---|
| Protocol folder | `protocols/forensics.transfer/v1/` | `protocols/detection/v1/`, which follows the rule `protocols/<task>/v1/` |
| Group field | `origin_cluster` in records and study plan, `origin_group` in the example report | `origin_cluster` everywhere, because a group covers originals, identities and derivatives |
| Duration of an asset | `duration_ms` is a field of `Asset` | `duration_ms` belongs to the result of the decoder in MF-01-02, because it depends on the decoder revision |
