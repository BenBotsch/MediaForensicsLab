# ADR-007 Export path and transformation history

Status: accepted

Date: 2026-12-31

## Context

The guide demands normalised copies with a transformation history and the same post-processing for all classes. It does not name the steps, their settings or what happens to transparency, orientation and unusual formats. The decoder of [ADR-006](ADR-006-decoder-worker.md) returned only the length of a file.

## Decision

- The worker also returns raw pixels or samples when the caller asks for them. The parent checks their exact length and encodes the copy itself. A worker that was taken over can falsify the content, but it cannot pass on a malformed file.
- One export path applies to all media of a dataset, whatever class they belong to. It has no default, because each protocol has to choose and freeze its own path.
- Each copy goes through every step, also when a step changes nothing.

| Medium | Steps |
|---|---|
| Picture | Decode, apply the orientation from the metadata, convert to RGB with 8 bits, scale the longer side to a fixed length with Lanczos, encode as JPEG with 4:2:0 or as PNG |
| Sound | Decode, average all channels, resample with a polyphase filter, encode as WAV with one channel of 16 bits |

- Transparent pixels are laid on white. The history names this background.
- Grey pictures with more than 8 bits are refused, because Pillow would cut off their values.
- Metadata and colour profiles are not copied, and the colours are not converted.
- Source rates from 1,000 to 768,000 hertz are accepted.
- The provenance check runs first and on the unchanged file. Until MF-03-01, its state is `not_checked`, which differs from a missing manifest.
- A copy keeps the cluster of its original. The copies are listed in their history and not in the inventory, so the digest of the dataset and the split stay valid.
- A usable file without a copy is listed with its reason.
- The export uses NumPy and SciPy. The worker does not load them.

## Consequences

Enlarging small pictures and resampling change traces that a detector may need. The same path for all classes removes differences of the container and of the last encoding. It does not remove traces of earlier compression, so the control with metadata alone (MF-02-05) and the separate effects (MF-04-04) are still needed.

The bytes of a copy are reproducible with the versions that its history names. An update of Pillow, NumPy or SciPy can change them, and the example copies are then written again. PNG files also differ between systems, because the wheels of Pillow for Windows and Linux use different versions of zlib. A one-time comparison of one picture and three sounds gave equal JPEG and WAV files on Windows and Linux.

Colours of a picture with a wide colour profile shift. Pillow reduces colour pictures with 16 bits per channel to 8 bits without a note in the history. Unreadable orientation data count as upright.

The limits of the rates and of the side are conventions and were not derived from data.

## Origin

The order of the provenance check, the separate copies and the same post-processing come from chapter 8 of the guide. The other details were chosen during MF-01-03, and the maintainer confirmed them on 2026-12-31.
