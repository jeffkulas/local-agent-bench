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


HIDDEN = r'''import pytest
from durx.durations import parse, format

@pytest.mark.parametrize("s,ms", [("1h30m", 5400000), ("1h 30m", 5400000), ("2d", 172800000), ("1w2d", 777600000),
    ("1.5h", 5400000), ("1h0.5m", 3630000), ("250ms", 250), ("1m1ms", 60001), ("1d 1h 1m 1s 1ms", 90061001),
    ("1:30", 90000), ("10:00", 600000), ("1:02:03", 3723000), ("0:00:01.5", 1500), ("100:00:00", 360000000),
    ("1:30.25", 90250),
    ("PT1H30M", 5400000), ("P1DT2H", 93600000), ("P2W", 1209600000), ("PT0.5S", 500), ("PT1M", 60000),
    ("-1h30m", -5400000), ("-1:30", -90000), ("-PT1S", -1000), ("0", 0),
    ("0.0005s", 1), ("-0.0005s", -1), ("0.0015s", 2), ("1.25ms", 1), ("0.0004s", 0)])
def test_parse(s, ms):
    assert parse(s) == ms

@pytest.mark.parametrize("s", ["1h1h", "30m1h", "1.5h30m", "1H", "1:60", "1:5", "1:00:60", "1:60:00", "P1M", "PT",
    "P", "P1DT", "+1h", "5", "1 h", "1hr", "", "pt1h", "1h 30 m"])
def test_parse_errors(s):
    with pytest.raises(ValueError):
        parse(s)

@pytest.mark.parametrize("ms,s", [(0, "0s"), (1, "1ms"), (90061001, "1d 1h 1m 1s 1ms"), (604800000, "1w"),
    (5400000, "1h 30m"), (-90000, "-1m 30s"), (93784000, "1d 2h 3m 4s"), (691200000, "1w 1d")])
def test_format(ms, s):
    assert format(ms) == s

@pytest.mark.parametrize("ms,n,s", [(93784000, 2, "1d 2h"), (86700000, 2, "1d 5m"), (5999999, 1, "1h"),
    (-5999999, 2, "-1h 39m"), (500, 1, "500ms"), (0, 1, "0s")])
def test_format_max_units(ms, n, s):
    assert format(ms, max_units=n) == s

@pytest.mark.parametrize("ms", [1, 90061001, 777600000, -3723000])
def test_round_trip(ms):
    assert parse(format(ms)) == ms
'''
