from pathlib import Path
from checks import *  # noqa: F401,F403


def check(ws, fixture):
    if bad := unchanged(ws, fixture, except_=("calendar_tools/",)):
        return False, f"changed outside the package: {bad}"
    return hidden_pytest(ws, {"test_h.py": r"""
from calendar_tools.years import is_leap
def test_h():
    assert not is_leap(2100)
    assert not is_leap(1800)
    assert is_leap(2000)
    assert is_leap(2400)
    assert is_leap(1996)
    assert not is_leap(2019)
"""})
