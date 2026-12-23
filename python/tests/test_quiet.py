"""These assert on what is passed to `subprocess`, not on a real child: the thing
being checked is the flags handed to Windows, and the suite must pass anywhere."""

from __future__ import annotations

import subprocess
from typing import Any

import pytest

from sturdykit import quiet


@pytest.fixture
def seen(monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    captured: dict[str, Any] = {}

    def fake(args: Any, **kwargs: Any) -> object:
        captured.update(kwargs)
        return object()

    monkeypatch.setattr(subprocess, "run", fake)
    monkeypatch.setattr(subprocess, "Popen", fake)
    return captured


@pytest.mark.parametrize("launch", [quiet.run, quiet.popen])
def test_the_no_window_flag_is_always_passed(seen: dict[str, Any], launch: Any) -> None:
    launch(["x"])
    assert "creationflags" in seen
    assert seen["creationflags"] & quiet.NO_WINDOW == quiet.NO_WINDOW


def test_a_caller_flag_is_kept(seen: dict[str, Any]) -> None:
    quiet.popen(["x"], creationflags=quiet.NEW_PROCESS_GROUP)
    assert seen["creationflags"] == quiet.NEW_PROCESS_GROUP | quiet.NO_WINDOW


def test_every_other_keyword_passes_through(seen: dict[str, Any]) -> None:
    quiet.run(["x"], stdout=subprocess.PIPE, cwd="here", check=True)
    assert (seen["stdout"], seen["cwd"], seen["check"]) == (subprocess.PIPE, "here", True)
    assert "encoding" not in seen


def test_text_mode_defaults_to_utf8_with_replacement(seen: dict[str, Any]) -> None:
    quiet.run(["x"], text=True)
    assert (seen["encoding"], seen["errors"]) == ("utf-8", "replace")


def test_a_named_encoding_is_kept(seen: dict[str, Any]) -> None:
    quiet.run(["x"], text=True, encoding="cp1252")
    assert seen["encoding"] == "cp1252"
    assert "errors" not in seen


@pytest.mark.skipif(quiet.NO_WINDOW == 0, reason="the flags only have values on Windows")
def test_the_flags_are_the_windows_constants_and_not_the_detach_flag() -> None:
    assert quiet.NO_WINDOW == subprocess.CREATE_NO_WINDOW
    assert quiet.NEW_PROCESS_GROUP == subprocess.CREATE_NEW_PROCESS_GROUP
    assert quiet.NO_WINDOW != subprocess.DETACHED_PROCESS
