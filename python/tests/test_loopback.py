from __future__ import annotations

import pytest

from sturdykit.loopback import LOOPBACK_HOSTS, is_loopback, local_origin


@pytest.mark.parametrize("host", ["127.0.0.1", "::1", "localhost", "LocalHost", "[::1]", "::ffff:127.0.0.1", " localhost "])
def test_every_spelling_of_this_machine_is_loopback(host: str) -> None:
    assert is_loopback(host)


@pytest.mark.parametrize("host", ["", None, "example.com", "192.168.1.10", "127.0.0.2", "localhost:8080", "[::2]"])
def test_anything_else_is_not(host: str | None) -> None:
    assert not is_loopback(host)


def test_the_set_holds_the_plain_forms() -> None:
    assert LOOPBACK_HOSTS == {"127.0.0.1", "::1", "localhost"}


def test_a_local_origin_is_an_address_not_a_name() -> None:
    assert local_origin(8000) == "http://127.0.0.1:8000"
