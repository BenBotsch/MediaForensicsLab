"""Decoder that hands each file to a new worker process without rights.

The parent never parses a medium. It checks path, size and digest, passes the bytes on and
treats the reply of the worker as untrusted as well.
"""

import json
import os
import re
import subprocess
import sys
from dataclasses import asdict, dataclass
from hashlib import sha256
from pathlib import Path
from threading import Event, Timer
from typing import Any

from bb_contracts import CaseId

from mediaforensicslab.domain.asset import (
    Asset,
    Channel,
    DecodeError,
    DecodeFailure,
    Decoding,
    Picture,
    Sound,
    Step,
    Window,
)

WORKER = ("-m", "mediaforensicslab.adapters.decoder_worker")

_MAX_REPLY = 4096
_INVALID = (ValueError, TypeError, KeyError, RecursionError)
_TEXT = re.compile(r"[ -~]{1,200}")
# Python needs this variable to start on Windows. Nothing else is passed on.
_ENVIRONMENT = ("SYSTEMROOT",)
# SIGXCPU on Linux and STATUS_QUOTA_EXCEEDED from the job object on Windows.
_CPU_EXCEEDED = 0xC0000044 if sys.platform == "win32" else -24


@dataclass(frozen=True, slots=True)
class Limits:
    """Limits for one file. The defaults are conventions and were not measured (ADR-006).

    Attributes:
        size: Bytes of the file.
        pixels: Width times height.
        samples: Audio samples over all channels.
        windows: Windows of one file. A low sample rate makes a small file very long.
        memory: Bytes that the worker may allocate, including the interpreter.
        cpu: Seconds of processor time.
        runtime: Seconds until the worker is stopped, including its start.
    """

    size: int = 64 * 2**20
    pixels: int = 50_000_000
    samples: int = 50_000_000
    windows: int = 100_000
    memory: int = 2**30
    cpu: int = 20
    runtime: int = 30

    def __post_init__(self) -> None:
        for name, value in asdict(self).items():
            if value < 1:
                raise ValueError(f"the limit {name} is not positive")


class IsolatedDecoder:
    """Decoder for PNG, JPEG, PGM, PPM and WAV files below one folder."""

    def __init__(self, folder: Path, limits: Limits | None = None) -> None:
        self._folder = folder.resolve()
        self._limits = limits or Limits()

    def windows(self, asset: Asset, path: str, length_ms: int) -> Decoding:
        """Decode a file. See `mediaforensicslab.ports.decoder.Decoder`."""
        if length_ms < 1:
            raise ValueError("the length of a window is not positive")
        content = self._read(asset, path)
        reply = self._run(asset.asset_id, content, 0)
        try:
            return self._decoding(asset.asset_id, reply, length_ms)
        except _INVALID:
            # The cause stays out, because it would quote the worker.
            raise DecodeError(asset.asset_id, DecodeFailure.CRASHED, "invalid reply") from None

    def content(self, asset: Asset, path: str) -> Picture | Sound:
        """Decode a file. See `mediaforensicslab.ports.decoder.Decoder`."""
        content = self._read(asset, path)
        # The samples of a WAV file never need more space than the file itself.
        most = max(3 * self._limits.pixels, len(content))
        header, _, data = self._run(asset.asset_id, content, most).partition(b"\n")
        try:
            return self._content(asset.asset_id, header, data)
        except _INVALID:
            raise DecodeError(asset.asset_id, DecodeFailure.CRASHED, "invalid reply") from None

    def _read(self, asset: Asset, path: str) -> bytes:
        try:
            target = (self._folder / path).resolve(strict=True)
            if not target.is_relative_to(self._folder) or not target.is_file():
                raise ValueError
            with target.open("rb") as file:
                content = file.read(self._limits.size + 1)
        except (OSError, ValueError):
            detail = "not a readable file below the media folder"
            raise DecodeError(asset.asset_id, DecodeFailure.PATH, detail) from None
        if len(content) > self._limits.size:
            raise DecodeError(asset.asset_id, DecodeFailure.LIMIT, "size")
        if sha256(content).hexdigest() != str(asset.sha256):
            raise DecodeError(asset.asset_id, DecodeFailure.CHANGED, "digest")
        return content

    def _run(self, asset_id: CaseId, content: bytes, most: int) -> bytes:
        """Return the reply of a worker that ended normally.

        With `most` above zero, the reply contains up to that many bytes of pixels or samples.
        """
        limits = self._limits
        numbers = (limits.memory, limits.cpu, limits.pixels, limits.samples, int(most > 0))
        with subprocess.Popen(
            [sys.executable, "-I", *WORKER, *map(str, numbers)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            env={name: os.environ[name] for name in _ENVIRONMENT if name in os.environ},
        ) as process:
            assert process.stdin is not None
            assert process.stdout is not None
            expired = Event()

            def stop() -> None:
                expired.set()
                process.kill()

            timer = Timer(limits.runtime, stop)
            timer.start()
            try:
                try:
                    process.stdin.write(content)
                    process.stdin.close()
                except OSError:
                    pass  # The worker ended early. Its exit code tells why.
                reply = process.stdout.read(_MAX_REPLY + most + 1)
                if len(reply) > _MAX_REPLY + most:
                    process.kill()
                    raise DecodeError(asset_id, DecodeFailure.CRASHED, "invalid reply")
                code = process.wait()
            finally:
                timer.cancel()
        if expired.is_set():
            raise DecodeError(asset_id, DecodeFailure.LIMIT, "runtime")
        if code == _CPU_EXCEEDED:
            raise DecodeError(asset_id, DecodeFailure.LIMIT, "cpu")
        if code != 0:
            raise DecodeError(asset_id, DecodeFailure.CRASHED, f"exit code {code}")
        return reply

    def _decoding(self, asset_id: CaseId, reply: bytes, length_ms: int) -> Decoding:
        data = _header(asset_id, reply)
        channel = Channel(data["channel"])
        duration, rate = data["duration_ms"], data["sample_rate"]
        revision = _text(data["decode_revision"])
        if channel is Channel.VISUAL:
            valid = duration == 1 and rate is None
        else:
            valid = type(duration) is int and type(rate) is int and duration > 0 and rate > 0
            valid = valid and duration * rate <= self._limits.samples * 1000
        if not valid:
            raise ValueError("impossible length")
        if duration > length_ms * self._limits.windows:
            raise DecodeError(asset_id, DecodeFailure.LIMIT, "windows")
        return Decoding(
            asset_id,
            duration,
            revision,
            tuple(
                Window(asset_id, channel, start, min(start + length_ms, duration), rate, revision)
                for start in range(0, duration, length_ms)
            ),
        )

    def _content(self, asset_id: CaseId, reply: bytes, payload: bytes) -> Picture | Sound:
        data = _header(asset_id, reply)
        revision = _text(data["decode_revision"])
        source: dict[str, str | int | None] = {"format": _text(data["format"])}
        if Channel(data["channel"]) is Channel.AUDIO:
            rate, channels, bits, frames = (
                _count(data[name]) for name in ("sample_rate", "channels", "bits", "frames")
            )
            if frames * channels > self._limits.samples:
                raise ValueError("too many samples")
            if len(payload) * 8 != frames * channels * bits:
                raise ValueError("impossible length")
            source |= {"sample_rate": rate, "channels": channels, "bits": bits, "frames": frames}
            return Sound(rate, channels, bits, payload, (Step("decode", source, revision),))
        width, height = _count(data["width"]), _count(data["height"])
        orientation, background = data["orientation"], data["background"]
        if width * height > self._limits.pixels:
            raise ValueError("too many pixels")
        if type(orientation) is not int or orientation not in range(1, 9):
            raise ValueError("impossible orientation")
        if background not in {None, "white"}:
            raise ValueError("unknown background")
        source |= {
            "mode": _text(data["mode"]),
            "width": _count(data["source_width"]),
            "height": _count(data["source_height"]),
        }
        steps = (
            Step("decode", source, revision),
            Step("orient", {"orientation": orientation}, revision),
            Step("convert", {"mode": "RGB", "bits": 8, "background": background}, revision),
        )
        return Picture(width, height, payload, steps)


def _header(asset_id: CaseId, reply: bytes) -> dict[str, Any]:
    """Return the statements of the worker or raise the failure that it reports."""
    if len(reply) > _MAX_REPLY:
        raise ValueError("the header is too long")
    data = json.loads(reply)
    if not isinstance(data, dict):
        raise ValueError("not an object")
    if "reason" in data:
        raise DecodeError(asset_id, DecodeFailure(data["reason"]), _text(data["detail"]))
    return data


def _count(value: object) -> int:
    if type(value) is not int or value < 1:
        raise ValueError("invalid number")
    return value


def _text(value: object) -> str:
    if not isinstance(value, str) or not _TEXT.fullmatch(value):
        raise ValueError("invalid text")
    return value
