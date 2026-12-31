"""The committed fixtures, their manifest and their split must fit together."""

import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from build_fixtures import MEDIA, build, check_files  # noqa: E402

from mediaforensicslab.domain.asset import Inventory  # noqa: E402


@pytest.fixture
def inventory() -> Inventory:
    return Inventory.from_json((ROOT / MEDIA / "inventory.json").read_text(encoding="utf-8"))


@pytest.fixture
def media(tmp_path: Path) -> Path:
    return Path(shutil.copytree(ROOT / MEDIA, tmp_path / "media"))


def test_committed_files_are_current(inventory: Inventory) -> None:
    check_files(inventory, ROOT / MEDIA)
    for path, content in build(inventory).items():
        assert (ROOT / path).read_text(encoding="utf-8") == content


def test_changed_file_is_detected(inventory: Inventory, media: Path) -> None:
    with (media / "rings-01.pgm").open("ab") as file:
        file.write(b"\n")
    with pytest.raises(ValueError, match="rings-01: the digest differs"):
        check_files(inventory, media)


def test_file_without_entry_is_detected(inventory: Inventory, media: Path) -> None:
    (media / "foreign.pgm").write_bytes(b"P2\n")
    with pytest.raises(ValueError, match="foreign"):
        check_files(inventory, media)


def test_missing_file_is_detected(inventory: Inventory, media: Path) -> None:
    (media / "dots-01.pgm").unlink()
    with pytest.raises(ValueError, match="dots-01"):
        check_files(inventory, media)
