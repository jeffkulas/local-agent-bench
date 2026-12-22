from pathlib import Path
from checks import *  # noqa: F401,F403


def check(ws, fixture):
    return hidden_pytest(ws, {"test_h.py": r"""
import pytest
from timeparse import parse_duration
def test_ok():
    assert parse_duration("3h 20m") == 200
    assert parse_duration("45m") == 45
    assert parse_duration("2h") == 120
    assert parse_duration(" 1h  5m ") == 65
    assert parse_duration("0h 7m") == 7
@pytest.mark.parametrize("bad", ["", "abc", "3x", "h", "5 minutes"])
def test_bad(bad):
    with pytest.raises(ValueError):
        parse_duration(bad)
"""})
