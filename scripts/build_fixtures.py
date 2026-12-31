"""Write or check the manifest, the report, the split and the copies of the constructed media.

Run `python scripts/build_fixtures.py` after a change of the inventory and add `--check` to
compare the committed files with the inventory without writing anything.
"""

import argparse
import json
import sys
import tempfile
from hashlib import sha256
from pathlib import Path

from bb_contracts import (
    DatasetId,
    DatasetManifest,
    GroupId,
    Partition,
    Reference,
    Sensitivity,
    SplitId,
    SplitManifest,
)

from mediaforensicslab.adapters.copy_folder import CopyFolder
from mediaforensicslab.adapters.decoder import IsolatedDecoder
from mediaforensicslab.adapters.exporter import LocalExporter
from mediaforensicslab.adapters.provenance import NoValidator
from mediaforensicslab.application.copies import MakeCopies
from mediaforensicslab.domain.asset import ExportPath, Inventory, PictureExport, SoundExport

ROOT = Path(__file__).resolve().parent.parent
MEDIA = Path("data/synthetic_examples/media")
MANIFEST = Path("data/manifests/mediaforensicslab-fixtures.json")
REPORT = Path("data/manifests/mediaforensicslab-fixtures-report.json")
SPLITS = Path("protocols/detection/v1/splits.json")
COPIES = Path("data/synthetic_examples/copies")

# Small numbers for patterns of 16 by 16 pixels. This is no proposal for a study (ADR-007).
EXPORT_PATH = ExportPath("fixtures-1", PictureExport(12, "jpeg", 90), SoundExport(16_000))

# Assigned by hand, because four clusters are too few for a random split.
PARTITIONS = {
    "train": {"dots-01", "gradient-01"},
    "development": {"checker-01"},
    "test": {"rings-01"},
}


def check_files(inventory: Inventory, folder: Path) -> None:
    """Compare the files with the inventory without decoding them.

    Raises:
        ValueError: If a file is missing, not listed, blocked or changed.
    """
    files = {path.stem: path for path in folder.glob("*.pgm")}
    usable = {str(asset.asset_id): str(asset.sha256) for asset in inventory.usable}
    if files.keys() != usable.keys():
        names = sorted(files.keys() ^ usable.keys())
        raise ValueError(f"files and usable assets differ: {names}")
    for name, path in files.items():
        if sha256(path.read_bytes()).hexdigest() != usable[name]:
            raise ValueError(f"{name}: the digest differs from the inventory")


def build(inventory: Inventory) -> dict[Path, bytes]:
    """Return the content of the manifest, the report and the split."""
    manifest = DatasetManifest(
        id=DatasetId("mediaforensicslab-fixtures"),
        revision="1",
        sha256=inventory.digest,
        source_uri="https://github.com/BenBotsch/MediaForensicsLab",
        license_ref=inventory.license_ref,
        allowed_uses=inventory.uses,
        sensitivity=Sensitivity.PUBLIC,
        group_key="origin_cluster",
        schema_rev=Reference.parse("media-inventory@1"),
    )
    split = SplitManifest(
        id=SplitId("mediaforensicslab-fixtures-v1"),
        dataset_digest=inventory.digest,
        method=Reference.parse("manual-cluster-assignment@1"),
        seed=0,
        partitions=tuple(
            Partition(name, frozenset(map(GroupId, groups))) for name, groups in PARTITIONS.items()
        ),
    )
    inventory.assign(split)
    report = {
        "dataset_digest": str(inventory.digest),
        "assets": [asset.to_json() for asset in inventory.assets],
        "blocked": {str(name): reason for name, reason in inventory.blocked.items()},
        "limitations": inventory.limitations(),
    }
    return {
        MANIFEST: _json(manifest.to_json()),
        REPORT: _json(report),
        SPLITS: _json(split.to_json()),
    }


def build_copies(inventory: Inventory, media: Path) -> dict[Path, bytes]:
    """Return the normalised copies and their history.

    Raises:
        ValueError: If a file has no copy.
    """
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name).resolve()
        history = MakeCopies(
            provenance=NoValidator(),
            decoder=IsolatedDecoder(media),
            exporter=LocalExporter(),
            store=CopyFolder(media, folder),
        ).run(
            inventory,
            {asset.asset_id: f"{asset.asset_id}.pgm" for asset in inventory.usable},
            EXPORT_PATH,
        )
        if history.failures:
            raise ValueError(f"without a copy: {sorted(map(str, history.failures))}")
        files = {COPIES / copy.file: (folder / copy.file).read_bytes() for copy in history.copies}
    return files | {COPIES / "history.json": _json(history.to_json())}


def _json(item: object) -> bytes:
    return (json.dumps(item, indent=2, ensure_ascii=False) + "\n").encode()


def main() -> int:
    """Run the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare without writing")
    check = parser.parse_args().check
    text = (ROOT / MEDIA / "inventory.json").read_text(encoding="utf-8")
    inventory = Inventory.from_json(text)
    check_files(inventory, ROOT / MEDIA)
    outdated = []
    files = build(inventory) | build_copies(inventory, ROOT / MEDIA)
    listed = {path.name for path in files if path.parent == COPIES} | {"README.md"}
    if foreign := sorted({path.name for path in (ROOT / COPIES).glob("*")} - listed):
        print(f"not generated: {', '.join(foreign)}", file=sys.stderr)
        return 1
    for path, content in files.items():
        target = ROOT / path
        if check:
            if not target.is_file() or target.read_bytes() != content:
                outdated.append(path.as_posix())
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
    if outdated:
        print(f"outdated: {', '.join(outdated)}", file=sys.stderr)
        return 1
    clusters = {asset.origin_cluster for asset in inventory.assets}
    print(f"{len(inventory.usable)} usable media in {len(clusters)} clusters")
    for limitation in inventory.limitations():
        print(f"limitation: {limitation}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
