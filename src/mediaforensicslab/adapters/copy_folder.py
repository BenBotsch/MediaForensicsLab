"""Storage of copies in a folder of their own."""

import os
import re
from hashlib import file_digest
from pathlib import Path
from tempfile import NamedTemporaryFile

from bb_contracts import Digest

_NAME = re.compile(r"[a-z0-9]+(?:[._-][a-z0-9]+)*")


class CopyFolder:
    """Folder of copies next to the originals, which are only opened for reading."""

    def __init__(self, originals: Path, copies: Path) -> None:
        self._originals = originals.resolve()
        self._copies = copies.resolve()
        if self._copies.is_relative_to(self._originals) or self._originals.is_relative_to(
            self._copies
        ):
            raise ValueError("originals and copies need separate folders")

    def original_digest(self, path: str) -> Digest:
        """Return the digest of an original. See `mediaforensicslab.ports.copies.CopyStore`."""
        with (self._originals / path).open("rb") as file:
            return Digest(file_digest(file, "sha256").hexdigest())

    def save(self, name: str, content: bytes) -> None:
        """Store a copy. See `mediaforensicslab.ports.copies.CopyStore`."""
        if not _NAME.fullmatch(name):
            raise ValueError(f"invalid name of a copy: {name!r}")
        self._copies.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=self._copies, delete=False) as file:
            temporary = Path(file.name)
            try:
                file.write(content)
                file.close()
                os.replace(temporary, self._copies / name)
            except BaseException:
                file.close()
                temporary.unlink(missing_ok=True)
                raise
