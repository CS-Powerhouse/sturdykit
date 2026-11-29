from __future__ import annotations

from pathlib import Path

import pytest

from sturdykit.env_file import EnvFileReader


def _read(tmp_path: Path, text: str) -> dict[str, str]:
    path = tmp_path / "login.env"
    path.write_text(text, encoding="utf-8")
    return EnvFileReader(path).read()


def test_the_shape_db_roles_writes(tmp_path: Path) -> None:
    text = (
        "# Database login for the example app -- role example_app.\n"
        "# Never commit it.\n"
        "POSTGRES_USER=example_app\n"
        "POSTGRES_PASSWORD=s3cret=with=equals\n"
    )
    assert _read(tmp_path, text) == {"POSTGRES_USER": "example_app", "POSTGRES_PASSWORD": "s3cret=with=equals"}


def test_quotes_export_and_inline_comments(tmp_path: Path) -> None:
    text = (
        "export A=plain\n"
        "B='single # not a comment'\n"
        'C="double \\"escaped\\" \\\\ end" trailing\n'
        "D=value # a comment\n"
        "E=value#not-a-comment\n"
        "  F  =  spaced  \n"
        "no equals sign\n"
        "\n"
    )
    assert _read(tmp_path, text) == {
        "A": "plain",
        "B": "single # not a comment",
        "C": 'double "escaped" \\ end',
        "D": "value",
        "E": "value#not-a-comment",
        "F": "spaced",
    }


def test_an_empty_value_is_empty(tmp_path: Path) -> None:
    assert _read(tmp_path, "POSTGRES_PASSWORD=\n") == {"POSTGRES_PASSWORD": ""}


def test_a_missing_file_raises(tmp_path: Path) -> None:
    with pytest.raises(OSError):
        EnvFileReader(tmp_path / "absent.env").read()
