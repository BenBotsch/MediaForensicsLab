# Data card

The repository contains eleven [constructed patterns](data/synthetic_examples/media/README.md) of 16 by 16 grey values under the MIT licence. They show no person and only check the mechanics. Each pattern has a [normalised copy](data/synthetic_examples/copies/README.md) that names its transformations. Their manifest and report are in `data/manifests/`. `data/synthetic_examples/fixture-19-web.json` is a constructed report without an underlying file.

| Source | Planned use | Open before use |
|---|---|---|
| Own recordings | Originals, copies and documented edits | Rights and consent per original |
| ASVspoof 5 | Audio | Licence, speaker separation |
| FaceForensics++, Celeb-DF, DFDC | Video | Access terms, permitted use |
| BabelFake, Deepfake-Eval-2024 | External evaluation | Access terms, overlaps |
| FEVER, SciFact | Claim check | Licence, revision, hash |

A source stays blocked until its manifest records origin, licence, permitted use and digest. The [inventory](docs/adr/ADR-004-origin-clusters-and-rights.md) also blocks each file without documented rights, together with its derivatives.
