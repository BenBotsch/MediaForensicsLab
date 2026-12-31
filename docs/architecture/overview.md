# Architecture

MediaForensicsLab is a modular monolith with one exception. Decoding runs in an isolated worker from the start, because media files are untrusted input. Contracts, runner, statistics and calibration come from ResearchKit.

## Report format

[fixture-19-web.json](../../data/synthetic_examples/fixture-19-web.json) shows a report. Raw scores carry the label `raw` and are not probabilities. A channel without a usable signal names its reason, and the claim has its own state.

## Processing

1. Rights and origin are documented per original. The unchanged file is checked for provenance first. Normalised copies are stored separately with their transformation history.
2. The decoder runs in an isolated worker with limits for CPU, memory, runtime, pixels and frames. Only supported input is accepted, and referenced URLs are not fetched automatically.
3. Connected groups of the same originals and identities are formed before frames are extracted. Only existing authorised group IDs are used.
4. Audio and image scores are aggregated per origin. The fusion model is fitted on out-of-fold scores of the training data. Calibration and threshold use separate development data. A missing channel is never treated as a probability of zero.
5. Insufficient quality, an unknown modality or strong disagreement lead to abstention with a reason.

## Interface

A timeline shows supported time windows, quality warnings and expandable evidence. Three tests protect the separation of statements. Removing the metadata of an otherwise identical file must not turn the result into manipulated. A correctly documented edited image must keep editing and truth of the content apart. A silent audio track must produce an explained missing value.
