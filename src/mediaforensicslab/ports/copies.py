"""Export of decoded media and storage of the copies."""

from typing import Protocol

from bb_contracts import Digest

from mediaforensicslab.domain.asset import ExportPath, Picture, Sound, Step


class Exporter(Protocol):
    """Post-processing that does not know which class a medium belongs to."""

    def export(self, content: Picture | Sound, path: ExportPath) -> tuple[bytes, tuple[Step, ...]]:
        """Return the file of the copy and the steps that follow those of the decoder.

        Raises:
            ExportError: If the medium exceeds a limit of the export.
        """
        ...


class CopyStore(Protocol):
    """Read access to the originals and write access to the separate copies."""

    def original_digest(self, path: str) -> Digest:
        """Return the digest of an original as it is stored now."""
        ...

    def save(self, name: str, content: bytes) -> None:
        """Store a copy completely or not at all. A copy with the same name is replaced."""
        ...
