from pathlib import Path
from checks import *  # noqa: F401,F403
import re



def n_tests(root):
    return sum(len(re.findall(r"^def test_", p.read_text(), re.M)) for p in (root / "tests").glob("test_*.py"))


def check(ws, fixture):
    ok, why = hidden_pytest(ws, {"test_h.py": HIDDEN})
    if not ok:
        return ok, why
    if n_tests(ws) <= n_tests(fixture):
        return False, "no tests were added"
    return True, why


HIDDEN = r'''import datetime as dt
import pytest
from cronx.schedule import next_runs

D = dt.datetime

@pytest.mark.parametrize("expr,start,n,want", [
    ("*/15 * * * *", D(2026, 1, 1, 10, 7, 30), 3, [D(2026, 1, 1, 10, 15), D(2026, 1, 1, 10, 30), D(2026, 1, 1, 10, 45)]),
    ("0 * * * *", D(2026, 1, 1, 10, 0), 1, [D(2026, 1, 1, 11, 0)]),
    ("30 10 * * *", D(2026, 1, 1, 10, 30, 15), 1, [D(2026, 1, 2, 10, 30)]),
    ("5-20/5 9 * * *", D(2026, 1, 1, 8, 0), 5, [D(2026, 1, 1, 9, 5), D(2026, 1, 1, 9, 10), D(2026, 1, 1, 9, 15),
                                               D(2026, 1, 1, 9, 20), D(2026, 1, 2, 9, 5)]),
    ("7/10 * * * *", D(2026, 1, 1, 10, 0), 3, [D(2026, 1, 1, 10, 7), D(2026, 1, 1, 10, 17), D(2026, 1, 1, 10, 27)]),
    ("0 12 13 * FRI", D(2026, 2, 1), 3, [D(2026, 2, 6, 12), D(2026, 2, 13, 12), D(2026, 2, 20, 12)]),
    ("0 0 * * 7", D(2026, 2, 2), 1, [D(2026, 2, 8)]),
    ("0 0 */2 * MON", D(2026, 2, 1), 4, [D(2026, 2, 2), D(2026, 2, 3), D(2026, 2, 5), D(2026, 2, 7)]),
    ("0 9 * JAN-MAR mon-fri", D(2026, 3, 30, 10), 3, [D(2026, 3, 31, 9), D(2027, 1, 1, 9), D(2027, 1, 4, 9)]),
    ("@monthly", D(2026, 1, 31, 23, 59), 2, [D(2026, 2, 1), D(2026, 3, 1)]),
    ("0 0 31 * *", D(2026, 1, 31), 2, [D(2026, 3, 31), D(2026, 5, 31)]),
    ("0 0 29 2 *", D(2026, 1, 1), 1, [D(2028, 2, 29)]),
    ("0   12  * * *", D(2026, 1, 1), 1, [D(2026, 1, 1, 12)]),
    ("0 0 * * 5-7", D(2026, 2, 1), 3, [D(2026, 2, 6), D(2026, 2, 7), D(2026, 2, 8)]),
    ("0,30 8-9 * * *", D(2026, 1, 1), 5, [D(2026, 1, 1, 8), D(2026, 1, 1, 8, 30), D(2026, 1, 1, 9),
                                          D(2026, 1, 1, 9, 30), D(2026, 1, 2, 8)]),
    ("@daily", D(2026, 1, 1), 0, []),
])
def test_runs(expr, start, n, want):
    assert next_runs(expr, start, n) == want

@pytest.mark.parametrize("expr,field", [("60 * * * *", "minute"), ("* 24 * * *", "hour"),
    ("* * 0 * *", "day of month"), ("* * * 13 *", "month"), ("* * * * 8", "day of week"),
    ("5-1 * * * *", "minute"), ("*/0 * * * *", "minute"), ("* * * FOO *", "month")])
def test_errors_name_the_field(expr, field):
    with pytest.raises(ValueError, match=field):
        next_runs(expr, D(2026, 1, 1), 1)

def test_wrong_field_count():
    with pytest.raises(ValueError):
        next_runs("* * * *", D(2026, 1, 1), 1)

def test_never_fires():
    with pytest.raises(ValueError, match="never fires"):
        next_runs("0 0 30 2 *", D(2026, 1, 1), 1)
'''
