"""Result of decoding one file and the reasons why a file is not decoded."""

from dataclasses import dataclass
from enum import StrEnum

from bb_contracts import CaseId


class Channel(StrEnum):
    """Channel of a medium that is scored on its own."""

    VISUAL = "visual"
    AUDIO = "audio"


class DecodeFailure(StrEnum):
    """Reason why a file has no windows. None of them says anything about manipulation."""

    PATH = "path"
    CHANGED = "changed"
    UNSUPPORTED = "unsupported"
    DAMAGED = "damaged"
    LIMIT = "limit"
    DENIED = "denied"
    CRASHED = "crashed"


class DecodeError(Exception):
    """A file was not decoded.

    Attributes:
        asset_id: File that was requested.
        reason: Kind of the failure.
        detail: Exceeded limit or a short technical hint. It never quotes the file.
    """

    def __init__(self, asset_id: CaseId, reason: DecodeFailure, detail: str) -> None:
        super().__init__(f"{asset_id}: {reason.value} ({detail})")
        self.asset_id = asset_id
        self.reason = reason
        self.detail = detail


@dataclass(frozen=True, slots=True)
class Window:
    """Time span of one channel, including `start_ms` and excluding `end_ms`.

    A picture has no duration. It is the span from 0 to 1 without a sample rate (ADR-006).
    """

    asset_id: CaseId
    channel: Channel
    start_ms: int
    end_ms: int
    sample_rate: int | None
    decode_revision: str

    def __post_init__(self) -> None:
        if not 0 <= self.start_ms < self.end_ms:
            raise ValueError(f"invalid window: {self.start_ms} to {self.end_ms}")


@dataclass(frozen=True, slots=True)
class Decoding:
    """Decoded length of one file with its windows.

    Attributes:
        asset_id: Decoded file.
        duration_ms: Decoded length in whole milliseconds, rounded down.
        decode_revision: Decoder with the versions that the result depends on.
        windows: Windows in the order of their start.
    """

    asset_id: CaseId
    duration_ms: int
    decode_revision: str
    windows: tuple[Window, ...]

    def __post_init__(self) -> None:
        for window in self.windows:
            if window.asset_id != self.asset_id:
                raise ValueError(f"window of another asset: {window.asset_id}")
            if window.decode_revision != self.decode_revision:
                raise ValueError(f"window of another revision: {window.decode_revision}")
            if window.end_ms > self.duration_ms:
                raise ValueError(f"the window ends at {window.end_ms} after {self.duration_ms}")
