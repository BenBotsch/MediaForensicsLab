---
id: MF-01-02
title: "Isolated decoder with resource limits"
epic: MF-01
status: review
priority: p1
owner: unassigned
depends_on: [MF-01-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# MF-01-02 Isolated decoder with resource limits

Epic [MF-01](../epics/MF-01-origin-and-import.md) Origin groups and isolated import

## Goal

Treat each file as untrusted from the start.

## Scope

- Separate worker without network access
- Limits for CPU, memory, runtime, pixels, frames, size and paths
- List of supported formats
- Port `Decoder.windows` that yields `Window` records with asset_id, channel, start_ms, end_ms, sample_rate and decode_revision
- `Decoding` record with asset_id, duration_ms and decode_revision

## Not in scope

The limits of the epic apply.

## Acceptance

- [x] A damaged file leads to a controlled error
- [x] A file that exceeds a limit is stopped and reported
- [x] Window bounds are half-open and lie within the decoded length

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `damaged_file`
- `oversized_file`
- `no_network`
- `path_traversal`
- `window_within_source`

## Expected artifacts

- `src/mediaforensicslab/adapters/decoder.py`

## Depends on

- [MF-01-01](MF-01-01-origin-groups.md) Rights, origin and group manifest

## Source

[Chapter 8](../../source/08-mediaforensicslab.md), [chapter 11](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/11-operations.md) of the guide and [sections 2, 3 and 7](../../source/MediaForensicsLab.md) of the lab guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Scope, acceptance and tests extended from sections 2, 3 and 7 of the lab guide.
- 2026-12-31: `duration_ms` moved here from the `Asset` record of MF-01-01 by decision of the maintainer.
- 2026-12-31: MF-01-01 is done, so this feature is `ready`.
- 2026-12-31: The maintainer chose PNG, JPEG and WAV as first formats and the audit hook of Python as barrier to the network on Windows. PGM and PPM are supported as well, because the constructed patterns use PGM.
- 2026-12-31: Domain records, port, adapter and worker added. The tests failed before the module existed. The worker is a file of its own in `src/mediaforensicslab/adapters/decoder_worker.py`, so that it loads nothing of the parent. The status is `review`, because CI has not run yet and ADR-006 is not confirmed.
- 2026-12-31: All checks passed with Pillow 13.0.0 on Windows 11 with Python 3.12 (116 tests, 4 skipped, because they need Linux) and on Ubuntu 22.04 with Python 3.12 and 3.13 (120 tests each). Linux on aarch64 was not tested.
- 2026-12-31: Negative findings. Pillow 12.3.0 was chosen first and had 43 known vulnerabilities, so version 13 is required now. It still contains CVE-2026-137940, which the worker cannot reach. A WAV file with a very low sample rate produced millions of windows in the parent, so their number is limited. A Python warning opened a source file and made readable files fail, so warnings are off in the worker. A failed lock was reported as a damaged file and now counts as a crash of the worker.
- 2026-12-31: A one-time probe on Windows with 600 randomly damaged files ended in 274 decoded files and 326 controlled errors. Two JPEG files and one PNG file with 50 million pixels were decoded with the default limits. The script is not part of the repository, so these numbers are no published result.
- 2026-12-31: Known limits. The audit hook does not stop native code on Windows. The caller has to pass only media that the inventory does not block. The worker returns the length and no pixels or samples, so the features that need content must extend the reply.
- 2026-12-31: No change in ResearchKit is needed. Model card, baseline and migration do not apply, because there is no model and no earlier version.
- 2026-12-31: The maintainer accepted ADR-006. The CI run is still open.
