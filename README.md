<div align="center">

# MediaForensicsLab

**Cross-generator media forensics with provenance checks, calibrated abstention and multimodal evidence reports.**

[![CI](https://github.com/BenBotsch/MediaForensicsLab/actions/workflows/checks.yml/badge.svg?branch=develop)](https://github.com/BenBotsch/MediaForensicsLab/actions/workflows/checks.yml)
![Python 3.12](https://img.shields.io/badge/Python-3.12-3776ab?logo=python&logoColor=white)
![Media with documented rights](https://img.shields.io/badge/media-rights_documented-4b5563)
![No biometric identification](https://img.shields.io/badge/biometric_identification-none-4b5563)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[Results](#results) · [Limits](#limits) · [Documentation](docs/README.md) · [Portfolio](https://portfolio.bennybotsch.workers.dev/en/)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/banner-dark.svg">
  <img alt="The planned report in five steps: a provenance check of the unchanged file, decoding in an isolated worker, calibrated signals for each channel, a separate judgement of the claim and a report that abstains when the evidence is insufficient" src="docs/readme/banner.svg">
</picture>

</div>

MediaForensicsLab examines whether a detector remains reliable with unknown generators. It reports
source, technical editing, model signals and the claim about the content as separate statements, and
it abstains when the evidence is insufficient.

> **Status.** This repository contains the plan, a check of rights, origin and groups with eleven
> constructed patterns, an isolated decoder for pictures and WAV files, normalised copies with their
> transformation history and one constructed report. There is no detector yet, and nothing has been
> measured.

## Contents

- [Overview](#overview)
- [How it works](#how-it-works)
- [Installation](#installation)
- [Usage](#usage)
- [Results](#results)
- [Limits](#limits)
- [Project layout](#project-layout)
- [Development](#development)
- [License](#license)

## Overview

- **Separate statements.** Source, technical editing, model signals and the claim each get their own
  statement.
- **Abstention with a reason.** Insufficient quality, an unknown modality or strong disagreement lead
  to abstention.
- **No verdict from a gap.** Missing provenance alone never leads to a verdict of manipulation.
- **Untrusted input.** Media files are decoded in an isolated worker with limits, and referenced URLs
  are not fetched automatically.
- **Raw stays raw.** Raw scores are never called probabilities.

| Part | Where |
|---|---|
| Inventory of rights, origin and groups | `src/mediaforensicslab/domain/asset/inventory.py` |
| Isolated decoder | `src/mediaforensicslab/adapters/decoder.py` and `decoder_worker.py` |
| Normalised copies with their history | `src/mediaforensicslab/application/copies.py` |
| Constructed media and their copies | `data/synthetic_examples/` |
| Constructed report | `data/synthetic_examples/fixture-19-web.json` |
| Report format and processing | [docs/architecture/overview.md](docs/architecture/overview.md) |
| Detectors and measurement plan | [docs/research/experiments.md](docs/research/experiments.md) |

## How it works

### Planned first demo

A released original, a compressed copy and a documented edit are shown side by side. Each entry gets
separate statements on source, technical editing, model signals and claim. A missing statement of
origin is no proof of manipulation, and a genuine image can be spread with a misleading claim.

```mermaid
flowchart TD
    A["Released medium"] --> B["Isolated decoding"]
    A --> C["C2PA and origin"]
    B --> D["Image and video windows"]
    B --> E["Audio and synchronisation"]
    D --> F["Calibrated signals"]
    E --> F
    T["Claim as separate input"] --> G["Sources and counter-evidence"]
    C --> H["Multi-part review report"]
    F --> H
    G --> H
```

### Planned processing

1. Rights and origin are documented for each original, and the unchanged file is checked for
   provenance first.
2. An isolated worker decodes the file with limits for CPU, memory, runtime, pixels and frames.
3. Originals and identities that belong together are grouped before any frame is extracted.
4. Scores are aggregated per origin and fused late. Calibration and threshold use separate
   development data, and a missing channel is never treated as a probability of zero.
5. The report abstains with a reason when the evidence is insufficient.

Parts of the first three steps exist today. The inventory records rights, origin and groups and checks
a frozen split against the origin clusters. The worker decodes PNG, JPEG, PGM, PPM and WAV files,
each file in a new process ([ADR-006](docs/adr/ADR-006-decoder-worker.md)). The export then writes a
normalised copy of each usable file and names every transformation
([ADR-007](docs/adr/ADR-007-export-path.md)). No provenance validator exists yet, so the history
records `not_checked`, which differs from a missing manifest. Scores, calibration and the report with
abstention are still open.

## Installation

The project needs [uv](https://docs.astral.sh/uv/), which installs Python 3.12 and the locked
packages. One of them, `bb-research-contracts`, comes from the
[ResearchKit](https://github.com/BenBotsch/ResearchKit) repository at a pinned commit, so the first
installation needs Git and access to GitHub.

```sh
git clone https://github.com/BenBotsch/MediaForensicsLab.git
cd MediaForensicsLab
uv sync --frozen
```

The decoder runs on Windows and Linux and refuses every other system.

## Usage

**Tests.** They check among other things that the constructed report abstains with a reason, that the
decoder keeps its limits and that the committed copies are current.

```sh
uv run --frozen pytest
```

**Constructed media.** The command compares the manifest, the report, the split and the copies with
the inventory and prints the number of usable media and origin clusters. Without `--check` it writes
these files again.

```sh
uv run --frozen python scripts/build_fixtures.py --check
```

```text
11 usable media in 4 clusters
```

**Constructed report.** The command prints the one report that shows what an answer of the system
will look like.

```sh
uv run --frozen python -m json.tool data/synthetic_examples/fixture-19-web.json
```

## Results

There is no detector yet, so there are no results. A value is published only with a reproducible
command and a result file. The experiments define these metrics, and none of them has been measured.

| Metric | Definition | Value |
|---|---|---|
| True positive rate at a fixed false positive rate | Primary metric, the target rate is fixed on the validation set, for example 1 percent | not measured |
| Reached false positive rate | Rate on the test set with its interval | not measured |
| AUPRC, AUROC and equal error rate | AUPRC with the class share, equal error rate for audio | not measured |
| Brier score and risk coverage | Quality of the calibrated scores and of the abstention | not measured |
| Unfounded warnings and cost | Share of unfounded warnings, results per codec and language, cost per media minute | not measured |

With 100 genuine examples, a single false alarm already equals one percentage point, so rare false
alarms need much larger independent sets of genuine media.

The constructed report shows what an answer looks like. It has no underlying media file.

| Statement | Content |
|---|---|
| Provenance | No manifest, trust unknown |
| Visual signal | Raw score 0.67 from 2.0 to 4.0 seconds |
| Audio signal | Insufficient duration |
| Claim | Not assessed |
| Decision | Abstain because of insufficient supported channels |

## Limits

The project makes no public accusation and triggers no automatic sanction. It does not identify
strangers biometrically and does not fetch referenced URLs without a controlled import.

The only media in the repository are
[eleven constructed patterns](data/synthetic_examples/media/README.md) and their copies. They check
mechanics and are no test set for a detector. The sources in the [data card](DATA_CARD.md) stay
blocked until a manifest records origin, licence, permitted use and digest.

The worker is weaker on Windows than on Linux, because the audit hook that protects it on Windows does
not stop native code. Foreign media therefore belong on Linux, where only x86_64 has been tested. The
default limits of the decoder are conventions and were not derived from data.

## Project layout

```text
src/mediaforensicslab/    inventory, decoder, normalised copies and their ports
data/synthetic_examples/  constructed media, their copies and one report
data/manifests/           dataset manifest and report of the constructed media
protocols/                frozen split of the constructed media
tests/                    package, report and planning checks
scripts/                  fixture build and planning check
docs/                     architecture, decisions, planning, research and this README's banner
```

## Development

```sh
uv run --frozen ruff check .
uv run --frozen ruff format --check .
uv run --frozen mypy
uv run --frozen pytest
uv run --frozen python scripts/validate_planning.py
uv run --frozen python scripts/build_fixtures.py --check
```

CI runs these checks on Ubuntu and Windows, audits the locked packages and tests the wheel in a fresh
environment. Work happens on `develop`, `main` receives releases, and
[CONTRIBUTING.md](CONTRIBUTING.md) describes the steps. The documentation covers the
[architecture](docs/architecture/overview.md), the [experiments](docs/research/experiments.md), the
[transfer study](docs/research/transfer-study.md), the
[research register](docs/research/register.md), the [data card](DATA_CARD.md), the
[backlog](docs/planning/backlog.md) with 4 epics and 20 features and the
[decisions](docs/adr/README.md). Contracts, benchmark rules and the roadmap across all repositories
live in [ResearchKit](https://github.com/BenBotsch/ResearchKit). Rules for contributors and coding
agents are in [AGENTS.md](AGENTS.md).

## License

The code is available under the [MIT license](LICENSE). Datasets, models and papers keep their own
terms.
