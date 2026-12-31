"""Rights, origin and groups of media, checked before anything is decoded."""

import json
from typing import Any

import pytest
from bb_contracts import (
    CaseId,
    Exclusion,
    GroupId,
    Partition,
    Reference,
    SplitId,
    SplitManifest,
)

from mediaforensicslab.domain.asset import Inventory

RIGHTS = {
    "id": "own",
    "license_ref": "MIT",
    "allowed_uses": ["development", "evaluation"],
    "consent": "no_persons",
    "evidence": "Constructed for this test.",
}


def asset(name: str, *parents: str, **changes: object) -> dict[str, object]:
    return {
        "asset_id": name,
        "sha256": name.encode().hex().ljust(64, "0"),
        "source": "https://example.org/media",
        "rights_ref": "own",
        "parent_ids": list(parents),
        "group_ids": [],
    } | changes


def document(*assets: dict[str, object], **changes: object) -> dict[str, Any]:
    return {
        "schema": "media-inventory@1",
        "uses": ["evaluation"],
        "rights": [RIGHTS],
        "groups": [{"id": "speaker-1", "kind": "identity", "source": "List of the provider"}],
        "assets": list(assets),
    } | changes


def inventory(*assets: dict[str, object], **changes: object) -> Inventory:
    return Inventory.from_json(json.dumps(document(*assets, **changes)))


def clusters(found: Inventory) -> dict[str, str]:
    return {str(item.asset_id): str(item.origin_cluster) for item in found.assets}


def blocked(found: Inventory) -> dict[str, str]:
    return {str(name): reason for name, reason in found.blocked.items()}


def split(
    found: Inventory, excluded: tuple[str, ...] = (), **partitions: tuple[str, ...]
) -> SplitManifest:
    return SplitManifest(
        id=SplitId("test"),
        dataset_digest=found.digest,
        method=Reference("manual", 1),
        seed=0,
        partitions=tuple(
            Partition(name, frozenset(map(GroupId, groups))) for name, groups in partitions.items()
        ),
        exclusions=tuple(Exclusion(GroupId(group), "no rights") for group in excluded),
    )


def test_derivatives_grouped() -> None:
    # The chain, the merge of two originals and the copy without parents all share one origin.
    found = inventory(
        asset("d-edit", "c-copy"),
        asset("c-copy", "b"),
        asset("b"),
        asset("a"),
        asset("e-blend", "a", "d-edit"),
        asset("z"),
    )
    assert clusters(found) == dict.fromkeys(("a", "b", "c-copy", "d-edit", "e-blend"), "a") | {
        "z": "z"
    }
    places = found.assign(split(found, train=("a",), test=("z",)))
    assert {str(name): place for name, place in places.items()} == dict.fromkeys(
        ("a", "b", "c-copy", "d-edit", "e-blend"), "train"
    ) | {"z": "test"}


def test_identity_and_identical_files_are_grouped() -> None:
    found = inventory(
        asset("a", group_ids=["speaker-1"]),
        asset("b", group_ids=["speaker-1"]),
        asset("c", sha256=b"b".hex().ljust(64, "0")),
        asset("d"),
    )
    assert clusters(found) == {"a": "a", "b": "a", "c": "a", "d": "d"}


def test_order_of_the_inventory_changes_nothing() -> None:
    items = [asset("a"), asset("b", "a"), asset("c")]
    first, second = inventory(*items), inventory(*reversed(items))
    assert first.assets == second.assets
    assert first.digest == second.digest


def test_a_long_chain_is_grouped() -> None:
    chain = [asset("n-0000")] + [asset(f"n-{i:04}", f"n-{i - 1:04}") for i in range(1, 3000)]
    assert set(clusters(inventory(*chain)).values()) == {"n-0000"}


@pytest.mark.parametrize("size", [8, 9, 10])
def test_large_component_reported(size: int) -> None:
    items = [asset("a")] + [asset(f"b-{i}", "a") for i in range(1, size)]
    items += [asset(f"z-{i}") for i in range(10 - size)]
    (limitation,) = inventory(*items).limitations()
    assert f"{size} of 10" in limitation


def test_small_component_is_no_limitation() -> None:
    items = [asset("a")] + [asset(f"b-{i}", "a") for i in range(6)]
    assert inventory(*items, *(asset(f"z-{i}") for i in range(3))).limitations() == []


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        ({"rights_ref": None}, "no rights record"),
        ({"rights_ref": "other"}, "unknown rights record"),
        ({"source": None}, "no documented origin"),
    ],
)
def test_rights_gate(change: dict[str, object], reason: str) -> None:
    found = inventory(asset("a", **change), asset("b", "a"), asset("c"))
    assert reason in blocked(found)["a"]
    # A copy contains the original, so rights of its own do not release it.
    assert "'a'" in blocked(found)["b"]
    assert "c" not in blocked(found)
    assert any("2 of 3" in text for text in found.limitations())
    with pytest.raises(ValueError, match="blocked"):
        found.assign(split(found, train=("a",), test=("c",)))
    places = found.assign(split(found, excluded=("a",), test=("c",)))
    assert places == {CaseId("c"): "test"}


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        ({"consent": "unknown"}, "consent"),
        ({"allowed_uses": ["development"]}, "evaluation"),
    ],
)
def test_rights_record_must_cover_the_use(change: dict[str, object], reason: str) -> None:
    found = inventory(asset("a"), rights=[RIGHTS | change])
    assert reason in blocked(found)["a"]


def test_blocked_asset_still_connects_its_group() -> None:
    found = inventory(asset("a"), asset("b"), asset("c", "a", "b", rights_ref=None))
    assert clusters(found) == {"a": "a", "b": "a", "c": "a"}
    places = found.assign(split(found, train=("a",)))
    assert places == {CaseId("a"): "train", CaseId("b"): "train"}


def test_split_must_match_the_inventory() -> None:
    found = inventory(asset("a"), asset("b"))
    other = inventory(asset("a"), asset("b"), asset("c", "b"))
    with pytest.raises(ValueError, match="different revision"):
        found.assign(split(other, train=("a",), test=("b",)))
    with pytest.raises(ValueError, match="missing or unknown"):
        found.assign(split(found, train=("a",)))
    with pytest.raises(ValueError, match="missing or unknown"):
        found.assign(split(found, train=("a",), test=("b", "c")))


def test_license_is_shared() -> None:
    other = RIGHTS | {"id": "other", "license_ref": "CC0-1.0"}
    assert inventory(asset("a")).license_ref == "MIT"
    # Only usable media count, so a blocked file does not decide the licence.
    mixed = inventory(asset("a"), asset("b", rights_ref="other"), rights=[RIGHTS, other])
    with pytest.raises(ValueError, match="one licence"):
        _ = mixed.license_ref
    with pytest.raises(ValueError, match="one licence"):
        _ = inventory(asset("a", rights_ref=None)).license_ref


@pytest.mark.parametrize(
    ("data", "message"),
    [
        (document(asset("a"), asset("a")), "twice"),
        (document(asset("a", "missing")), "unknown parent"),
        (document(asset("a", "b"), asset("b", "a")), "cycle"),
        (document(asset("a", "a")), "cycle"),
        (document(asset("a", group_ids=["speaker-2"])), "not authorised"),
        (document(asset("a", sha256="abc")), "Digest"),
        (document(asset("a", source="C:/media/a.png")), "source"),
        (document(asset("a", source="https://me:secret@example.org/a")), "source"),
        (document(asset("a", duration_ms=5)), "duration_ms"),
        (document(asset("a"), rights=[RIGHTS | {"license_ref": "unknown"}]), "license_ref"),
        (document(asset("a"), rights=[RIGHTS, RIGHTS]), "twice"),
        (document(asset("a"), uses=[]), "uses"),
        (document(), "no assets"),
        (document(asset("a"), schema="media-inventory@2"), "schema"),
    ],
)
def test_malformed_inventory_is_rejected(data: dict[str, Any], message: str) -> None:
    with pytest.raises(ValueError, match=message) as error:
        Inventory.from_json(json.dumps(data))
    assert "secret" not in str(error.value)


def test_repeated_key_is_rejected() -> None:
    with pytest.raises(ValueError, match="twice"):
        Inventory.from_json('{"schema": "media-inventory@1", "schema": "media-inventory@1"}')
