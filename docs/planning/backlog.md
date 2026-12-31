# Backlog

This file lists all features of MediaForensicsLab. The feature files contain scope, acceptance criteria and tests. [MF-01-04](features/MF-01-04-package-scaffold.md) and [MF-01-01](features/MF-01-01-origin-groups.md) are done. The next feature is [MF-01-02](features/MF-01-02-isolated-decoder.md), which waits for its CI run. [MF-01-03](features/MF-01-03-transformation-history.md) is implemented locally and keeps the status `planned` until then.

`ready` means that all dependencies are done. `idea` means that the feature needs a separate decision before it is planned. The order within an epic follows the dependencies. Dependencies between features are binding, those between epics give orientation. The [roadmap](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/roadmap.md) shows the order across all repositories.

## [MF-01](epics/MF-01-origin-and-import.md) Origin groups and isolated import

Accept only media with documented rights and keep all derivatives of one original together.

| Feature | Title | Status | Priority | Depends on |
|---|---|---|---|---|
| [MF-01-01](features/MF-01-01-origin-groups.md) | Rights, origin and group manifest | done | p1 | MF-01-04, RK-01-06 |
| [MF-01-02](features/MF-01-02-isolated-decoder.md) | Isolated decoder with resource limits | review | p1 | MF-01-01 |
| [MF-01-03](features/MF-01-03-transformation-history.md) | Normalised copies with transformation history | planned | p1 | MF-01-02, RK-02-06 |
| [MF-01-04](features/MF-01-04-package-scaffold.md) | Package scaffold with CI on Windows and Linux | done | p1 | none |

## [MF-02](epics/MF-02-image-and-audio-baselines.md) Image and audio baselines

Measure single signals with classical methods before larger models are used.

| Feature | Title | Status | Priority | Depends on |
|---|---|---|---|---|
| [MF-02-01](features/MF-02-01-image-baseline.md) | Image baseline from frequency and noise statistics | planned | p1 | MF-01-03 |
| [MF-02-02](features/MF-02-02-audio-baseline.md) | Audio baseline from cepstral features | planned | p1 | MF-01-03 |
| [MF-02-03](features/MF-02-03-learned-detectors.md) | Learned image and audio detectors | planned | p1 | MF-02-01, MF-02-02 |
| [MF-02-04](features/MF-02-04-video-aggregation.md) | Video scores with temporal aggregation | planned | p1 | MF-02-03 |
| [MF-02-05](features/MF-02-05-metadata-control.md) | Control with metadata alone | planned | p1 | MF-01-03 |

## [MF-03](epics/MF-03-fusion-and-provenance.md) Fusion, abstention and C2PA

Combine calibrated signals and abstain when the evidence is insufficient.

| Feature | Title | Status | Priority | Depends on |
|---|---|---|---|---|
| [MF-03-01](features/MF-03-01-c2pa-provenance.md) | C2PA validation and trust status | planned | p2 | MF-01-03 |
| [MF-03-02](features/MF-03-02-calibration.md) | Calibration per channel | planned | p2 | MF-02-04 |
| [MF-03-03](features/MF-03-03-late-fusion.md) | Late fusion with missingness mask | planned | p2 | MF-03-01, MF-03-02 |
| [MF-03-04](features/MF-03-04-three-versions-demo.md) | Demo with original, compressed copy and documented edit | planned | p2 | MF-03-03, MF-03-05 |
| [MF-03-05](features/MF-03-05-command-line.md) | Use cases and command line | planned | p2 | MF-03-03, RK-02-06 |
| [MF-03-06](features/MF-03-06-http-api.md) | HTTP API for cases and reports | idea | p3 | MF-03-05, RK-06-01 |

## [MF-04](epics/MF-04-external-transfer.md) External transfer and claim check

Find out whether a detector remains reliable with unknown generators.

| Feature | Title | Status | Priority | Depends on |
|---|---|---|---|---|
| [MF-04-01](features/MF-04-01-held-out-generator.md) | Held-out generator family | planned | p2 | MF-03-03 |
| [MF-04-02](features/MF-04-02-external-evaluation.md) | Internal and external evaluation of one frozen model | planned | p2 | MF-04-01 |
| [MF-04-03](features/MF-04-03-claim-check.md) | Independent claim check | planned | p2 | MF-03-04 |
| [MF-04-04](features/MF-04-04-separate-effects.md) | Separate effects of generator, source and compression | planned | p2 | MF-04-01, MF-04-02 |
| [MF-04-05](features/MF-04-05-benchmark-and-release-workflows.md) | Benchmark and release workflows | idea | p3 | MF-04-02, RK-03-04 |

## Dependencies on other repositories

| Feature | Repository | Title |
|---|---|---|
| [RK-01-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-06-schema-export-and-compatibility.md) | ResearchKit | Schema export with valid, invalid and older examples |
| [RK-02-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-02-06-cli.md) | ResearchKit | Command line for validate, run and compare |
| [RK-03-04](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-03-04-release-and-rollback.md) | ResearchKit | Release process with rollback |
| [RK-06-01](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-06-01-http-api.md) | ResearchKit | HTTP API for studies, runs and reviews |
