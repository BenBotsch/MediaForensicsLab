"""The package must work as a wheel, without the checkout around it."""

import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(*command: str | Path, cwd: Path) -> str:
    """Run a command outside the project environment and return its output."""
    env = {k: v for k, v in os.environ.items() if k not in {"VIRTUAL_ENV", "PYTHONPATH"}}
    result = subprocess.run(
        [str(part) for part in command],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert result.returncode == 0, result.stderr
    return result.stdout.strip()


def test_wheel_installs_in_fresh_environment(tmp_path: Path) -> None:
    uv = shutil.which("uv")
    assert uv, "uv is required to build the wheel"
    run(uv, "build", "--wheel", "--out-dir", tmp_path / "dist", ROOT, cwd=tmp_path)
    (wheel,) = (tmp_path / "dist").glob("*.whl")

    venv = tmp_path / "venv"
    run(uv, "venv", "--no-project", "--python", "3.12", venv, cwd=tmp_path)
    python = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    # The contracts are not on PyPI yet, so the lockfile names the commit that they come from.
    locked = tmp_path / "requirements.txt"
    export = (uv, "export", "--frozen", "--no-dev", "--no-emit-project", "--no-hashes")
    run(*export, "--project", ROOT, "-o", locked, cwd=tmp_path)
    # The cache of uv may still hold an older wheel with the same version.
    fresh = ("--refresh-package", "mediaforensicslab")
    install = (uv, "pip", "install", *fresh, "--python", python)
    run(*install, "-r", locked, wheel, cwd=tmp_path)

    # The worker needs Pillow, so this also checks the dependencies of the wheel.
    names = "mediaforensicslab.adapters.decoder_worker, mediaforensicslab.domain.asset as d"
    code = f"import {names}; print(d.__file__)"
    location = Path(run(python, "-c", code, cwd=tmp_path)).resolve()
    assert location.is_relative_to(venv.resolve())
    assert (location.parents[2] / "py.typed").is_file()
