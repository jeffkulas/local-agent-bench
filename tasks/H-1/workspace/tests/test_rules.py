from datetime import date

from recur.rules import occurrences


def test_daily():
    assert occurrences("FREQ=DAILY", date(2026, 3, 1), date(2026, 3, 3)) == [
        date(2026, 3, 1), date(2026, 3, 2), date(2026, 3, 3)]
