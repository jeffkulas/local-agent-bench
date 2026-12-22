from pathlib import Path
from checks import *  # noqa: F401,F403


def check(ws, fixture):
    if bad := unchanged(ws, fixture, except_=("greet/",)):
        return False, f"changed outside the package: {bad}"
    return hidden_pytest(ws, {"test_h.py": r"""
from greet import greet
def test_h():
    assert greet("Cy") == "Hello, Cy!"
    assert greet("Bo", "Hi") == "Hi, Bo!"
    assert greet("Di", greeting="Hey") == "Hey, Di!"
"""})
