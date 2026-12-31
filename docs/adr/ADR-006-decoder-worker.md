# ADR-006 Formats and isolation of the decoder

Status: accepted

Date: 2026-12-31

## Context

ADR-002 demands an isolated worker with limits. It does not say which formats come first, how the isolation works on Windows and Linux or which time span a picture has.

## Decision

- The first formats are PNG, JPEG, PGM, PPM and WAV with PCM samples. The content decides about the format and not the file name. Pillow decodes pictures, and the standard library of Python decodes sound.
- Each file gets a new process. The parent checks path, size and digest, and passes the bytes through a pipe. The reply is limited in length and is checked like foreign input.
- The worker gives up its rights before it reads the first byte. If a step fails, nothing is decoded.

| Protection | Linux | Windows |
|---|---|---|
| Memory and processor time | `setrlimit` | Job object |
| Network, files and new processes | Filter of system calls in the kernel (seccomp) and audit hook of Python | Audit hook of Python, and a job object that allows one process |
| Runtime | The parent stops the worker | The parent stops the worker |

- A picture is the span from 0 to 1 millisecond without a sample rate. This is a convention, so that all windows have the same form.
- The duration of sound is rounded down to whole milliseconds. Windows have no gaps, and the last one may be shorter.
- A file with more than one picture is rejected through the limit of frames.
- The default limits are 64 MiB, 50 million pixels, 50 million samples, 100,000 windows, 1 GiB of memory, 20 seconds of processor time and 30 seconds of runtime. They are conventions and were not derived from data.

## Consequences

The audit hook does not stop native code. A gap in a native library of Pillow could reach the network and files on Windows, so foreign media belong on Linux. Linux works on x86_64 and aarch64, but only x86_64 was tested. Every other system is refused.

A new process per file costs time. In return, a crash never reaches the caller, and no file can influence the next one.

Pillow has frequent security releases, so its version needs regular updates. Version 13.0.0 still contains CVE-2026-137940 in `ImageMath`, without a fixed release on 2026-12-31. The worker does not load this module and cannot load it after the lock. CI ignores only this entry, and the exception is removed with the next release that fixes it.

Video and compressed sound need another decoder behind the same port.

A second picture that a JPEG file carries behind the first one, as some phones store it, is ignored.

## Origin

The maintainer chose the formats and the audit hook for Windows on 2026-12-31. The other details were chosen during MF-01-02, and the maintainer confirmed them on the same day.
