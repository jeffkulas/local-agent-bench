from pathlib import Path
from checks import *  # noqa: F401,F403


def check(ws, fixture):
    return hidden_pytest(ws, {"test_h.py": r"""
import pytest
from roman import to_roman, from_roman
def test_to():
    assert to_roman(1994) == "MCMXCIV"
    assert to_roman(4) == "IV"
    assert to_roman(3999) == "MMMCMXCIX"
    assert to_roman(40) == "XL"
def test_round_trip():
    for n in range(1, 4000):
        assert from_roman(to_roman(n)) == n
@pytest.mark.parametrize("n", [0, -1, 4000])
def test_to_bad(n):
    with pytest.raises(ValueError):
        to_roman(n)
@pytest.mark.parametrize("s", ["IIII", "IC", "ABC", "", "VV", "MMMM"])
def test_from_bad(s):
    with pytest.raises(ValueError):
        from_roman(s)
"""})
