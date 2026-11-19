"""Sample test proving the pytest harness is wired up."""

from __future__ import annotations

import app


def test_test_harness_runs() -> None:
    assert app.__version__ == "0.1.0"
