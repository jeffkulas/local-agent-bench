import datetime as dt
from cronx.schedule import next_runs


def test_hourly():
    assert next_runs("@hourly", dt.datetime(2026, 1, 1, 10, 30), 1) == [dt.datetime(2026, 1, 1, 11, 0)]
