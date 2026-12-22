from pathlib import Path
from checks import *  # noqa: F401,F403


def check(ws, fixture):
    if bad := unchanged(ws, fixture, except_=("stats/",)):
        return False, f"changed outside the package: {bad}"
    return hidden_pytest(ws, {"test_h.py": r"""
from stats.core import total
def test_h():
    assert total([]) == 0
    assert total([5]) == 5
    assert total([1, 2, 3, 4]) == 10
    assert total([-1, 1.5]) == 0.5
"""})
