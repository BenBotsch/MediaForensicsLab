"""Make normalised copies of all usable media on one export path."""

from collections.abc import Mapping
from dataclasses import dataclass
from hashlib import sha256

from bb_contracts import CaseId, Digest

from mediaforensicslab.domain.asset import (
    Asset,
    Channel,
    Copy,
    CopyHistory,
    DecodeError,
    ExportError,
    ExportPath,
    Inventory,
    Picture,
)
from mediaforensicslab.ports.copies import CopyStore, Exporter
from mediaforensicslab.ports.decoder import Decoder
from mediaforensicslab.ports.provenance import ProvenancePort


class OriginalChangedError(Exception):
    """An original differs from the inventory after the copies were made."""


@dataclass(frozen=True, slots=True)
class MakeCopies:
    """Use case that checks each original, copies it and records every transformation.

    Attributes:
        provenance: Validator that sees the unchanged file first.
        decoder: Isolated decoder.
        exporter: Post-processing.
        store: Folder of the copies.
    """

    provenance: ProvenancePort
    decoder: Decoder
    exporter: Exporter
    store: CopyStore

    def run(
        self, inventory: Inventory, paths: Mapping[CaseId, str], export_path: ExportPath
    ) -> CopyHistory:
        """Make a copy of all usable media on one export path.

        Blocked media are never opened. A file that cannot be decoded or exported is listed
        with its reason and does not stop the others.

        Args:
            inventory: Documented media.
            paths: Path of each file below the media folder. Blocked files may be missing.
            export_path: Post-processing for all media.

        Raises:
            ValueError: If a usable file has no path, a path belongs to no file or the
                identifier of a copy is taken.
            OriginalChangedError: If an original changed during the run.
        """
        known = {entry.asset_id for entry in inventory.entries}
        usable = inventory.usable
        if not {asset.asset_id for asset in usable} <= paths.keys() <= known:
            raise ValueError("the paths do not fit the inventory")
        names = {export_path.copy_id(asset.asset_id) for asset in usable}
        if taken := sorted(map(str, names & known)):
            raise ValueError(f"the identifier of a copy is taken: {taken[0]!r}")

        copies: list[Copy] = []
        failures: dict[CaseId, str] = {}
        for asset in usable:
            try:
                copies.append(self._copy(asset, paths[asset.asset_id], export_path))
            except DecodeError as error:
                failures[asset.asset_id] = f"{error.reason.value} ({error.detail})"
            except ExportError as error:
                failures[asset.asset_id] = f"limit ({error})"
        for copy in copies:
            if self.store.original_digest(paths[copy.original_id]) != copy.original_sha256:
                raise OriginalChangedError(str(copy.original_id))
        return CopyHistory(inventory.digest, export_path, tuple(copies), failures)

    def _copy(self, asset: Asset, path: str, export_path: ExportPath) -> Copy:
        check = self.provenance.verify(asset, path)
        content = self.decoder.content(asset, path)
        data, steps = self.exporter.export(content, export_path)
        visual = isinstance(content, Picture)
        copy_id = export_path.copy_id(asset.asset_id)
        file = f"{copy_id}.{export_path.picture.suffix if visual else 'wav'}"
        self.store.save(file, data)
        return Copy(
            copy_id=copy_id,
            file=file,
            sha256=Digest(sha256(data).hexdigest()),
            original_id=asset.asset_id,
            original_sha256=asset.sha256,
            export_path=export_path.digest,
            channel=Channel.VISUAL if visual else Channel.AUDIO,
            provenance=check,
            steps=(*content.steps, *steps),
        )
