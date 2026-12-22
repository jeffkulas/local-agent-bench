import datetime as dt

from workdays import business_days_between


def test_same_day():
    assert business_days_between(dt.date(2026, 3, 4), dt.date(2026, 3, 4)) == 0
