from __future__ import annotations

import pytest

from sturdykit.dsn import DsnFormatError, format_dsn, merge_dsn, parse_dsn

BASE = "host=127.0.0.1 port=5432 dbname=appdb user=owner"


def test_merge_sets_the_password_and_keeps_the_order() -> None:
    assert merge_dsn(BASE, password="pw") == f"{BASE} password=pw"


def test_merge_replaces_an_existing_keyword_in_place() -> None:
    merged = merge_dsn(BASE, user="example_app", password="pw", host=None)
    assert merged == "host=127.0.0.1 port=5432 dbname=appdb user=example_app password=pw"


@pytest.mark.parametrize("password", ["", "has space", "it's", "back\\slash", "plain"])
def test_any_value_survives_a_round_trip(password: str) -> None:
    assert parse_dsn(merge_dsn(BASE, password=password))["password"] == password


def test_quoted_values_and_spaced_equals_parse() -> None:
    assert parse_dsn("host = localhost  password='a b\\'c'") == {"host": "localhost", "password": "a b'c"}


def test_format_writes_integers() -> None:
    assert format_dsn({"port": 5432}) == "port=5432"


@pytest.mark.parametrize("text", ["host", "password='unterminated", "postgresql://u@h/db"])
def test_malformed_strings_are_refused(text: str) -> None:
    with pytest.raises(DsnFormatError):
        parse_dsn(text)
