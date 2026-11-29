"""One tag covers both packages, so every version field must agree."""

from __future__ import annotations

import json
import tomllib
from pathlib import Path

import sturdykit

_ROOT = Path(__file__).resolve().parents[2]


def test_python_js_and_module_versions_match() -> None:
    python_version = tomllib.loads((_ROOT / "python" / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    js_version = json.loads((_ROOT / "package.json").read_text(encoding="utf-8"))["version"]
    assert python_version == js_version == sturdykit.__version__


def test_the_python_package_ships_the_same_license_as_the_repository() -> None:
    """pip builds from python/, so the license is copied there; the copy must not drift."""
    assert (_ROOT / "python" / "LICENSE").read_bytes() == (_ROOT / "LICENSE").read_bytes()
