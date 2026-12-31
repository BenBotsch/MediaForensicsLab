# Transfer study

The study asks which detectors keep their false positive rate on unknown sources and generators. Nothing in this file has been measured. The numbers are constructed examples.

[Deepfake Detection that Generalizes Across Benchmarks](https://arxiv.org/abs/2508.06248) describes an evaluation over 13 benchmarks. [Lightweight Audio Deepfake Detection](https://arxiv.org/abs/2612.41698) examines the transfer of small audio detectors. Both motivate a test that varies the origin of the dataset and the generation method separately. Model size is measured as a cost.

```mermaid
flowchart TD
    O["Original with rights record"] --> G["Form origin group"]
    G --> A["Original version"]
    G --> B["Permitted edit"]
    A --> C["Uniform export path"]
    B --> C
    C --> D["Windows with time reference"]
    D --> E["Aggregation per medium"]
    E --> F["Error rate per source and generator"]
```

## Experiments

| ID | Changed | Constant | Question | Feature |
|---|---|---|---|---|
| M0 | Metadata alone | Same split | Does a trivial baseline only recognise the export path? | [MF-02-05](../planning/features/MF-02-05-metadata-control.md) |
| M1 | Known and unknown generators | Source population as far as possible | How strong is the effect of a new generator? | [MF-04-04](../planning/features/MF-04-04-separate-effects.md) |
| M2 | External source | Known method, same processing | What is the role of the recording environment? | [MF-04-04](../planning/features/MF-04-04-separate-effects.md) |
| M3 | Compression of both classes | Identical pair of originals | How does the score shift? | [MF-04-04](../planning/features/MF-04-04-separate-effects.md) |
| M4 | Missing audio, silence or a sequence that is too short | Unchanged image track | Is the channel excluded correctly? | [MF-03-03](../planning/features/MF-03-03-late-fusion.md) |
| M5 | Calibrated fusion and strongest single channel | Same evaluable media | Does fusion add value at the same false alarm budget? | [MF-03-03](../planning/features/MF-03-03-late-fusion.md) |

The effects of generator and source cannot be identified when the two do not occur independently. The report shows the missing cells. M5 states both the common subset and the end-to-end coverage over all requested media.

## From raw values to the operating point

The baseline of the fusion is a weighted mean over the available channels $m$, which are calibrated separately. $w_m\geq0$ is the weight, $a_m$ marks availability and $s_m$ is the score.

$$
s=\frac{\sum_m a_mw_ms_m}{\sum_m a_mw_m},\qquad TPR=\frac{TP}{TP+FN},\qquad FPR=\frac{FP}{FP+TN}.
$$

Only channel patterns that were supported beforehand are permitted, and a denominator of zero leads to abstention. A fused value is not a calibrated probability without a further check. The remaining modalities may need other thresholds.

The threshold is the lowest admissible one within the false alarm budget on development data. Ties follow a fixed comparison rule.

```python
from math import isfinite, nextafter, inf

def fit_threshold(negative_dev, budget):
    xs = list(negative_dev)
    if not xs or not 0 <= budget < 1 or not all(isfinite(x) and 0 <= x <= 1 for x in xs):
        raise ValueError("invalid calibration")
    allowed = int(len(xs) * budget)
    pivot = sorted(xs, reverse=True)[allowed]
    return nextafter(pivot, inf)

def report(labels, scores, threshold):
    if not labels or len(labels) != len(scores) or set(labels) != {0, 1}:
        raise ValueError("need both classes and paired rows")
    if not isfinite(threshold) or not all(isfinite(x) and 0 <= x <= 1 for x in scores):
        raise ValueError("invalid score")
    def rate(c):
        hits = [s >= threshold for y, s in zip(labels, scores) if y == c]
        return sum(hits) / len(hits)
    return {"fpr": rate(0), "tpr": rate(1)}

tau = fit_threshold([0.2, 0.3, 0.3, 0.9], 0.25)
assert report([0, 0, 1, 1], [0.2, 0.4, 0.8, 0.3], tau) == {"fpr": 0.5, "tpr": 0.5}
```

The example runs under Python 3.12. Copy it into a file `demo.py` and call `python demo.py`, which prints nothing when the assertion holds.

The test shows a higher false positive rate on new data on purpose. The functions process evaluable media with complete labels only, so rejected and failed files are counted separately in the overall report. The threshold is stored with full precision, because rounding it down can change the result for identical scores.

## Base rate

Of 10,000 media, 100 are manipulated. A true positive rate of 90 percent and a false positive rate of 1 percent yield 90 correct and 99 false warnings. Only about 47.6 percent of the warnings are hits in this constructed example. Reports therefore state precision and the assumed prevalence as well.

## Study plan

This is a template. All symbolic IDs are resolved to real versions, rights and hashes before a run. Fixtures check the mechanics, while meaningful measurements need their own frozen development and test manifests.

```json
{
  "schema_version": "1.0",
  "study_id": "mf-pilot-001",
  "protocol": "forensics.transfer@1",
  "dataset": "mediaforensicslab-fixtures@1",
  "split": "origin_cluster@1",
  "group_key": "origin_cluster",
  "variants": [
    {"id": "visual", "revision": "1"},
    {"id": "late_fusion", "revision": "1"}
  ],
  "primary": "tpr_at_frozen_threshold@1",
  "direction": "max",
  "seeds": [17, 29, 43],
  "network": "disabled",
  "fixed": {
    "target_dev_fpr": 0.01,
    "threshold_source": "dev",
    "unit": "asset"
  }
}
```

## Limits

A public demo contains only own or explicitly authorised examples. No new personal deepfakes are created as test material. The system shows indications about one concrete artifact. A missing or invalid content credential can also result from a transformation by a platform.
