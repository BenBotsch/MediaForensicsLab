"""Statement about the provenance of an unchanged file."""

from dataclasses import dataclass
from enum import StrEnum


class ManifestState(StrEnum):
    """State of the provenance manifest. MF-03-01 adds the states of a real validator."""

    NOT_CHECKED = "not_checked"


@dataclass(frozen=True, slots=True)
class ProvenanceCheck:
    """Result for one original. It never says that a file was manipulated.

    Attributes:
        manifest_state: What is known about the manifest.
        validator_version: Validator that looked at the file, or `None` if there was none.
    """

    manifest_state: ManifestState
    validator_version: str | None

    def to_json(self) -> dict[str, object]:
        """Return the JSON form."""
        return {
            "manifest_state": self.manifest_state.value,
            "validator_version": self.validator_version,
        }
