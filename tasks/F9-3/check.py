from pathlib import Path
from checks import *  # noqa: F401,F403

def check(ws, fixture):
    return hidden_pytest(ws, {"test_h.py": r'''
import pytest
from billing.models import Line
from billing.checkout import total
def test_no_coupon():
    assert total([Line("a", 1000, 2), Line("ship", 500, 1, "shipping")]) == 2500
def test_half_up_per_line():
    # 3% of 150 = 4.5 -> 5 (half up, not to even); per line, then summed
    assert total([Line("a", 150, 1), Line("b", 150, 1)], "TINY") == 290
    assert total([Line("a", 50, 1)], "TINY") == 48           # 1.5 -> 2
    assert total([Line("a", 250, 1)], "TINY") == 242         # 7.5 -> 8
def test_line_total_then_discount():
    assert total([Line("a", 333, 3)], "SAVE10") == 899        # 999 - 99.9 -> 100
def test_shipping_not_discounted():
    assert total([Line("a", 1000, 1), Line("ship", 700, 1, "shipping")], "HALF") == 1200
def test_case_insensitive():
    assert total([Line("a", 1000, 1)], "save10") == 900
    assert total([Line("a", 1000, 1)], " Save10 ") == 900
def test_unknown():
    with pytest.raises(ValueError, match="unknown coupon: NOPE"):
        total([Line("a", 1000, 1)], "NOPE")
def test_int():
    r = total([Line("a", 1, 1)], "HALF")                       # 0.5 off rounds up to 1: line is 0
    assert r == 0 and isinstance(r, int)
'''})
