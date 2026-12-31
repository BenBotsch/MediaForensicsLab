"""Copies are made on one export path, name every step and never touch the original."""

import io
import json
import subprocess
import sys
import wave
from collections.abc import Callable
from dataclasses import replace
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

import numpy as np
import pytest
from bb_contracts import CaseId, Digest
from PIL import Image
from scipy.signal import resample_poly

from mediaforensicslab.adapters import decoder as decoder_adapter
from mediaforensicslab.adapters.copy_folder import CopyFolder
from mediaforensicslab.adapters.decoder import IsolatedDecoder, Limits
from mediaforensicslab.adapters.exporter import LocalExporter
from mediaforensicslab.adapters.provenance import NoValidator
from mediaforensicslab.application.copies import MakeCopies, OriginalChangedError
from mediaforensicslab.domain.asset import (
    Asset,
    AssetEntry,
    Consent,
    CopyHistory,
    DecodeError,
    DecodeFailure,
    ExportPath,
    Inventory,
    Picture,
    PictureExport,
    RightsRecord,
    Sound,
    SoundExport,
)
from mediaforensicslab.domain.provenance import ManifestState, ProvenanceCheck

PATH = ExportPath("test-1", PictureExport(32, "jpeg", 90), SoundExport(16_000))
RIGHTS = RightsRecord("own", "MIT", frozenset({"development"}), Consent.NO_PERSONS, "own work")


def picture(kind: str = "PNG", mode: str = "RGB", size: tuple[int, int] = (40, 30)) -> bytes:
    target = io.BytesIO()
    Image.effect_noise(size, 50).convert(mode).save(target, kind)
    return target.getvalue()


def sound(values: "np.ndarray", rate: int = 8000, width: int = 2) -> bytes:
    """Return a WAV file of samples between -1 and 1 with one column per channel."""
    scale = 2 ** (8 * width - 1)
    whole = np.clip(np.rint(values * scale), -scale, scale - 1).astype("<i4")
    if width == 1:
        data = (whole + 128).astype("u1").tobytes()
    else:
        data = whole.reshape(-1, 1).view("u1").reshape(-1, 4)[:, :width].tobytes()
    target = io.BytesIO()
    with wave.open(target, "wb") as file:
        file.setnchannels(values.shape[1])
        file.setsampwidth(width)
        file.setframerate(rate)
        file.writeframes(data)
    return target.getvalue()


def tone(rate: int, channels: int = 1, seconds: float = 0.5) -> "np.ndarray":
    time = np.arange(int(rate * seconds)) / rate
    return np.repeat(0.5 * np.sin(2 * np.pi * 440 * time)[:, None], channels, axis=1)


class Lab:
    """Media folder with an inventory, all originals documented."""

    def __init__(self, root: Path, files: dict[str, bytes]) -> None:
        self.files = files
        self.media = root / "media"
        self.copies = root / "copies"
        self.media.mkdir()
        for name, content in files.items():
            (self.media / name).write_bytes(content)
        self.inventory = Inventory(
            uses=frozenset({"development"}),
            rights=(RIGHTS,),
            groups=(),
            entries=tuple(
                AssetEntry(
                    CaseId(name),
                    Digest(sha256(content).hexdigest()),
                    "https://example.org/own",
                    "own",
                    frozenset(),
                    frozenset(),
                )
                for name, content in files.items()
            ),
        )

    def run(self, path: ExportPath = PATH, limits: Limits | None = None) -> CopyHistory:
        return MakeCopies(
            provenance=NoValidator(),
            decoder=IsolatedDecoder(self.media, limits),
            exporter=LocalExporter(),
            store=CopyFolder(self.media, self.copies),
        ).run(
            self.inventory,
            {asset.asset_id: str(asset.asset_id) for asset in self.inventory.assets},
            path,
        )

    def copy(self, history: CopyHistory, name: str) -> bytes:
        (copy,) = (item for item in history.copies if str(item.original_id) == name)
        return (self.copies / copy.file).read_bytes()


def content(folder: Path, data: bytes, limits: Limits | None = None) -> Picture | Sound:
    lab = Lab(folder, {"a": data})
    return IsolatedDecoder(lab.media, limits).content(lab.inventory.assets[0], "a")


def test_original_unchanged(tmp_path: Path) -> None:
    lab = Lab(tmp_path, {"a": picture(), "b": picture("JPEG"), "c": sound(tone(8000))})
    lab.run()
    assert {file.name: file.read_bytes() for file in lab.media.iterdir()} == lab.files


def test_change_during_the_run_is_detected(tmp_path: Path) -> None:
    lab = Lab(tmp_path, {"a": picture()})

    class Careless(LocalExporter):
        def export(self, *args):  # type: ignore[no-untyped-def]
            (lab.media / "a").write_bytes(b"other")
            return super().export(*args)

    with pytest.raises(OriginalChangedError, match="a"):
        MakeCopies(
            provenance=NoValidator(),
            decoder=IsolatedDecoder(lab.media),
            exporter=Careless(),
            store=CopyFolder(lab.media, lab.copies),
        ).run(
            lab.inventory,
            {CaseId("a"): "a"},
            PATH,
        )


@pytest.mark.parametrize("copies", ["media", "media/copies", "."])
def test_copies_stay_apart_from_the_originals(tmp_path: Path, copies: str) -> None:
    (tmp_path / "media").mkdir()
    with pytest.raises(ValueError, match="separate"):
        CopyFolder(tmp_path / "media", tmp_path / copies)


def test_provenance_comes_first_and_sees_the_original(tmp_path: Path) -> None:
    lab = Lab(tmp_path, {"a": picture()})
    calls: list[str] = []

    class Validator:
        def verify(self, asset: Asset, path: str) -> ProvenanceCheck:
            seen = (lab.media / path).read_bytes()
            calls.append(f"verify {sha256(seen).hexdigest() == str(asset.sha256)}")
            return ProvenanceCheck(ManifestState.NOT_CHECKED, "double-1")

    class Watched(IsolatedDecoder):
        def content(self, asset: Asset, path: str) -> Picture | Sound:
            calls.append("decode")
            return super().content(asset, path)

    history = MakeCopies(
        provenance=Validator(),
        decoder=Watched(lab.media),
        exporter=LocalExporter(),
        store=CopyFolder(lab.media, lab.copies),
    ).run(
        lab.inventory,
        {CaseId("a"): "a"},
        PATH,
    )
    assert calls == ["verify True", "decode"]
    assert history.copies[0].provenance.validator_version == "double-1"


def replay(original: bytes, steps: list[dict[str, object]]) -> bytes:
    """Repeat a copy only from the recorded steps, without the code of the exporter."""
    values = {str(step["name"]): step["parameters"] for step in steps}
    decode, encode, resample = values["decode"], values["encode"], values["resample"]
    assert isinstance(decode, dict) and isinstance(encode, dict) and isinstance(resample, dict)
    target = io.BytesIO()
    if decode["format"] != "WAV":
        image = Image.open(io.BytesIO(original)).convert("RGB")
        size = (resample["width"], resample["height"])
        image = image.resize(size, Image.Resampling.LANCZOS)
        image.save(target, encode["codec"], quality=encode["quality"], subsampling="4:2:0")
        return target.getvalue()
    with wave.open(io.BytesIO(original)) as file:
        data = np.frombuffer(file.readframes(file.getnframes()), "<i2").astype(float) / 2**15
    ratio = Fraction(resample["sample_rate"], decode["sample_rate"])
    mono = data.reshape(-1, decode["channels"]).mean(axis=1)
    result = resample_poly(mono, ratio.numerator, ratio.denominator)
    with wave.open(target, "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(encode["bits"] // 8)
        file.setframerate(resample["sample_rate"])
        file.writeframes(
            np.clip(np.rint(result * 2**15), -(2**15), 2**15 - 1).astype("<i2").tobytes()
        )
    return target.getvalue()


def test_history_complete(tmp_path: Path) -> None:
    files = {
        "a": picture(),
        "b": picture("JPEG", "L"),
        "c": sound(tone(44_100, channels=2), rate=44_100),
        "broken": b"%PDF",
    }
    lab = Lab(tmp_path, files)
    history = lab.run()
    data = json.loads(json.dumps(history.to_json()))
    # Every usable file is in the history, also the one without a copy.
    assert {item["original_id"] for item in data["copies"]} == {"a", "b", "c"}
    assert data["failures"] == {"broken": "unsupported (format)"}
    for item in data["copies"]:
        stored = (lab.copies / item["file"]).read_bytes()
        assert sha256(stored).hexdigest() == item["sha256"]
        assert sha256(files[item["original_id"]]).hexdigest() == item["original_sha256"]
        assert replay(files[item["original_id"]], item["steps"]) == stored
        assert all(step["tool"] for step in item["steps"])


def test_copies_are_reproducible(tmp_path: Path) -> None:
    lab = Lab(tmp_path, {"a": picture(), "b": sound(tone(44_100), rate=44_100)})
    assert lab.run() == lab.run()


def test_same_export_path(tmp_path: Path) -> None:
    lab = Lab(
        tmp_path,
        {
            "genuine": picture("JPEG", size=(100, 50)),
            "edited": picture("PNG", "RGBA", (20, 40)),
            "grey": picture("PPM", "L", (32, 32)),
        },
    )
    history = lab.run()
    tables, steps = [], []
    for copy in history.copies:
        with Image.open(lab.copies / copy.file) as image:
            assert (image.format, image.mode, max(image.size)) == ("JPEG", "RGB", 32)
            assert not image.getexif() and "icc_profile" not in image.info
            tables.append(image.quantization)  # type: ignore[attr-defined]
        steps.append([step.name for step in copy.steps])
    assert tables[0] == tables[1] == tables[2]
    assert steps[0] == steps[1] == steps[2]
    assert {copy.export_path for copy in history.copies} == {PATH.digest}


def test_history_rejects_another_export_path(tmp_path: Path) -> None:
    history = Lab(tmp_path, {"a": picture(), "b": picture("JPEG")}).run()
    other = replace(PATH, picture=PictureExport(32, "jpeg", 50))
    foreign = replace(history.copies[0], export_path=other.digest)
    with pytest.raises(ValueError, match="export path"):
        replace(history, copies=(foreign, history.copies[1]))
    with pytest.raises(ValueError, match="steps"):
        short = replace(history.copies[0], steps=history.copies[0].steps[1:])
        replace(history, copies=(short, history.copies[1]))
    with pytest.raises(ValueError, match="twice"):
        replace(history, copies=(history.copies[0], history.copies[0]))
    with pytest.raises(ValueError, match="twice"):
        replace(history, failures={CaseId("a"): "damaged"})


def test_blocked_media_get_no_copy(tmp_path: Path) -> None:
    lab = Lab(tmp_path, {"a": picture(), "b": picture("JPEG")})
    first, second = lab.inventory.entries
    lab.inventory = replace(lab.inventory, entries=(replace(first, source=None), second))
    history = lab.run()
    assert [str(copy.original_id) for copy in history.copies] == ["b"]
    assert not history.failures


def test_copy_stays_in_the_cluster_of_its_original(tmp_path: Path) -> None:
    lab = Lab(tmp_path, {"a": picture()})
    history = lab.run()
    original = lab.inventory.assets[0]
    asset = history.copies[0].asset(original)
    assert asset.origin_cluster == original.origin_cluster
    assert asset.parent_ids == {original.asset_id}
    # The copy is an asset like any other, so the decoder accepts it.
    IsolatedDecoder(lab.copies).windows(asset, history.copies[0].file, 1000)
    with pytest.raises(ValueError, match="original"):
        history.copies[0].asset(replace(original, sha256=asset.sha256))


def test_name_of_a_copy_must_be_free(tmp_path: Path) -> None:
    lab = Lab(tmp_path, {"a": picture(), "a.test-1": picture("JPEG")})
    with pytest.raises(ValueError, match=r"a\.test-1"):
        lab.run()
    assert not lab.copies.exists()


@pytest.mark.parametrize("missing", [True, False])
def test_paths_cover_the_inventory(tmp_path: Path, missing: bool) -> None:
    lab = Lab(tmp_path, {"a": picture()})
    with pytest.raises(ValueError, match="paths"):
        MakeCopies(
            provenance=NoValidator(),
            decoder=IsolatedDecoder(lab.media),
            exporter=LocalExporter(),
            store=CopyFolder(lab.media, lab.copies),
        ).run(
            lab.inventory,
            {} if missing else {CaseId("a"): "a", CaseId("b"): "b"},
            PATH,
        )


@pytest.mark.parametrize("orientation", range(1, 9))
def test_orientation_is_applied_and_named(tmp_path: Path, orientation: int) -> None:
    stored = Image.effect_noise((8, 5), 90).convert("RGB")
    exif = Image.Exif()
    exif[0x0112] = orientation
    target = io.BytesIO()
    stored.save(target, "PNG", exif=exif)
    found = content(tmp_path, target.getvalue())
    assert isinstance(found, Picture)
    methods: list[Callable[[Image.Image], Image.Image]] = [
        lambda image: image,
        lambda image: image.transpose(Image.Transpose.FLIP_LEFT_RIGHT),
        lambda image: image.transpose(Image.Transpose.ROTATE_180),
        lambda image: image.transpose(Image.Transpose.FLIP_TOP_BOTTOM),
        lambda image: image.transpose(Image.Transpose.TRANSPOSE),
        lambda image: image.transpose(Image.Transpose.ROTATE_270),
        lambda image: image.transpose(Image.Transpose.TRANSVERSE),
        lambda image: image.transpose(Image.Transpose.ROTATE_90),
    ]
    expected = methods[orientation - 1](stored)
    assert (found.width, found.height) == expected.size
    assert found.pixels == expected.tobytes()
    steps = {step.name: step.parameters for step in found.steps}
    assert steps["orient"] == {"orientation": orientation}


def test_transparent_pixels_become_white(tmp_path: Path) -> None:
    image = Image.new("RGBA", (2, 1), (255, 0, 0, 255))
    image.putpixel((1, 0), (0, 0, 0, 0))
    target = io.BytesIO()
    image.save(target, "PNG")
    found = content(tmp_path, target.getvalue())
    assert isinstance(found, Picture)
    assert found.pixels == bytes((255, 0, 0, 255, 255, 255))
    steps = {step.name: step.parameters for step in found.steps}
    assert steps["convert"]["background"] == "white"


def test_sixteen_bits_are_refused_instead_of_clipped(tmp_path: Path) -> None:
    target = io.BytesIO()
    Image.new("I;16", (4, 4), 40_000).save(target, "PNG")
    with pytest.raises(DecodeError) as error:
        content(tmp_path, target.getvalue())
    assert (error.value.reason, error.value.detail) == (DecodeFailure.UNSUPPORTED, "bit depth")


@pytest.mark.parametrize("width", [1, 2, 3, 4])
def test_all_sample_widths_give_the_same_sound(tmp_path: Path, width: int) -> None:
    values = tone(16_000, channels=2)
    lab = Lab(tmp_path, {"a": sound(values, 16_000, width)})
    with wave.open(io.BytesIO(lab.copy(lab.run(), "a"))) as file:
        assert (file.getnchannels(), file.getsampwidth(), file.getframerate()) == (1, 2, 16_000)
        found = np.frombuffer(file.readframes(file.getnframes()), "<i2") / 2**15
    assert found == pytest.approx(values[:, 0], abs=2 ** (1 - 8 * min(width, 2)) + 1e-3)


def test_resampling_keeps_duration_and_removes_what_would_alias(tmp_path: Path) -> None:
    rate = 48_000
    time = np.arange(rate) / rate
    high = 0.5 * np.sin(2 * np.pi * 12_000 * time)[:, None]
    lab = Lab(tmp_path, {"low": sound(tone(rate, seconds=1), rate), "high": sound(high, rate)})
    history = lab.run()
    found = {}
    for name in ("low", "high"):
        with wave.open(io.BytesIO(lab.copy(history, name))) as file:
            assert file.getnframes() == 16_000
            found[name] = np.frombuffer(file.readframes(16_000), "<i2")[500:-500] / 2**15
    assert np.abs(found["low"]).max() == pytest.approx(0.5, abs=0.01)
    assert np.abs(found["high"]).max() < 0.005


def test_clipping_is_named(tmp_path: Path) -> None:
    # A full square wave overshoots after resampling.
    square = np.sign(np.sin(2 * np.pi * 440 * np.arange(8000) / 8000) + 0.01)[:, None]
    history = Lab(tmp_path, {"a": sound(square, 8000)}).run()
    clipped = history.copies[0].steps[-1].parameters["clipped"]
    assert isinstance(clipped, int) and clipped > 0


@pytest.mark.parametrize(
    ("rate", "samples", "path", "reason"),
    [
        (1, 100, PATH, "sample rate"),
        (2_000_000_000, 4_000_000, PATH, "sample rate"),
        (1000, 1000, replace(PATH, sound=SoundExport(192_000)), "samples"),
    ],
)
def test_extreme_sample_rate_is_refused(
    tmp_path: Path, rate: int, samples: int, path: ExportPath, reason: str
) -> None:
    lab = Lab(tmp_path, {"a": sound(np.zeros((samples, 1)), rate)})
    history = MakeCopies(
        provenance=NoValidator(),
        decoder=IsolatedDecoder(lab.media),
        exporter=LocalExporter(max_samples=100_000),
        store=CopyFolder(lab.media, lab.copies),
    ).run(
        lab.inventory,
        {CaseId("a"): "a"},
        path,
    )
    assert history.failures == {CaseId("a"): f"limit ({reason})"}


def test_picture_with_an_extreme_shape_keeps_one_pixel(tmp_path: Path) -> None:
    lab = Lab(tmp_path, {"a": picture(size=(4000, 1))})
    with Image.open(io.BytesIO(lab.copy(lab.run(), "a"))) as image:
        assert image.size == (32, 1)


HEADER = {
    "channel": "visual",
    "decode_revision": "r",
    "format": "PNG",
    "mode": "RGB",
    "source_width": 1,
    "source_height": 1,
    "orientation": 1,
    "background": None,
    "width": 1,
    "height": 1,
}
SOUND = {
    "channel": "audio",
    "decode_revision": "r",
    "format": "WAV",
    "sample_rate": 8000,
    "channels": 1,
    "bits": 16,
    "frames": 1,
}


@pytest.mark.parametrize(
    ("header", "payload"),
    [
        (HEADER, 2),
        (HEADER, 4),
        (HEADER | {"width": 0}, 0),
        (HEADER | {"width": -1, "height": -1}, 3),
        (HEADER | {"width": True}, 3),
        (HEADER | {"width": 10**6, "height": 10**6}, 3),
        (HEADER | {"mode": "x\n"}, 3),
        (HEADER | {"orientation": 9}, 3),
        (HEADER | {"background": "x"}, 3),
        (SOUND, 1),
        (SOUND | {"bits": 40}, 5),
        (SOUND | {"channels": 0}, 0),
        (SOUND | {"frames": 0}, 0),
    ],
)
def test_content_of_the_worker_is_not_trusted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, header: dict[str, object], payload: int
) -> None:
    code = (
        "import sys; sys.stdin.buffer.read(); "
        f"sys.stdout.buffer.write({json.dumps(header).encode()!r} + b'\\n' + bytes({payload}))"
    )
    monkeypatch.setattr(decoder_adapter, "WORKER", ("-c", code))
    with pytest.raises(DecodeError) as error:
        content(tmp_path, picture())
    assert (error.value.reason, error.value.detail) == (DecodeFailure.CRASHED, "invalid reply")


@pytest.mark.parametrize(
    ("data", "limits", "reason"),
    [
        (picture()[:-200], None, DecodeFailure.DAMAGED),
        (sound(tone(8000))[:-100], None, DecodeFailure.DAMAGED),
        (picture(), Limits(pixels=1199), DecodeFailure.LIMIT),
        (sound(tone(8000)), Limits(samples=3999), DecodeFailure.LIMIT),
    ],
)
def test_content_keeps_the_limits(
    tmp_path: Path, data: bytes, limits: Limits | None, reason: DecodeFailure
) -> None:
    with pytest.raises(DecodeError) as error:
        content(tmp_path, data, limits)
    assert error.value.reason is reason


@pytest.mark.parametrize(
    "build",
    [
        lambda: PictureExport(0, "jpeg", 90),
        lambda: PictureExport(20_000, "jpeg", 90),
        lambda: PictureExport(32, "jpeg", None),
        lambda: PictureExport(32, "jpeg", 96),
        lambda: PictureExport(32, "png", 90),
        lambda: PictureExport(32, "gif", None),  # type: ignore[arg-type]
        lambda: SoundExport(100),
        lambda: replace(PATH, id="../a"),
    ],
)
def test_invalid_export_path_is_rejected(build: Callable[[], object]) -> None:
    with pytest.raises(ValueError):
        build()


def test_png_export_is_lossless(tmp_path: Path) -> None:
    lab = Lab(tmp_path, {"a": picture(size=(32, 32))})
    path = replace(PATH, picture=PictureExport(32, "png", None))
    with (
        Image.open(io.BytesIO(lab.copy(lab.run(path), "a"))) as found,
        Image.open(lab.media / "a") as original,
    ):
        assert found.format == "PNG"
        assert found.tobytes() == original.tobytes()


def test_failed_write_leaves_no_partial_copy(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "media").mkdir()
    store = CopyFolder(tmp_path / "media", tmp_path / "copies")

    def refuse(*_: object) -> None:
        raise OSError("full")

    monkeypatch.setattr("os.replace", refuse)
    with pytest.raises(OSError, match="full"):
        store.save("a.jpg", b"x")
    assert not list((tmp_path / "copies").iterdir())
    with pytest.raises(ValueError, match="name"):
        store.save("../a.jpg", b"x")


def test_worker_does_not_load_the_numeric_packages() -> None:
    # They would need more memory and rights before the lock.
    code = (
        "import sys; from mediaforensicslab.adapters import decoder_worker; "
        "print({'numpy', 'scipy'} & sys.modules.keys())"
    )
    command = [sys.executable, "-I", "-c", code]
    assert subprocess.check_output(command, text=True, timeout=30).strip() == "set()"
