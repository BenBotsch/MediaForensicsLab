# Architecture

MediaForensicsLab is a modular monolith with one exception. Decoding runs in an isolated worker from the start, because media files are untrusted input. Contracts, runner, statistics and calibration come from ResearchKit.

```mermaid
flowchart TD
    UI["React or CLI"] --> UC["Use cases"]
    UC --> DOM["Domain logic"]
    UC --> PORT["Domain ports"]
    IMP["Adapters and strategies"] --> PORT
    BOOT["Composition root"] --> IMP
    BOOT --> UC
    UC --> RK["ResearchKit contracts"]
    DOM --> RK
    RUN["Benchmark runner"] --> UC
    RUN --> SC["Separate scorer with references"]
```

The arrows show dependencies. The domain stays independent of interface, databases, model vendors and network. It uses the data types of the ResearchKit contracts ([ADR-005](../adr/ADR-005-pinned-contracts.md)). The runner hands immutable predictions to the scorer only after it has finished, and the model process has no access to the hidden references. No media enter central telemetry.

## Modules and ports

| Module | Port | First contract test | Feature |
|---|---|---|---|
| `asset` | `Decoder.windows` | A damaged file is isolated | [MF-01-02](../planning/features/MF-01-02-isolated-decoder.md) |
| `asset` | `Decoder.content`, `Exporter.export`, `CopyStore` | Originals stay unchanged, and all copies share one export path | [MF-01-03](../planning/features/MF-01-03-transformation-history.md) |
| `signal_window` | `Detector.score` | No time span lies outside the source | [MF-02-01](../planning/features/MF-02-01-image-baseline.md) |
| `provenance` | `ProvenancePort.verify` | A missing manifest yields an unknown status | [MF-03-01](../planning/features/MF-03-01-c2pa-provenance.md) |
| `fusion` | `Fusion.combine` | A channel without data gets no score of zero | [MF-03-03](../planning/features/MF-03-03-late-fusion.md) |

## Domain records

| Record | Fields | Invariant |
|---|---|---|
| Asset | asset_id, sha256, source, rights_ref, parent_ids, group_ids, origin_cluster | All derivatives stay in the same partition |
| Decoding | asset_id, duration_ms, decode_revision, windows | The duration belongs to one decoder revision |
| Window | asset_id, channel, start_ms, end_ms, sample_rate, decode_revision | Half-open bounds within the decoded length |
| Copy | copy_id, file, sha256, original_id, original_sha256, export_path, channel, provenance, steps | Every step is named, and the original keeps its digest |
| Signal | window_id, detector_rev, raw_score, quality, abstention_reason | Not evaluable is a state of its own |
| Calibration | channel_set, dev_split, calibrator_digest, frozen_threshold | No adjustment on test sources |
| ProvenanceCheck | manifest_state, validation, trust_policy, validator_version | Missing, invalid and untrusted are separate |
| Report | supported_channels, timestamps, decision, claim_review, reviewer | No automatic statement about identity or intent |

## Target layout

Directories are created by the feature that fills them.

```text
MediaForensicsLab/
  apps/{cli/,api/,web/}
  src/mediaforensicslab/
    domain/{asset/,signal_window/,provenance/,fusion/}
    application/{run_case.py,compare.py,export_report.py}
    ports/
    adapters/{ffmpeg/,c2pa_sdk/,audio_encoder/,vision_encoder/}
    bootstrap/
  protocols/detection/v1/{protocol.yaml,metrics.yaml,splits.json}
  data/{manifests/,fixtures/}
  research/{papers/,hypotheses/,ablations/,findings/}
  tests/{unit/,contracts/,integration/,regression/,e2e/}
  reports/{figures/,tables/,limitations.md}
  .github/workflows/{ci.yml,benchmark.yml,release.yml}
  pyproject.toml, uv.lock, MODEL_CARD.md
```

The layout follows the lab guide. Paths that differ from the current rules are listed as [open differences](../source/README.md#open-differences).

## Use of ResearchKit

The lab starts with `bb-research-contracts`, `bb-research-bench` and `bb-research-testkit`. The packages for artifacts, evidence and uncertainty are optional. The lab has its own lockfile and installs published wheels instead of relative paths. Until the first release, it takes the contracts from a pinned commit. A new strategy needs an approved [entry point](https://packaging.python.org/en/latest/specifications/entry-points/), an immutable ID, a version and a contract test. Nothing is imported from free user text.

Shared interfaces are Python protocols with typed input and results. Until the packages of ResearchKit are released, the contracts are tried out with local test doubles. The same contract test then runs against the double and the released implementation.

RemoteSensingVQA motivates a control without image content, and GraphRAGLab motivates the separate check of textual claims.

## Report format

[fixture-19-web.json](../../data/synthetic_examples/fixture-19-web.json) shows a report. Raw scores carry the label `raw` and are not probabilities. A channel without a usable signal names its reason, and the claim has its own state.

## Processing

1. Rights and origin are documented per original. The unchanged file is checked for provenance first. Normalised copies are stored separately with their [transformation history](../adr/ADR-007-export-path.md).
2. The decoder runs in an isolated worker with limits for CPU, memory, runtime, pixels and frames. Only [supported input](../adr/ADR-006-decoder-worker.md) is accepted, and referenced URLs are not fetched automatically.
3. Connected groups of the same originals and identities are formed before frames are extracted. Only existing authorised group IDs are used.
4. Audio and image scores are aggregated per origin. The fusion model is fitted on out-of-fold scores of the training data. Calibration and threshold use separate development data. A missing channel is never treated as a probability of zero.
5. Insufficient quality, an unknown modality or strong disagreement lead to abstention with a reason.

## Interface

A timeline shows supported time windows, quality warnings and expandable evidence. Three tests protect the separation of statements. Removing the metadata of an otherwise identical file must not turn the result into manipulated. A correctly documented edited image must keep editing and truth of the content apart. A silent audio track must produce an explained missing value.
