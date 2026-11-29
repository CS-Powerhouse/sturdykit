from __future__ import annotations

import json
from pathlib import Path

import pytest

from sturdykit.atomic_file import AtomicFile, write_bytes, write_json, write_text


def _no_partials(folder: Path) -> bool:
    return not list(folder.glob("*.partial"))


def test_it_writes_text_and_creates_the_folder(tmp_path: Path) -> None:
    target = tmp_path / "deep" / "state.txt"
    write_text(target, "whole")
    assert target.read_text(encoding="utf-8") == "whole"
    assert _no_partials(target.parent)


def test_it_writes_json_with_non_ascii_kept_and_a_final_newline(tmp_path: Path) -> None:
    target = tmp_path / "state.json"
    write_json(target, {"name": "café"})
    text = target.read_text(encoding="utf-8")
    assert json.loads(text) == {"name": "café"}
    assert "café" in text and text.endswith("\n")


def test_it_replaces_an_existing_file(tmp_path: Path) -> None:
    target = tmp_path / "state.txt"
    target.write_text("old", encoding="utf-8")
    AtomicFile(target).write_text("new")
    assert target.read_text(encoding="utf-8") == "new"


def test_a_refused_rename_is_tried_again(tmp_path: Path) -> None:
    target = tmp_path / "state.txt"
    refusals = iter([PermissionError("held open"), PermissionError("held open")])
    waits: list[float] = []

    def replace(source: Path, destination: Path) -> None:
        error = next(refusals, None)
        if error:
            raise error
        source.replace(destination)

    AtomicFile(target, delays=(0.01, 0.02, 0.03), replace=replace, sleep=waits.append).write_text("whole")
    assert target.read_text(encoding="utf-8") == "whole"
    assert waits == [0.01, 0.02]


def test_the_last_refusal_is_raised_and_no_partial_is_left(tmp_path: Path) -> None:
    target = tmp_path / "state.txt"
    target.write_text("old", encoding="utf-8")

    def replace(source: Path, destination: Path) -> None:
        raise PermissionError("held open")

    with pytest.raises(PermissionError):
        AtomicFile(target, delays=(0.01, 0.01), replace=replace, sleep=lambda _: None).write_text("new")
    assert target.read_text(encoding="utf-8") == "old"
    assert _no_partials(tmp_path)


def test_any_other_error_is_raised_at_once(tmp_path: Path) -> None:
    calls: list[int] = []

    def replace(source: Path, destination: Path) -> None:
        calls.append(1)
        raise FileNotFoundError("gone")

    with pytest.raises(FileNotFoundError):
        AtomicFile(tmp_path / "state.txt", replace=replace, sleep=lambda _: None).write_text("x")
    assert calls == [1]
    assert _no_partials(tmp_path)


def test_each_write_has_its_own_partial_name(tmp_path: Path) -> None:
    seen: list[str] = []

    def replace(source: Path, destination: Path) -> None:
        seen.append(source.name)
        source.replace(destination)

    file = AtomicFile(tmp_path / "state.txt", replace=replace)
    file.write_text("one")
    file.write_text("two")
    assert len(set(seen)) == 2
    assert all(name.startswith("state.txt.") and name.endswith(".partial") for name in seen)


def test_it_writes_bytes_exactly_as_given(tmp_path: Path) -> None:
    target = tmp_path / "deep" / "service.log"
    data = b"ok\r\n\xff\xfe not utf-8\n\x00"
    write_bytes(target, data)
    assert target.read_bytes() == data
    assert _no_partials(target.parent)


def test_a_byte_write_keeps_the_callers_short_budget(tmp_path: Path) -> None:
    target = tmp_path / "service.log"
    target.write_bytes(b"old")
    attempts: list[Path] = []
    waits: list[float] = []

    def replace(source: Path, destination: Path) -> None:
        attempts.append(source)
        raise PermissionError("held open")

    with pytest.raises(PermissionError):
        write_bytes(target, b"new", delays=(0.2,) * 4, replace=replace, sleep=waits.append)
    assert len(attempts) == 5 and waits == [0.2] * 4
    assert target.read_bytes() == b"old"
    assert _no_partials(tmp_path)
