# Experiments

## Hypothesis

A calibrated fusion of the available channels is more reliable on an unknown generator family than the best single signal at the same target false positive rate.

## Detectors and data

| Track | Classical baseline | Candidates | Data and control groups |
|---|---|---|---|
| Image | DCT, wavelet and noise statistics with SVM | ConvNeXt, ViT, frozen CLIP or DINO features | Permitted originals and edits, same export path per class |
| Audio | LFCC or MFCC with GMM or logistic regression | AASIST, wav2vec 2.0, WavLM | [ASVspoof 5](https://arxiv.org/abs/2502.08857), separate speakers and methods |
| Video | Frame scores with median and quantiles | Temporal CNN, video transformer, synchronisation features | [FaceForensics++](https://github.com/ondyari/FaceForensics), Celeb-DF and DFDC after an access check |
| Fusion | Mean of calibrated available channels | Logistic late fusion with missingness mask, cross-attention | [BabelFake](https://arxiv.org/abs/2610.06339), external media |
| Origin | Standard-compliant validator | Manifest chain, trust status and editing history | [C2PA](https://c2pa.org/faqs/), own fixtures with and without credentials |
| Claims | BM25 and display of sources | GraphRAGLab, cross-encoder and NLI | [FEVER](https://fever.ai/), SciFact, reviewed counterexamples |

One generator family is held back for the test. Genuine recordings with resampling, screenshot, re-encoding, noise and a missing audio channel are tested as well. All classes are post-processed in the same way as far as possible.

## Measurement plan

The primary metric is the true positive rate at a target false positive rate that is fixed on the validation set, for example 1 percent. The test report states the false positive rate that was actually reached with its interval. With 100 genuine examples, a single false alarm already equals one percentage point, so rare false alarms need much larger independent negative sets.

Secondary metrics are AUPRC with class share, AUROC, equal error rate for audio, Brier score, risk-coverage, share of unfounded warnings, results per codec and language and cost per media minute. Frame level and video level are not mixed.

## Transfer study

The [transfer study](transfer-study.md) separates the effects of generator, source, compression and missing channels. It also defines how the threshold is chosen.

## External test

[DeepfakeBench](https://github.com/SCLBD/DeepfakeBench) offers a basis for comparison. [Deepfake-Eval-2024](https://arxiv.org/abs/2503.02857) reports considerable losses under real conditions of distribution. A separate study evaluates the same frozen model internally and externally after rights and possible overlaps have been checked. The published numbers are no expected result of this project.
