"""Untrusted files end in windows or in a controlled error, never in a crash of the caller."""

import io
import struct
import subprocess
import sys
import wave
import zlib
from hashlib import sha256
from pathlib import Path

import pytest
from bb_contracts import CaseId, Digest, GroupId
from PIL import Image

from mediaforensicslab.adapters import decoder as adapter
from mediaforensicslab.adapters.decoder import IsolatedDecoder, Limits
from mediaforensicslab.domain.asset import (
    Asset,
    Channel,
    DecodeError,
    DecodeFailure,
    Decoding,
    Inventory,
    Window,
)
from mediaforensicslab.ports.decoder import Decoder

MEDIA = Path(__file__).resolve().parent.parent / "data/synthetic_examples/media"


def asset(content: bytes) -> Asset:
    return Asset(
        asset_id=CaseId("a"),
        sha256=Digest(sha256(content).hexdigest()),
        source=None,
        rights_ref=None,
        parent_ids=frozenset(),
        group_ids=frozenset(),
        origin_cluster=GroupId("a"),
    )


def decode(
    folder: Path, content: bytes, limits: Limits | None = None, length_ms: int = 1000
) -> Decoding:
    (folder / "file").write_bytes(content)
    decoder: Decoder = IsolatedDecoder(folder, limits or Limits())
    return decoder.windows(asset(content), "file", length_ms)


def failure(folder: Path, content: bytes, limits: Limits | None = None) -> DecodeError:
    with pytest.raises(DecodeError) as error:
        decode(folder, content, limits)
    return error.value


def picture(kind: str, mode: str = "RGB") -> bytes:
    target = io.BytesIO()
    Image.effect_noise((40, 30), 50).convert(mode).save(target, kind)
    return target.getvalue()


def sound(samples: int, rate: int = 8000, channels: int = 1) -> bytes:
    target = io.BytesIO()
    with wave.open(target, "wb") as file:
        file.setnchannels(channels)
        file.setsampwidth(2)
        file.setframerate(rate)
        file.writeframes(bytes(2 * channels * samples))
    return target.getvalue()


def chunk(name: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data))


def black_png(side: int) -> bytes:
    """Return a small file that needs one byte of memory per pixel after decoding."""

    rows = zlib.compress(bytes((side // 8 + 1) * side), 1)
    header = struct.pack(">IIBBBBB", side, side, 1, 0, 0, 0, 0)
    parts = chunk(b"IHDR", header) + chunk(b"IDAT", rows) + chunk(b"IEND", b"")
    return b"\x89PNG\r\n\x1a\n" + parts


def animation() -> bytes:
    target = io.BytesIO()
    frames = [Image.new("L", (4, 4), value) for value in (0, 255)]
    frames[0].save(target, "PNG", save_all=True, append_images=frames[1:])
    return target.getvalue()


@pytest.mark.parametrize(
    ("kind", "libraries"), [("PNG", ["zlib"]), ("JPEG", ["libjpeg_turbo"]), ("PPM", [])]
)
def test_picture_is_one_window(tmp_path: Path, kind: str, libraries: list[str]) -> None:
    found = decode(tmp_path, picture(kind))
    assert found.duration_ms == 1
    # Another library would make the revision depend on the system without a reason.
    tools = [tool.partition("-")[0] for tool in found.decode_revision.split()]
    assert tools == ["isolated", "pillow", *libraries]
    assert found.windows == (
        Window(CaseId("a"), Channel.VISUAL, 0, 1, None, found.decode_revision),
    )


def test_warning_does_not_stop_a_readable_file(tmp_path: Path) -> None:
    # Pillow warns about the empty animation. Python would open a source file to print that.
    content = picture("PNG")
    end_of_header = 33
    empty = chunk(b"acTL", bytes(8))
    found = decode(tmp_path, content[:end_of_header] + empty + content[end_of_header:])
    assert found.duration_ms == 1


def test_all_fixtures_are_decoded() -> None:
    inventory = Inventory.from_json((MEDIA / "inventory.json").read_text(encoding="utf-8"))
    for item in inventory.usable:
        found = IsolatedDecoder(MEDIA).windows(item, f"{item.asset_id}.pgm", 1000)
        assert found.asset_id == item.asset_id


@pytest.mark.parametrize(
    ("samples", "expected"),
    [
        (20_000, [(0, 1000), (1000, 2000), (2000, 2500)]),
        (16_000, [(0, 1000), (1000, 2000)]),
        # The last sample does not fill a millisecond, so no window may include it.
        (8_001, [(0, 1000)]),
    ],
)
def test_window_within_source(
    tmp_path: Path, samples: int, expected: list[tuple[int, int]]
) -> None:
    found = decode(tmp_path, sound(samples, channels=2))
    assert [(item.start_ms, item.end_ms) for item in found.windows] == expected
    assert found.duration_ms == expected[-1][1]
    assert {item.sample_rate for item in found.windows} == {8000}
    assert {item.channel for item in found.windows} == {Channel.AUDIO}


@pytest.mark.parametrize(("start", "end"), [(-1, 5), (5, 5), (6, 5), (0, 11)])
def test_window_outside_the_source_is_rejected(start: int, end: int) -> None:
    with pytest.raises(ValueError, match="window"):
        Decoding(CaseId("a"), 10, "r", (Window(CaseId("a"), Channel.AUDIO, start, end, 8000, "r"),))


@pytest.mark.parametrize(
    ("window", "message"),
    [
        (Window(CaseId("b"), Channel.AUDIO, 0, 5, 8000, "r"), "asset"),
        (Window(CaseId("a"), Channel.AUDIO, 0, 5, 8000, "other"), "revision"),
    ],
)
def test_foreign_window_is_rejected(window: Window, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        Decoding(CaseId("a"), 10, "r", (window,))


def test_window_length_must_be_positive(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="length"):
        decode(tmp_path, sound(8000), length_ms=0)


@pytest.mark.parametrize(
    "content",
    [
        picture("PNG")[:-200],
        picture("JPEG")[:300],
        picture("PPM")[:-1],
        picture("PNG").replace(b"IDAT", b"IDAX", 1),
        b"\x89PNG\r\n\x1a\n",
        b"\xff\xd8\xff" + bytes(100),
        sound(8000)[:-100],
        sound(8000)[:30],
        sound(0),
        # The rate is zero.
        sound(8000)[:24] + bytes(4) + sound(8000)[28:],
    ],
    ids=[
        "png-cut",
        "jpeg-cut",
        "ppm-cut",
        "png-chunk",
        "png-empty",
        "jpeg-empty",
        "wav-cut",
        "wav-header",
        "wav-silent",
        "wav-rate",
    ],
)
def test_damaged_file(tmp_path: Path, content: bytes) -> None:
    assert failure(tmp_path, content).reason is DecodeFailure.DAMAGED


@pytest.mark.parametrize(
    "content", [b"", b"GIF89a" + bytes(50), b"RIFF\0\0\0\0AVI " + bytes(50), b"%PDF-1.7"]
)
def test_other_format_is_rejected(tmp_path: Path, content: bytes) -> None:
    assert failure(tmp_path, content).reason is DecodeFailure.UNSUPPORTED


@pytest.mark.parametrize(
    ("content", "limits", "detail"),
    [
        (picture("PNG"), Limits(size=100), "size"),
        (picture("PNG"), Limits(pixels=1199), "pixels"),
        (sound(8000, channels=2), Limits(samples=15_999), "samples"),
        (animation(), Limits(), "frames"),
        (black_png(16_000), Limits(pixels=10**9, memory=200 * 2**20), "memory"),
    ],
    ids=["size", "pixels", "samples", "frames", "memory"],
)
def test_oversized_file(tmp_path: Path, content: bytes, limits: Limits, detail: str) -> None:
    error = failure(tmp_path, content, limits)
    assert (error.reason, error.detail) == (DecodeFailure.LIMIT, detail)


def test_number_of_windows_is_limited(tmp_path: Path) -> None:
    # One sample per second turns a few bytes into minutes.
    content = sound(100, rate=1)
    error = failure(tmp_path, content, Limits(windows=99))
    assert (error.reason, error.detail) == (DecodeFailure.LIMIT, "windows")
    assert len(decode(tmp_path, content, Limits(windows=100)).windows) == 100


def test_file_at_the_limit_is_accepted(tmp_path: Path) -> None:
    content = picture("PNG")
    decode(tmp_path, content, Limits(size=len(content), pixels=1200))
    decode(tmp_path, sound(8000, channels=2), Limits(samples=16_000))


LOCK = "from mediaforensicslab.adapters import decoder_worker as w; w.lock_down(2**29, 1); "


@pytest.mark.parametrize(
    ("code", "limits", "expected"),
    [
        ("import time; time.sleep(60)", Limits(runtime=1), (DecodeFailure.LIMIT, "runtime")),
        (LOCK + "\nwhile True: pass", Limits(), (DecodeFailure.LIMIT, "cpu")),
        ("print('x' * 10**6)", Limits(), (DecodeFailure.CRASHED, "invalid reply")),
        ("print('[]')", Limits(), (DecodeFailure.CRASHED, "invalid reply")),
        ("import os; os._exit(3)", Limits(), (DecodeFailure.CRASHED, "exit code 3")),
        # A worker that was taken over must not be able to report an impossible length.
        (
            'print(\'{"channel": "audio", "duration_ms": 0, "sample_rate": 8000,'
            ' "decode_revision": "r"}\')',
            Limits(),
            (DecodeFailure.CRASHED, "invalid reply"),
        ),
        (
            'print(\'{"channel": "audio", "duration_ms": 9999999999, "sample_rate": 8000,'
            ' "decode_revision": "r"}\')',
            Limits(),
            (DecodeFailure.CRASHED, "invalid reply"),
        ),
    ],
    ids=["runtime", "cpu", "flood", "list", "exit", "empty", "too-long"],
)
def test_worker_is_not_trusted(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    code: str,
    limits: Limits,
    expected: tuple[DecodeFailure, str],
) -> None:
    monkeypatch.setattr(adapter, "WORKER", ("-c", code))
    error = failure(tmp_path, picture("PNG"), limits)
    assert (error.reason, error.detail) == expected


# Each attempt is prepared before the lock, so that only the lock can stop it.
ATTEMPTS = {
    "connect": "s = socket.socket(); f = lambda: s.connect(('127.0.0.1', port))",
    "socket": "f = lambda: socket.socket()",
    "lookup": "f = lambda: socket.getaddrinfo('localhost', port)",
    "process": "f = lambda: subprocess.run([sys.executable, '-c', ''])",
    "read": "f = lambda: open(sys.executable, 'rb')",
}


def attempt(name: str, lock: str) -> str:
    """Run one attempt in a new process against a listening socket and return the outcome."""
    code = f"""
import socket, subprocess, sys
from mediaforensicslab.adapters import decoder_worker as w
server = socket.create_server(("127.0.0.1", 0)); port = server.getsockname()[1]
{ATTEMPTS[name]}
{lock}
try:
    f()
except (PermissionError, w.DeniedError) as error:
    print("denied")
else:
    print("allowed")
"""
    command = [sys.executable, "-I", "-c", code]
    result = subprocess.run(command, capture_output=True, text=True, timeout=30, check=False)
    assert result.returncode == 0, result.stderr
    return result.stdout.strip()


@pytest.mark.parametrize("name", ATTEMPTS)
def test_no_network(name: str) -> None:
    # The control shows that the attempt works without the lock.
    assert attempt(name, "") == "allowed"
    assert attempt(name, "w.lock_down(2**29, 5)") == "denied"
    assert attempt(name, "w.deny_events()") == "denied"


@pytest.mark.skipif(sys.platform != "linux", reason="only Linux filters system calls")
@pytest.mark.parametrize("name", ["connect", "socket", "process", "read"])
def test_kernel_denies_without_python(name: str) -> None:
    assert attempt(name, "w.filter_system_calls()") == "denied"


def test_failed_lock_is_no_damaged_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    code = (
        "from mediaforensicslab.adapters import decoder_worker as w\n"
        "def refuse(*_): raise OSError('refused')\n"
        "w.limit_resources = refuse; w.main()"
    )
    monkeypatch.setattr(adapter, "WORKER", ("-c", code))
    error = failure(tmp_path, picture("PNG"))
    assert (error.reason, error.detail) == (DecodeFailure.CRASHED, "exit code 1")


def test_image_math_is_out_of_reach() -> None:
    # CVE-2026-137940 has no fixed release. CI ignores it because of this test (ADR-006).
    code = (
        "import sys; from mediaforensicslab.adapters import decoder_worker; "
        "print({'PIL.ImageMath', 'PIL._imagingmath'} & sys.modules.keys())"
    )
    command = [sys.executable, "-I", "-c", code]
    assert subprocess.check_output(command, text=True, timeout=30).strip() == "set()"


def test_worker_locks_before_it_reads(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    code = (
        "import socket; from mediaforensicslab.adapters import decoder_worker as w; "
        "w.decode = lambda *_: socket.socket(); w.main()"
    )
    monkeypatch.setattr(adapter, "WORKER", ("-c", code))
    assert failure(tmp_path, picture("PNG")).reason is DecodeFailure.DENIED


@pytest.mark.parametrize("path", ["../file", "sub/../../file", "missing", ".", "", "a\0b"])
def test_path_traversal(tmp_path: Path, path: str) -> None:
    folder = tmp_path / "media"
    (folder / "sub").mkdir(parents=True)
    content = picture("PNG")
    (tmp_path / "file").write_bytes(content)
    for name in (path, str(tmp_path / "file")):
        with pytest.raises(DecodeError) as error:
            IsolatedDecoder(folder).windows(asset(content), name, 1000)
        assert error.value.reason is DecodeFailure.PATH


def test_link_out_of_the_folder_is_rejected(tmp_path: Path) -> None:
    folder = tmp_path / "media"
    folder.mkdir()
    content = picture("PNG")
    (tmp_path / "file").write_bytes(content)
    try:
        (folder / "link").symlink_to(tmp_path / "file")
    except OSError:
        pytest.skip("this account may not create links")
    with pytest.raises(DecodeError) as error:
        IsolatedDecoder(folder).windows(asset(content), "link", 1000)
    assert error.value.reason is DecodeFailure.PATH


def test_changed_file_is_not_decoded(tmp_path: Path) -> None:
    (tmp_path / "file").write_bytes(picture("PNG") + b"x")
    with pytest.raises(DecodeError) as error:
        IsolatedDecoder(tmp_path).windows(asset(picture("JPEG")), "file", 1000)
    assert error.value.reason is DecodeFailure.CHANGED
