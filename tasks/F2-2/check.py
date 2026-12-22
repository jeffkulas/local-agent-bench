from pathlib import Path
from checks import *  # noqa: F401,F403


def check(ws, fixture):
    return hidden_pytest(ws, {"test_h.py": r"""
from intervals import merge_intervals
def test_h():
    assert merge_intervals([(1, 3), (2, 6), (8, 10)]) == [(1, 6), (8, 10)]
    assert merge_intervals([(1, 2), (2, 3)]) == [(1, 3)]
    assert merge_intervals([]) == []
    assert merge_intervals([(5, 7), (1, 2)]) == [(1, 2), (5, 7)]
    assert merge_intervals([(1, 10), (2, 3), (4, 5)]) == [(1, 10)]
    assert merge_intervals([(3, 4)]) == [(3, 4)]
    x = [(2, 3), (1, 2)]
    merge_intervals(x)
    assert x == [(2, 3), (1, 2)]
"""})
