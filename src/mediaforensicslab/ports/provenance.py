"""Check of the provenance of an unchanged file."""

from typing import Protocol

from mediaforensicslab.domain.asset import Asset
from mediaforensicslab.domain.provenance import ProvenanceCheck


class ProvenancePort(Protocol):
    """Validator of provenance manifests."""

    def verify(self, asset: Asset, path: str) -> ProvenanceCheck:
        """Check the original below the media folder before anything else is done with it."""
        ...
