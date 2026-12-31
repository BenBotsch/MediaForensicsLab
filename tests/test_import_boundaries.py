"""The domain must not depend on vendor SDKs or on the outer layers of the package."""

import ast
import sys
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parent.parent / "src"
DOMAIN = "mediaforensicslab.domain"

# Contracts without dependencies of their own. Everything else belongs behind a port (ADR-005).
ALLOWED = {"bb_contracts"}


def forbidden_imports(source: str, package: str) -> set[str]:
    """Return imports of a module in `package` that the domain must not use."""
    found: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            found |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            # One dot is the package itself, and each further dot is one level up.
            parents = package.split(".")
            base = parents[: len(parents) - node.level + 1] if node.level else []
            module = ".".join([*base, *([node.module] if node.module else [])])
            if DOMAIN.startswith(f"{module}."):
                # `from mediaforensicslab import adapters` names the layer only in the alias.
                found |= {f"{module}.{alias.name}" for alias in node.names}
            else:
                found.add(module)
    return {
        name
        for name in found
        if name.partition(".")[0] not in sys.stdlib_module_names | ALLOWED
        and name != DOMAIN
        and not name.startswith(f"{DOMAIN}.")
    }


def test_import_boundaries() -> None:
    files = sorted((SOURCE / DOMAIN.replace(".", "/")).rglob("*.py"))
    assert files
    for path in files:
        package = ".".join(path.parent.relative_to(SOURCE).parts)
        extra = forbidden_imports(path.read_text(encoding="utf-8"), package)
        assert not extra, f"{path.relative_to(SOURCE)} imports {sorted(extra)}"


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("import torch.nn", {"torch.nn"}),
        ("def load():\n    from c2pa import Reader", {"c2pa"}),
        ("from mediaforensicslab.adapters import x", {"mediaforensicslab.adapters"}),
        ("from mediaforensicslab import adapters", {"mediaforensicslab.adapters"}),
        ("from ...adapters.ffmpeg import x", {"mediaforensicslab.adapters.ffmpeg"}),
        ("from ... import adapters", {"mediaforensicslab.adapters"}),
        ("import mediaforensicslab.domain_tools", {"mediaforensicslab.domain_tools"}),
    ],
)
def test_forbidden_import_is_detected(source: str, expected: set[str]) -> None:
    assert forbidden_imports(source, f"{DOMAIN}.asset") == expected


@pytest.mark.parametrize(
    "source",
    [
        "import json",
        "from bb_contracts import Digest",
        "from . import x",
        "from ..provenance import x",
        "from mediaforensicslab.domain.asset import x",
        "from mediaforensicslab import domain",
    ],
)
def test_allowed_import_is_accepted(source: str) -> None:
    assert not forbidden_imports(source, f"{DOMAIN}.asset")
