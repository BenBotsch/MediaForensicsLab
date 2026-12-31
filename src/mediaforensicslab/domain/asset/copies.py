"""Normalised copies, the export path that they share and their transformation history."""

from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass, replace
from typing import Literal

from bb_contracts import CaseId, Digest, digest_of

from mediaforensicslab.domain.asset.decoding import Channel
from mediaforensicslab.domain.asset.inventory import Asset
from mediaforensicslab.domain.provenance import ProvenanceCheck

SCHEMA = "copy-history@1"

# Every copy of a channel has exactly these steps, also when one of them changes nothing.
STEPS = {
    Channel.VISUAL: ("decode", "orient", "convert", "resample", "encode"),
    Channel.AUDIO: ("decode", "mix", "resample", "encode"),
}


class ExportError(Exception):
    """A decoded medium cannot take the export path. The message names the exceeded limit."""


@dataclass(frozen=True, slots=True)
class Step:
    """One transformation with everything that is needed to repeat it.

    Attributes:
        name: Kind of the transformation.
        parameters: Settings and the size of the result.
        tool: Software with its version.
    """

    name: str
    parameters: Mapping[str, str | int | None]
    tool: str

    def to_json(self) -> dict[str, object]:
        """Return the JSON form."""
        return {"name": self.name, "parameters": dict(self.parameters), "tool": self.tool}


@dataclass(frozen=True, slots=True)
class Picture:
    """Decoded picture with three bytes per pixel in the order red, green and blue."""

    width: int
    height: int
    pixels: bytes
    steps: tuple[Step, ...]

    def __post_init__(self) -> None:
        if min(self.width, self.height) < 1 or len(self.pixels) != self.width * self.height * 3:
            raise ValueError("the pixels do not fit the size of the picture")


@dataclass(frozen=True, slots=True)
class Sound:
    """Decoded sound with interleaved PCM samples as they are stored in a WAV file.

    Samples of 8 bits have no sign. All others are signed with the lowest byte first.
    """

    sample_rate: int
    channels: int
    bits: int
    samples: bytes
    steps: tuple[Step, ...]

    def __post_init__(self) -> None:
        if min(self.sample_rate, self.channels) < 1 or self.bits not in {8, 16, 24, 32}:
            raise ValueError("invalid form of the sound")
        if not self.samples or len(self.samples) % (self.channels * self.bits // 8):
            raise ValueError("the samples do not fit the form of the sound")


@dataclass(frozen=True, slots=True)
class PictureExport:
    """Target of all pictures.

    Attributes:
        side: Length of the longer side in pixels. Smaller pictures are enlarged.
        codec: Format of the copy.
        quality: Quality of JPEG from 1 to 95, and `None` for PNG.
    """

    side: int
    codec: Literal["jpeg", "png"]
    quality: int | None

    def __post_init__(self) -> None:
        if not 1 <= self.side <= 8192:
            raise ValueError(f"the side is not between 1 and 8192: {self.side}")
        if self.codec == "jpeg":
            valid = self.quality is not None and 1 <= self.quality <= 95
        else:
            valid = self.codec == "png" and self.quality is None
        if not valid:
            raise ValueError(f"invalid codec or quality: {self.codec!r}, {self.quality}")

    @property
    def suffix(self) -> str:
        """Ending of the file name."""
        return "jpg" if self.codec == "jpeg" else "png"


@dataclass(frozen=True, slots=True)
class SoundExport:
    """Target of all sounds, which become one channel of 16 bits in a WAV file."""

    sample_rate: int

    def __post_init__(self) -> None:
        if not 1000 <= self.sample_rate <= 192_000:
            raise ValueError(f"the rate is not between 1000 and 192000: {self.sample_rate}")


@dataclass(frozen=True, slots=True)
class ExportPath:
    """Post-processing that all media of a dataset share, whatever class they belong to.

    There is no default, because each protocol has to choose and freeze its own path.
    """

    id: str
    picture: PictureExport
    sound: SoundExport

    def __post_init__(self) -> None:
        CaseId(self.id)  # The name becomes a part of the identifier of each copy.

    def to_json(self) -> dict[str, object]:
        """Return the JSON form."""
        return {
            "id": self.id,
            "picture": {
                "side": self.picture.side,
                "codec": self.picture.codec,
                "quality": self.picture.quality,
            },
            "sound": {"sample_rate": self.sound.sample_rate},
        }

    @property
    def digest(self) -> Digest:
        """Fingerprint of all settings."""
        return digest_of(self.to_json())

    def copy_id(self, original: CaseId) -> CaseId:
        """Return the identifier of the copy of an original."""
        return CaseId(f"{original}.{self.id}")


@dataclass(frozen=True, slots=True)
class Copy:
    """Normalised copy of one unchanged file.

    Attributes:
        copy_id: Identifier of the copy.
        file: Name below the folder of the copies.
        sha256: Digest of the copy.
        original_id: File that the copy was made from.
        original_sha256: Digest of the unchanged file.
        export_path: Digest of the export path.
        channel: Channel that the copy contains.
        provenance: Result for the unchanged file. The copy has no metadata to check.
        steps: All transformations in their order.
    """

    copy_id: CaseId
    file: str
    sha256: Digest
    original_id: CaseId
    original_sha256: Digest
    export_path: Digest
    channel: Channel
    provenance: ProvenanceCheck
    steps: tuple[Step, ...]

    def asset(self, original: Asset) -> Asset:
        """Return the copy as an asset in the cluster of its original.

        Raises:
            ValueError: If the copy was made from another file.
        """
        if (original.asset_id, original.sha256) != (self.original_id, self.original_sha256):
            raise ValueError(f"{self.copy_id}: {original.asset_id} is not the original")
        return replace(
            original,
            asset_id=self.copy_id,
            sha256=self.sha256,
            parent_ids=frozenset({original.asset_id}),
        )

    def to_json(self) -> dict[str, object]:
        """Return the JSON form."""
        return {
            "copy_id": str(self.copy_id),
            "file": self.file,
            "sha256": str(self.sha256),
            "original_id": str(self.original_id),
            "original_sha256": str(self.original_sha256),
            "export_path": str(self.export_path),
            "channel": self.channel.value,
            "provenance": self.provenance.to_json(),
            "steps": [step.to_json() for step in self.steps],
        }


@dataclass(frozen=True, slots=True)
class CopyHistory:
    """All copies of one dataset revision that were made on one export path.

    Attributes:
        dataset_digest: Digest of the inventory.
        export_path: Post-processing of every copy.
        copies: Copies in the order of their originals.
        failures: Usable originals without a copy, with the reason.
    """

    dataset_digest: Digest
    export_path: ExportPath
    copies: tuple[Copy, ...]
    failures: Mapping[CaseId, str]

    def __post_init__(self) -> None:
        for copy in self.copies:
            if copy.export_path != self.export_path.digest:
                raise ValueError(f"{copy.copy_id}: made on another export path")
            if tuple(step.name for step in copy.steps) != STEPS[copy.channel]:
                raise ValueError(f"{copy.copy_id}: missing or unknown steps")
        counts = Counter([*(copy.original_id for copy in self.copies), *self.failures])
        if repeated := sorted(str(name) for name, count in counts.items() if count > 1):
            raise ValueError(f"an original appears twice: {repeated[0]!r}")

    def to_json(self) -> dict[str, object]:
        """Return the JSON form."""
        return {
            "schema": SCHEMA,
            "dataset_digest": str(self.dataset_digest),
            "export_path": self.export_path.to_json(),
            "copies": [copy.to_json() for copy in self.copies],
            "failures": {str(name): reason for name, reason in self.failures.items()},
        }
