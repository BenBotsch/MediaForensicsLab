# MediaForensicsLab

**Cross-generator media forensics with provenance checks, calibrated abstention and multimodal evidence reports.**

MediaForensicsLab examines whether a detector remains reliable with unknown generators. It reports source, technical editing, model signals and the claim about the content as separate statements, and it abstains when the evidence is insufficient.

> **Status.** This repository contains the plan, a check of rights, origin and groups with eleven constructed patterns, an isolated decoder for pictures and WAV files, normalised copies with their transformation history and one constructed report. There is no detector yet, and nothing has been measured.

## First demo

A released original, a compressed copy and a documented edit are shown side by side. Each entry gets separate statements on source, technical editing, model signals and claim. A missing statement of origin is no proof of manipulation, and a genuine image can be spread with a misleading claim.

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

## Limits

The project makes no public accusation and triggers no automatic sanction. It does not identify strangers biometrically and does not fetch referenced URLs without a controlled import.

## Documentation

- [Architecture](docs/architecture/overview.md)
- [Experiments](docs/research/experiments.md), [transfer study](docs/research/transfer-study.md) and [research register](docs/research/register.md)
- [Data card](DATA_CARD.md)
- [Backlog](docs/planning/backlog.md) with 4 epics and 20 features
- [Decisions](docs/adr/README.md)
- [All documents](docs/README.md)

Contracts, benchmark rules and the roadmap across all repositories live in [ResearchKit](https://github.com/BenBotsch/ResearchKit).

## Licence

The code is available under the [MIT licence](LICENSE). Datasets, models and papers keep their own terms.
