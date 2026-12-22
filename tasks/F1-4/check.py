from pathlib import Path
from checks import *  # noqa: F401,F403


def check(ws, fixture):
    if bad := unchanged(ws, fixture, except_=("temperature/",)):
        return False, f"changed outside the package: {bad}"
    return hidden_pytest(ws, {"test_h.py": r"""
from temperature.convert import c_to_f, f_to_c
def test_h():
    assert c_to_f(0) == 32
    assert c_to_f(-40) == -40
    assert f_to_c(32) == 0
    assert abs(f_to_c(98.6) - 37) < 1e-9
    for x in (-10, 0, 21.5, 37):
        assert abs(f_to_c(c_to_f(x)) - x) < 1e-9
"""})
