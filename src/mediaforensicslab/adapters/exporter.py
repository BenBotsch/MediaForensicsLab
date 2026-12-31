"""Export of decoded media with Pillow, NumPy and SciPy.

The input is raw pixels or samples of a checked length, so no foreign file is parsed here.
"""

import io
import wave
from fractions import Fraction

import numpy as np
import PIL
import scipy
from PIL import Image, features
from scipy.signal import resample_poly

from mediaforensicslab.domain.asset import (
    ExportError,
    ExportPath,
    Picture,
    PictureExport,
    Sound,
    SoundExport,
    Step,
)

_PILLOW = f"pillow-{PIL.__version__}"
_ENCODERS = {
    "jpeg": f"{_PILLOW} libjpeg_turbo-{features.version('libjpeg_turbo')}",
    "png": f"{_PILLOW} zlib-{features.version('zlib')}",
}
_SCIPY = f"scipy-{scipy.__version__} numpy-{np.__version__}"

# Outside of this range, the filter would need a lot of memory (ADR-007).
_RATES = range(1000, 768_001)
_FULL_SCALE = 2**15


class LocalExporter:
    """Exporter that runs in this process."""

    def __init__(self, max_samples: int = 50_000_000) -> None:
        self._max_samples = max_samples

    def export(self, content: Picture | Sound, path: ExportPath) -> tuple[bytes, tuple[Step, ...]]:
        """Export a medium. See `mediaforensicslab.ports.copies.Exporter`."""
        if isinstance(content, Picture):
            return _picture(content, path.picture)
        return self._sound(content, path.sound)

    def _sound(self, sound: Sound, target: SoundExport) -> tuple[bytes, tuple[Step, ...]]:
        if sound.sample_rate not in _RATES:
            raise ExportError("sample rate")
        ratio = Fraction(target.sample_rate, sound.sample_rate)
        frames = len(sound.samples) * 8 // (sound.bits * sound.channels)
        if frames * ratio > self._max_samples:
            raise ExportError("samples")
        mono = _samples(sound).reshape(-1, sound.channels).mean(axis=1)
        result = np.rint(resample_poly(mono, ratio.numerator, ratio.denominator) * _FULL_SCALE)
        limited = np.clip(result, -_FULL_SCALE, _FULL_SCALE - 1)
        file = io.BytesIO()
        with wave.open(file, "wb") as writer:
            writer.setnchannels(1)
            writer.setsampwidth(2)
            writer.setframerate(target.sample_rate)
            writer.writeframes(limited.astype("<i2").tobytes())
        size = {"sample_rate": target.sample_rate, "frames": len(limited)}
        clipped = int(np.count_nonzero(limited != result))
        return file.getvalue(), (
            Step("mix", {"channels": 1, "method": "mean"}, _SCIPY),
            Step("resample", {"method": "polyphase-kaiser-5", **size}, _SCIPY),
            Step("encode", {"codec": "wav", "bits": 16, "clipped": clipped}, _SCIPY),
        )


def _samples(sound: Sound) -> "np.ndarray[tuple[int], np.dtype[np.float64]]":
    """Return the samples between -1 and 1."""
    if sound.bits == 8:
        return (np.frombuffer(sound.samples, "u1").astype(np.float64) - 128) / 128
    if sound.bits == 24:
        # The three bytes become the upper ones of four, which keeps the sign.
        wide = np.zeros((len(sound.samples) // 3, 4), "u1")
        wide[:, 1:] = np.frombuffer(sound.samples, "u1").reshape(-1, 3)
        return np.frombuffer(wide.tobytes(), "<i4").astype(np.float64) / 2**31
    whole = np.frombuffer(sound.samples, "<i2" if sound.bits == 16 else "<i4")
    return whole.astype(np.float64) / float(2 ** (sound.bits - 1))


def _picture(picture: Picture, target: PictureExport) -> tuple[bytes, tuple[Step, ...]]:
    longer = max(picture.width, picture.height)
    # Whole numbers keep the rounding equal on every system.
    width, height = (
        max(1, (2 * side * target.side + longer) // (2 * longer))
        for side in (picture.width, picture.height)
    )
    image = Image.frombytes("RGB", (picture.width, picture.height), picture.pixels)
    # Without `reducing_gap`, Pillow uses a single pass with the full filter.
    image = image.resize((width, height), Image.Resampling.LANCZOS)
    file = io.BytesIO()
    settings: dict[str, str | int | None]
    if target.codec == "jpeg":
        settings = {"quality": target.quality, "subsampling": "4:2:0"}
        image.save(file, "JPEG", quality=target.quality, subsampling="4:2:0")
    else:
        settings = {"compress_level": 6}
        image.save(file, "PNG", compress_level=6)
    return file.getvalue(), (
        Step("resample", {"method": "lanczos", "width": width, "height": height}, _PILLOW),
        Step("encode", {"codec": target.codec, **settings}, _ENCODERS[target.codec]),
    )
