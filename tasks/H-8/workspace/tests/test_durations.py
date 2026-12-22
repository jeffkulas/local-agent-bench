from durx.durations import parse


def test_hours():
    assert parse("2h") == 7200000
