"""Worker that decodes one untrusted file from standard input.

The process gives up its rights before it reads the first byte. It writes one JSON object
with the result or the reason of a failure and never sends pixels or samples.
"""

import ctypes
import io
import json
import os
import platform
import struct
import sys
import warnings
import wave

import PIL

# `JpegImagePlugin` imports the other two only when a file asks for them, which is too late here.
from PIL import (
    Image,
    JpegImagePlugin,
    MpoImagePlugin,  # noqa: F401
    PngImagePlugin,
    PpmImagePlugin,
    TiffImagePlugin,  # noqa: F401
    features,
)

REVISION = "isolated-1"

_DENIED = (
    *("open", "import", "socket.", "subprocess.", "os.", "ctypes.", "shutil.", "winreg."),
    *("_winapi.", "mmap.", "signal.", "pty.", "sqlite3.", "syslog."),
)

# System calls for memory, threads, clocks, the open pipes and the end of the process.
_SYSTEM_CALLS = {
    "x86_64": (
        0xC000003E,
        (0, 1, 3, 5, 8, 9, 10, 11, 12, 13, 14, 15, 24, 25, 28, 60, 202, 228, 231, 262, 318),
    ),
    "aarch64": (
        0xC00000B7,
        (
            57,
            62,
            63,
            64,
            79,
            80,
            93,
            94,
            98,
            113,
            124,
            134,
            135,
            139,
            214,
            215,
            216,
            222,
            226,
            233,
            278,
        ),
    ),
}


class DeniedError(BaseException):
    """The decoder tried something that it must not do. No handler for errors hides it."""


class FailureError(Exception):
    """The file is not decoded for a known reason."""

    def __init__(self, reason: str, detail: str) -> None:
        super().__init__(reason, detail)
        self.reason = reason
        self.detail = detail


def lock_down(memory: int, cpu: int) -> None:
    """Give up all rights that decoding does not need. This cannot be undone.

    Raises:
        OSError: If the system refuses a limit, so that nothing is decoded.
    """
    limit_resources(memory, cpu)
    if sys.platform == "linux":
        filter_system_calls()
    deny_events()


def limit_resources(memory: int, cpu: int) -> None:
    """Limit memory, processor time and the number of processes."""
    if sys.platform == "win32":
        _limit_job(memory, cpu)
    elif sys.platform == "linux":
        import resource  # noqa: PLC0415

        for kind, soft, hard in (
            (resource.RLIMIT_AS, memory, memory),
            # The soft limit ends the process with a signal that names the reason.
            (resource.RLIMIT_CPU, cpu, cpu + 1),
            (resource.RLIMIT_FSIZE, 0, 0),
            (resource.RLIMIT_CORE, 0, 0),
        ):
            resource.setrlimit(kind, (soft, hard))
    else:
        raise OSError(f"no isolation for {sys.platform}")


def _limit_job(memory: int, cpu: int) -> None:
    """Put this process into a job object, which Windows enforces for its whole life."""
    if sys.platform != "win32":
        raise OSError("job objects need Windows")

    class ExtendedLimits(ctypes.Structure):
        """JOBOBJECT_EXTENDED_LIMIT_INFORMATION."""

        _fields_ = (
            ("process_time", ctypes.c_int64),
            ("job_time", ctypes.c_int64),
            ("flags", ctypes.c_uint32),
            ("minimum_working_set", ctypes.c_size_t),
            ("maximum_working_set", ctypes.c_size_t),
            ("active_processes", ctypes.c_uint32),
            ("affinity", ctypes.c_size_t),
            ("priority", ctypes.c_uint32),
            ("scheduling", ctypes.c_uint32),
            ("io_counters", ctypes.c_uint64 * 6),
            ("process_memory", ctypes.c_size_t),
            ("job_memory", ctypes.c_size_t),
            ("peak_process_memory", ctypes.c_size_t),
            ("peak_job_memory", ctypes.c_size_t),
        )

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateJobObjectW.restype = ctypes.c_void_p
    kernel.GetCurrentProcess.restype = ctypes.c_void_p
    job = ctypes.c_void_p(kernel.CreateJobObjectW(None, None))
    limits = ExtendedLimits(
        process_time=cpu * 10_000_000,  # in units of 100 nanoseconds
        # Process time, one active process, process memory and no dialog after a crash.
        flags=0x2 | 0x8 | 0x100 | 0x400,
        active_processes=1,
        process_memory=memory,
    )
    size = ctypes.sizeof(limits)
    if not (
        job.value
        and kernel.SetInformationJobObject(job, 9, ctypes.byref(limits), size)
        and kernel.AssignProcessToJobObject(job, ctypes.c_void_p(kernel.GetCurrentProcess()))
    ):
        raise ctypes.WinError(ctypes.get_last_error())
    # The job lives on without the handle, and nobody can change it any more.
    kernel.CloseHandle(job)


def filter_system_calls() -> None:
    """Let the Linux kernel refuse every system call that decoding does not need.

    This also covers native code, new sockets, files and processes.
    """
    machine = platform.machine()
    if machine not in _SYSTEM_CALLS:
        raise OSError(f"no system call filter for {machine}")
    architecture, allowed = _SYSTEM_CALLS[machine]

    def step(code: int, value: int, match: int = 0, other: int = 0) -> bytes:
        return struct.pack("HBBI", code, match, other, value)

    load, equal, give_back = 0x20, 0x15, 0x06
    program = [
        step(load, 4),  # architecture
        step(equal, architecture, match=1),
        step(give_back, 0x80000000),  # kill the process
        step(load, 0),  # number of the system call
        *(step(equal, nr, match=len(allowed) - i) for i, nr in enumerate(allowed)),
        step(give_back, 0x00050000 | 1),  # refuse with EPERM
        step(give_back, 0x7FFF0000),  # allow
    ]
    code = ctypes.create_string_buffer(b"".join(program))
    header = ctypes.create_string_buffer(struct.pack("HP", len(program), ctypes.addressof(code)))
    libc = ctypes.CDLL(None, use_errno=True)
    numbers = [ctypes.c_ulong(0)] * 3
    # Without new privileges first, because the kernel demands it from normal users.
    if libc.prctl(38, ctypes.c_ulong(1), *numbers) or libc.prctl(
        22, ctypes.c_ulong(2), header, *numbers[:2]
    ):
        raise OSError(ctypes.get_errno(), "the kernel refused the system call filter")


def deny_events() -> None:
    """Let Python refuse files, imports, network and processes.

    Native code can bypass this. On Windows it is the only barrier to the network (ADR-006).
    """

    def hook(event: str, _: object) -> None:
        if event.startswith(_DENIED):
            raise DeniedError(event)

    sys.addaudithook(hook)


def decode(content: bytes, pixels: int, samples: int) -> dict[str, object]:
    """Decode a file completely and return its length.

    Raises:
        FailureError: If the format is not supported or a limit is exceeded.
    """
    if content.startswith(b"\x89PNG\r\n\x1a\n"):
        return _picture(PngImagePlugin.PngImageFile, content, pixels)
    if content.startswith(b"\xff\xd8\xff"):
        return _picture(JpegImagePlugin.JpegImageFile, content, pixels)
    if content[:2] in {b"P2", b"P3", b"P5", b"P6"}:
        return _picture(PpmImagePlugin.PpmImageFile, content, pixels)
    if content.startswith(b"RIFF") and content[8:12] == b"WAVE":
        return _sound(content, samples)
    raise FailureError("unsupported", "format")


def _picture(kind: type[Image.Image], content: bytes, pixels: int) -> dict[str, object]:
    # The class is called directly, so no other format of Pillow can be reached.
    with kind(io.BytesIO(content)) as image:  # type: ignore[call-arg]
        if image.width * image.height > pixels:
            raise FailureError("limit", "pixels")
        if getattr(image, "n_frames", 1) != 1:
            raise FailureError("limit", "frames")
        image.load()
    return {
        "channel": "visual",
        "duration_ms": 1,
        "sample_rate": None,
        "decode_revision": f"{REVISION} pillow-{PIL.__version__} {_LIBRARIES}",
    }


def _sound(content: bytes, samples: int) -> dict[str, object]:
    with wave.open(io.BytesIO(content)) as file:
        frames, rate, channels = file.getnframes(), file.getframerate(), file.getnchannels()
        if frames * channels > samples:
            raise FailureError("limit", "samples")
        if len(file.readframes(frames)) != frames * channels * file.getsampwidth():
            raise FailureError("damaged", "missing samples")
    duration = frames * 1000 // rate
    if not duration:
        raise FailureError("damaged", "shorter than one millisecond")
    return {
        "channel": "audio",
        "duration_ms": duration,
        "sample_rate": rate,
        "decode_revision": f"{REVISION} python-{platform.python_version()}",
    }


# Read before the lock, because the lookup imports modules.
_LIBRARIES = " ".join(
    f"{name}-{features.version(name) or 'unknown'}" for name in ("libjpeg_turbo", "zlib")
)


def main() -> None:
    """Decode standard input within the limits from the command line."""
    memory, cpu, pixels, samples = map(int, sys.argv[1:])
    # Printing a warning would open a source file, which the lock refuses.
    warnings.simplefilter("ignore")
    # A failure here ends the process, because it says nothing about the file.
    lock_down(memory, cpu)
    reply: dict[str, object]
    try:
        reply = decode(sys.stdin.buffer.read(), pixels, samples)
    except FailureError as error:
        reply = {"reason": error.reason, "detail": error.detail}
    except MemoryError:
        reply = {"reason": "limit", "detail": "memory"}
    except DeniedError as error:
        reply = {"reason": "denied", "detail": str(error)}
    except Exception as error:
        # Only the type, because the message may quote the file.
        reply = {"reason": "damaged", "detail": type(error).__name__}
    sys.stdout.write(json.dumps(reply))
    sys.stdout.flush()
    os._exit(0)


if __name__ == "__main__":
    main()
