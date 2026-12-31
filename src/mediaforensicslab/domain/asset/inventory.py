"""Inventory of media that is checked before any file is decoded.

The inventory uses only documented statements. It never opens a medium, never fetches an
address and never derives a group from the content of a file.
"""

import json
import re
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, fields
from enum import StrEnum
from functools import cached_property
from graphlib import CycleError, TopologicalSorter
from typing import Any, Self

from bb_contracts import CaseId, Digest, GroupId, SplitManifest, digest_of

SCHEMA = "media-inventory@1"

# Share of the usable media from which one cluster counts as almost the whole dataset (ADR-004).
LARGE_CLUSTER = 0.8

_NAME = re.compile(r"(?=.{1,128}$)[a-z0-9]+(?:[._-][a-z0-9]+)*")
_TEXT = re.compile(r"(?=.{1,500}$)\S(?:.*\S)?")
_SOURCE = re.compile(r"(?=.{1,2048}$)(?:https?://[^\s/@?#]+(?:[/?#]\S*)?|doi:10\.\S+|urn:\S+)")
_LICENSE = re.compile(r"(?!(?:none|noassertion|unknown)$)[a-z0-9][a-z0-9.+-]{0,127}", re.IGNORECASE)


class Consent(StrEnum):
    """Consent of the people in a medium. An unknown state blocks the medium."""

    NO_PERSONS = "no_persons"
    DOCUMENTED = "documented"
    UNKNOWN = "unknown"


@dataclass(frozen=True, slots=True)
class RightsRecord:
    """Documented rights that one or more media refer to.

    Attributes:
        id: Name that `rights_ref` of an asset refers to.
        license_ref: SPDX identifier or `LicenseRef-` name.
        allowed_uses: Permitted uses. Every other use is forbidden.
        consent: State of the consent of the people in the media.
        evidence: Where the rights are documented, without personal data.
    """

    id: str
    license_ref: str
    allowed_uses: frozenset[str]
    consent: Consent
    evidence: str

    @classmethod
    def from_json(cls, data: object) -> Self:
        """Read the JSON form."""
        id_, license_ref, uses, consent, evidence = _fields(
            data, "id", "license_ref", "allowed_uses", "consent", "evidence"
        )
        return cls(
            _match(_NAME, id_, "id"),
            _match(_LICENSE, license_ref, "license_ref"),
            _names(uses, "allowed_uses"),
            Consent(consent),
            _match(_TEXT, evidence, "evidence"),
        )

    def to_json(self) -> dict[str, object]:
        """Return the JSON form."""
        return {
            "id": self.id,
            "license_ref": self.license_ref,
            "allowed_uses": sorted(self.allowed_uses),
            "consent": self.consent.value,
            "evidence": self.evidence,
        }


@dataclass(frozen=True, slots=True)
class AuthorisedGroup:
    """Group that already exists at the provider, for example one speaker or one series.

    The identifier is a pseudonym. It must not reveal a person.
    """

    id: GroupId
    kind: str
    source: str

    @classmethod
    def from_json(cls, data: object) -> Self:
        """Read the JSON form."""
        id_, kind, source = _fields(data, "id", "kind", "source")
        return cls(GroupId(id_), _match(_NAME, kind, "kind"), _match(_TEXT, source, "source"))

    def to_json(self) -> dict[str, object]:
        """Return the JSON form."""
        return {"id": str(self.id), "kind": self.kind, "source": self.source}


@dataclass(frozen=True, slots=True)
class AssetEntry:
    """Statements about one file as its provider documented them.

    Attributes:
        asset_id: Identifier of the file.
        sha256: Digest of the unchanged file.
        source: Public address of the origin, or `None` if nobody documented it.
        rights_ref: Name of a rights record, or `None` if there is none.
        parent_ids: Files that this one was made from. An original has none.
        group_ids: Authorised groups that the file belongs to.
    """

    asset_id: CaseId
    sha256: Digest
    source: str | None
    rights_ref: str | None
    parent_ids: frozenset[CaseId]
    group_ids: frozenset[GroupId]

    @classmethod
    def from_json(cls, data: object) -> Self:
        """Read the JSON form."""
        id_, sha256, source, rights_ref, parents, groups = _fields(
            data, "asset_id", "sha256", "source", "rights_ref", "parent_ids", "group_ids"
        )
        asset_id = CaseId(id_)
        # The address stays out of the message, because it may contain a password.
        if source is not None and not (isinstance(source, str) and _SOURCE.fullmatch(source)):
            raise ValueError(f"{asset_id}: invalid source")
        return cls(
            asset_id,
            Digest(sha256),
            source,
            None if rights_ref is None else _match(_NAME, rights_ref, "rights_ref"),
            frozenset(map(CaseId, _names(parents, "parent_ids", empty=True))),
            frozenset(map(GroupId, _names(groups, "group_ids", empty=True))),
        )

    def to_json(self) -> dict[str, object]:
        """Return the JSON form."""
        return {
            "asset_id": str(self.asset_id),
            "sha256": str(self.sha256),
            "source": self.source,
            "rights_ref": self.rights_ref,
            "parent_ids": sorted(map(str, self.parent_ids)),
            "group_ids": sorted(map(str, self.group_ids)),
        }


@dataclass(frozen=True, slots=True)
class Asset(AssetEntry):
    """Documented file together with the cluster that decides about its partition."""

    origin_cluster: GroupId

    def to_json(self) -> dict[str, object]:
        """Return the JSON form."""
        # Without arguments, `super` does not work in a dataclass with slots.
        return {**AssetEntry.to_json(self), "origin_cluster": str(self.origin_cluster)}


@dataclass(frozen=True)
class Inventory:
    """All documented media of one dataset revision.

    Attributes:
        uses: Uses that the rights of every medium have to permit.
        rights: Rights records by name.
        groups: Authorised groups by identifier.
        entries: Documented files, sorted by identifier.
    """

    uses: frozenset[str]
    rights: tuple[RightsRecord, ...]
    groups: tuple[AuthorisedGroup, ...]
    entries: tuple[AssetEntry, ...]

    def __post_init__(self) -> None:
        if not self.entries:
            raise ValueError("the inventory has no assets")
        _unique("rights record", (record.id for record in self.rights))
        _unique("group", (str(group.id) for group in self.groups))
        _unique("asset", (str(entry.asset_id) for entry in self.entries))
        known = {entry.asset_id for entry in self.entries}
        authorised = {group.id for group in self.groups}
        for entry in self.entries:
            for parent in entry.parent_ids - known:
                raise ValueError(f"{entry.asset_id}: unknown parent {str(parent)!r}")
            for group in entry.group_ids - authorised:
                raise ValueError(f"{entry.asset_id}: group {str(group)!r} is not authorised")
        # The order carries no meaning and must not change the digest.
        object.__setattr__(self, "rights", tuple(sorted(self.rights, key=lambda item: item.id)))
        object.__setattr__(
            self, "groups", tuple(sorted(self.groups, key=lambda item: item.id.value))
        )
        object.__setattr__(
            self, "entries", tuple(sorted(self.entries, key=lambda item: item.asset_id.value))
        )
        _ = self._ancestors_first  # Rejects a cycle at once.

    @classmethod
    def from_json(cls, text: str) -> Self:
        """Read an inventory.

        Raises:
            ValueError: If a field is missing, unknown or malformed, if a parent or a group
                is not listed or if a file is its own ancestor.
        """
        schema, uses, rights, groups, assets = _fields(
            json.loads(text, object_pairs_hook=_object),
            "schema",
            "uses",
            "rights",
            "groups",
            "assets",
        )
        if schema != SCHEMA:
            raise ValueError(f"unsupported schema: {schema!r}")
        return cls(
            uses=_names(uses, "uses"),
            rights=tuple(RightsRecord.from_json(item) for item in _list(rights, "rights")),
            groups=tuple(AuthorisedGroup.from_json(item) for item in _list(groups, "groups")),
            entries=tuple(AssetEntry.from_json(item) for item in _list(assets, "assets")),
        )

    @cached_property
    def assets(self) -> tuple[Asset, ...]:
        """All files with their cluster, sorted by identifier.

        A cluster is a connected component over derivatives, authorised groups and
        identical files. Blocked files connect their neighbours as well. The smallest
        identifier among the originals names the cluster.
        """
        roots: dict[object, object] = {}

        def find(node: object) -> object:
            roots.setdefault(node, node)
            while roots[node] != node:
                roots[node] = roots[roots[node]]
                node = roots[node]
            return node

        for entry in self.entries:
            for link in (entry.sha256, *entry.parent_ids, *entry.group_ids):
                roots[find(link)] = find(entry.asset_id)
        names: dict[object, GroupId] = {}
        for entry in self.entries:
            if not entry.parent_ids:
                names.setdefault(find(entry.asset_id), GroupId(entry.asset_id.value))
        return tuple(
            Asset(
                **{field.name: getattr(entry, field.name) for field in fields(entry)},
                origin_cluster=names[find(entry.asset_id)],
            )
            for entry in self.entries
        )

    @cached_property
    def blocked(self) -> dict[CaseId, str]:
        """Files that must not be used, with the reason.

        A file is blocked without a documented origin, without rights for every use of the
        inventory and without a known state of consent. A derivative of a blocked file is
        blocked as well, because it still contains the original.
        """
        entries = {entry.asset_id: entry for entry in self.entries}
        rights = {record.id: record for record in self.rights}
        found: dict[CaseId, str] = {}
        for asset_id in self._ancestors_first:
            entry = entries[asset_id]
            reason = self._own_block(entry, rights)
            parents = sorted(str(parent) for parent in entry.parent_ids if parent in found)
            if reason is None and parents:
                reason = f"derived from the blocked asset {parents[0]!r}"
            if reason is not None:
                found[asset_id] = reason
        return found

    def _own_block(self, entry: AssetEntry, rights: dict[str, RightsRecord]) -> str | None:
        if entry.source is None:
            return "no documented origin"
        if entry.rights_ref is None:
            return "no rights record"
        record = rights.get(entry.rights_ref)
        if record is None:
            return f"unknown rights record {entry.rights_ref!r}"
        if record.consent is Consent.UNKNOWN:
            return "unknown state of consent"
        if missing := sorted(self.uses - record.allowed_uses):
            return f"the rights do not permit {', '.join(missing)}"
        return None

    @cached_property
    def _ancestors_first(self) -> tuple[CaseId, ...]:
        graph = {entry.asset_id: entry.parent_ids for entry in self.entries}
        try:
            return tuple(TopologicalSorter(graph).static_order())
        except CycleError as error:
            names = ", ".join(sorted({str(item) for item in error.args[1]}))
            raise ValueError(f"the parents form a cycle: {names}") from error

    @property
    def usable(self) -> tuple[Asset, ...]:
        """Files that are not blocked."""
        return tuple(asset for asset in self.assets if asset.asset_id not in self.blocked)

    @property
    def license_ref(self) -> str:
        """Licence that all usable files share.

        Raises:
            ValueError: If no file is usable or the licences differ, because the manifest
                of a dataset states exactly one licence.
        """
        refs = {asset.rights_ref for asset in self.usable}
        found = sorted({record.license_ref for record in self.rights if record.id in refs})
        if len(found) != 1:
            raise ValueError(f"the usable media need exactly one licence, found {found}")
        return found[0]

    @cached_property
    def digest(self) -> Digest:
        """Fingerprint of the statements and of the digests of all files."""
        return digest_of(
            {
                "schema": SCHEMA,
                "uses": sorted(self.uses),
                "rights": [record.to_json() for record in self.rights],
                "groups": [group.to_json() for group in self.groups],
                "assets": [asset.to_json() for asset in self.assets],
            }
        )

    def limitations(self) -> list[str]:
        """Return what restricts the statements that this inventory can support."""
        found = []
        if self.blocked:
            found.append(f"{len(self.blocked)} of {len(self.entries)} media are blocked.")
        usable = self.usable
        if usable:
            sizes = Counter(asset.origin_cluster for asset in usable)
            cluster, size = sizes.most_common(1)[0]
            if size >= LARGE_CLUSTER * len(usable):
                found.append(
                    f"The cluster {str(cluster)!r} covers {size} of {len(usable)} usable media. "
                    "Separated partitions are hardly possible, so the task or the data must change."
                )
        return found

    def assign(self, split: SplitManifest) -> dict[CaseId, str]:
        """Return the partition of every usable file in a partition.

        `SplitManifest` already guarantees that no cluster is in two partitions.

        Raises:
            ValueError: If the split belongs to other data, misses or invents a cluster or
                assigns a cluster without any usable file.
        """
        if split.dataset_digest != self.digest:
            raise ValueError("the split belongs to a different revision of the inventory")
        places = {group: part.name for part in split.partitions for group in part.groups}
        clusters = {asset.origin_cluster for asset in self.assets}
        listed = places.keys() | {item.group for item in split.exclusions}
        if listed != clusters:
            names = sorted(str(group) for group in listed ^ clusters)
            raise ValueError(f"missing or unknown clusters: {names}")
        usable = self.usable
        if empty := places.keys() - {asset.origin_cluster for asset in usable}:
            names = sorted(map(str, empty))
            raise ValueError(f"all media of these clusters are blocked: {names}")
        return {
            asset.asset_id: places[asset.origin_cluster]
            for asset in usable
            if asset.origin_cluster in places
        }


def _object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    _unique("key", (key for key, _ in pairs))
    return dict(pairs)


def _unique(kind: str, names: Iterable[str]) -> None:
    repeated = sorted(name for name, count in Counter(names).items() if count > 1)
    if repeated:
        raise ValueError(f"a {kind} appears twice: {repeated[0]!r}")


def _fields(data: object, *names: str) -> list[Any]:
    """Return the values in the given order and reject missing and unknown fields."""
    if not isinstance(data, dict):
        raise ValueError("not an object")
    if data.keys() != set(names):
        raise ValueError(f"missing or unknown fields: {sorted(data.keys() ^ set(names))}")
    return [data[name] for name in names]


def _list(data: object, name: str) -> list[Any]:
    if not isinstance(data, list):
        raise ValueError(f"{name} is not a list")
    return data


def _names(data: object, name: str, *, empty: bool = False) -> frozenset[str]:
    """Read a list of names and reject duplicates instead of dropping them."""
    items = [_match(_NAME, item, name) for item in _list(data, name)]
    _unique(f"value of {name}", items)
    if not items and not empty:
        raise ValueError(f"{name} is empty")
    return frozenset(items)


def _match(pattern: re.Pattern[str], value: object, name: str) -> str:
    if not isinstance(value, str) or not pattern.fullmatch(value):
        raise ValueError(f"missing or invalid {name}: {value!r}")
    return value
