"""Access to untrusted media."""

from typing import Protocol

from mediaforensicslab.domain.asset import Asset, Decoding, Picture, Sound


class Decoder(Protocol):
    """Decoder that treats each file as untrusted."""

    def windows(self, asset: Asset, path: str, length_ms: int) -> Decoding:
        """Decode a file and divide its length into windows without gaps.

        The caller only passes assets that the inventory does not block.

        Args:
            asset: Documented file. Its digest must match the file.
            path: Path below the media folder.
            length_ms: Length of a window. The last one may be shorter.

        Raises:
            DecodeError: If the file is not decoded for any reason.
            ValueError: If the length is not positive.
        """
        ...

    def content(self, asset: Asset, path: str) -> Picture | Sound:
        """Decode a file and return its pixels or samples with the steps that led to them.

        The same rules as for `windows` apply.

        Raises:
            DecodeError: If the file is not decoded for any reason.
        """
        ...
