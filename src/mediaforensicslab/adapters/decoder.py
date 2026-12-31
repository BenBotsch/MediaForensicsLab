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

from bb_contracts import CaseId

from mediaforensicslab.domain.asset import (
    Asset,
    Channel,
    DecodeError,
    DecodeFailure,
    Decoding,
    Window,
)

WORKER = ("-m", "mediaforensicslab.adapters.decoder_worker")

_MAX_REPLY = 4096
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
        reply = self._run(asset.asset_id, content)
        try:
            return self._decoding(asset.asset_id, reply, length_ms)
        except (ValueError, TypeError, KeyError, RecursionError):
            # The cause stays out, because it would quote the worker.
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

    def _run(self, asset_id: CaseId, content: bytes) -> bytes:
        """Return the reply of a worker that ended normally."""
        limits = self._limits
        numbers = (limits.memory, limits.cpu, limits.pixels, limits.samples)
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
                reply = process.stdout.read(_MAX_REPLY + 1)
                if len(reply) > _MAX_REPLY:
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
        data = json.loads(reply)
        if "reason" in data:
            raise DecodeError(asset_id, DecodeFailure(data["reason"]), _text(data["detail"]))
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


def _text(value: object) -> str:
    if not isinstance(value, str) or not _TEXT.fullmatch(value):
        raise ValueError("invalid text")
    return value
