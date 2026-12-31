"""Stand-in until MF-03-01 adds a validator."""

from mediaforensicslab.domain.asset import Asset
from mediaforensicslab.domain.provenance import ManifestState, ProvenanceCheck


class NoValidator:
    """States that nobody checked the provenance, which is not the same as a missing manifest."""

    def verify(self, asset: Asset, path: str) -> ProvenanceCheck:
        """Return the same state for every file. The file is not opened."""
        return ProvenanceCheck(ManifestState.NOT_CHECKED, None)
