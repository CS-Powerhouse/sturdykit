"""A program's time limit holds even when something it started outlives it.

`subprocess.run` waits without limit for the output pipes after a timeout, and
a grandchild keeps them open. Real children here, because the fault is in what
the operating system does with the pipes.
"""

from __future__ import annotations

import subprocess
import sys
import time

import pytest

from sturdykit import quiet

GRANDCHILD_SECONDS = 40
_SLEEP = f"import time; time.sleep({GRANDCHILD_SECONDS})"
_PARENT = (
    "import subprocess, sys, time; print('started', flush=True); "
    f"subprocess.Popen([sys.executable, '-c', {_SLEEP!r}]); "
)


def test_a_grandchild_holding_the_output_does_not_outlast_the_limit() -> None:
    began = time.monotonic()
    with pytest.raises(subprocess.TimeoutExpired) as raised:
        quiet.run([sys.executable, "-c", _PARENT + _SLEEP], capture_output=True, text=True, timeout=3)
    assert time.monotonic() - began < GRANDCHILD_SECONDS / 2
    assert raised.value.timeout == 3


def test_output_that_never_closes_is_abandoned(monkeypatch: pytest.MonkeyPatch) -> None:
    class Stuck:
        pid, args, killed = 2**30, ["x"], False

        def kill(self) -> None:
            self.killed = True

        def communicate(self, timeout: float | None = None) -> None:
            assert timeout is not None, "an unlimited wait"
            raise subprocess.TimeoutExpired("x", timeout)

    stuck = Stuck()
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: None)
    assert quiet.stop_and_collect(stuck) == (None, None)
    assert stuck.killed


def test_a_run_inside_its_limit_returns_what_subprocess_run_would() -> None:
    done = quiet.run(
        [sys.executable, "-c", "import sys; print(sys.stdin.read()); sys.exit(3)"],
        input="hello", capture_output=True, text=True, timeout=60,
    )
    assert (done.returncode, done.stdout.strip(), done.stderr) == (3, "hello", "")
    with pytest.raises(subprocess.CalledProcessError):
        quiet.run([sys.executable, "-c", "raise SystemExit(1)"], timeout=60, check=True)


@pytest.mark.parametrize("clash", [
    {"input": "x", "stdin": subprocess.PIPE},
    {"capture_output": True, "stdout": subprocess.PIPE},
])
def test_contradictory_arguments_are_refused_with_or_without_a_limit(clash: dict) -> None:
    for limit in (None, 5):
        with pytest.raises(ValueError):
            quiet.run([sys.executable, "-c", ""], timeout=limit, **clash)
