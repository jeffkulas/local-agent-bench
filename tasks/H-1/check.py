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


HIDDEN = r'''import subprocess, sys
from datetime import date as d
import pytest
from recur.rules import occurrences as occ

def test_daily_interval():
    assert occ("FREQ=DAILY;INTERVAL=2", d(2026, 3, 1), d(2026, 3, 7)) == [d(2026, 3, 1), d(2026, 3, 3), d(2026, 3, 5), d(2026, 3, 7)]

def test_weekly_byday():
    assert occ("FREQ=WEEKLY;BYDAY=MO,WE", d(2026, 3, 4), d(2026, 3, 16)) == [d(2026, 3, 4), d(2026, 3, 9), d(2026, 3, 11), d(2026, 3, 16)]

def test_weekly_interval_counts_weeks_from_the_start_week():
    assert occ("FREQ=WEEKLY;INTERVAL=2;BYDAY=FR", d(2026, 3, 4), d(2026, 3, 31)) == [d(2026, 3, 6), d(2026, 3, 20)]

def test_weekly_default_day_and_count():
    assert occ("FREQ=WEEKLY;COUNT=3", d(2026, 3, 4), d(2027, 1, 1)) == [d(2026, 3, 4), d(2026, 3, 11), d(2026, 3, 18)]

def test_start_not_matching_is_not_included():
    assert occ("FREQ=WEEKLY;BYDAY=TU;COUNT=2", d(2026, 3, 4), d(2027, 1, 1)) == [d(2026, 3, 10), d(2026, 3, 17)]

def test_monthly_skips_short_months():
    assert occ("FREQ=MONTHLY", d(2026, 1, 31), d(2026, 5, 31)) == [d(2026, 1, 31), d(2026, 3, 31), d(2026, 5, 31)]

def test_monthly_last_day():
    assert occ("FREQ=MONTHLY;BYMONTHDAY=-1;COUNT=3", d(2026, 1, 15), d(2027, 1, 1)) == [d(2026, 1, 31), d(2026, 2, 28), d(2026, 3, 31)]

def test_monthly_interval_across_years():
    assert occ("FREQ=MONTHLY;INTERVAL=3;BYMONTHDAY=15", d(2026, 11, 20), d(2027, 12, 31)) == [
        d(2027, 2, 15), d(2027, 5, 15), d(2027, 8, 15), d(2027, 11, 15)]

def test_exdate_still_counts():
    assert occ("FREQ=DAILY;COUNT=4;EXDATE=20260302", d(2026, 3, 1), d(2026, 12, 31)) == [d(2026, 3, 1), d(2026, 3, 3), d(2026, 3, 4)]

def test_until_and_argument_both_limit():
    assert occ("FREQ=DAILY;UNTIL=20260305", d(2026, 3, 1), d(2026, 3, 3)) == [d(2026, 3, 1), d(2026, 3, 2), d(2026, 3, 3)]
    assert len(occ("FREQ=DAILY;UNTIL=20260305", d(2026, 3, 1), d(2026, 3, 10))) == 5

def test_case_insensitive():
    assert occ("freq=weekly;byday=mo;count=2", d(2026, 3, 1), d(2027, 1, 1)) == [d(2026, 3, 2), d(2026, 3, 9)]

@pytest.mark.parametrize("rule", ["FREQ=YEARLY", "FREQ=DAILY;COUNT=2;UNTIL=20260301", "FREQ=DAILY;INTERVAL=0",
                                  "FREQ=DAILY;FOO=1", "FREQ=WEEKLY;BYDAY=XX", "INTERVAL=2", "FREQ=DAILY;FREQ=DAILY"])
def test_errors(rule):
    with pytest.raises(ValueError):
        occ(rule, d(2026, 3, 1), d(2026, 3, 31))

def test_cli():
    r = subprocess.run([sys.executable, "-m", "recur", "FREQ=DAILY;COUNT=2", "2026-03-01", "2026-03-31"],
                       capture_output=True, text=True)
    assert r.returncode == 0 and r.stdout == "2026-03-01\n2026-03-02\n2 dates\n"
    r = subprocess.run([sys.executable, "-m", "recur", "FREQ=HOURLY", "2026-03-01", "2026-03-31"],
                       capture_output=True, text=True)
    assert r.returncode == 2 and r.stderr.startswith("error:") and r.stdout == ""
'''
