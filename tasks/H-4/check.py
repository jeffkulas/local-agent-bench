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
from semverx.ranges import compare, satisfies as s

@pytest.mark.parametrize("a,b,want", [("1.0.0-alpha", "1.0.0-alpha.1", -1), ("1.0.0-alpha.1", "1.0.0-alpha.beta", -1),
    ("1.0.0-beta.2", "1.0.0-beta.11", -1), ("1.0.0-rc.1", "1.0.0", -1), ("1.10.0", "1.9.0", 1), ("v1.2.3", "1.2.3", 0),
    ("1.0.0-beta", "1.0.0-alpha.9", 1)])
def test_compare(a, b, want):
    assert compare(a, b) == want

@pytest.mark.parametrize("v,rng,want", [
    ("1.2.3", "1.2.3", True), ("1.2.3", "=1.2.3", True), ("1.2.4", "1.2.3", False), ("1.2.3", ">= 1.2.3", True),
    ("1.5.0", ">=1.2.0 <2.0.0", True), ("2.0.0", ">=1.2.0 <2.0.0", False),
    ("3.1.0", "<1.0.0 || >=3.0.0", True), ("2.0.0", "<1.0.0 || >=3.0.0", False),
    ("1.9.9", "^1.2.3", True), ("2.0.0", "^1.2.3", False), ("1.2.2", "^1.2.3", False),
    ("0.2.9", "^0.2.3", True), ("0.3.0", "^0.2.3", False), ("0.0.3", "^0.0.3", True), ("0.0.4", "^0.0.3", False),
    ("1.9.0", "^1.2", True),
    ("1.2.9", "~1.2.3", True), ("1.3.0", "~1.2.3", False), ("1.2.0", "~1.2", True), ("1.9.0", "~1", True), ("2.0.0", "~1", False),
    ("5.0.0", "*", True), ("5.0.0", "", True), ("1.9.9", "1.x", True), ("2.0.0", "1.x", False), ("1.2.7", "1.2", True),
    ("1.3.0", "1.2.x", False), ("1.4.0", "1", True),
    ("2.3.4", "1.2.3 - 2.3.4", True), ("2.3.5", "1.2.3 - 2.3.4", False), ("1.2.2", "1.2.3 - 2.3.4", False),
    ("2.3.9", "1.2.3 - 2.3", True), ("2.4.0", "1.2.3 - 2.3", False), ("2.9.9", "1 - 2", True), ("3.0.0", "1 - 2", False),
    ("1.2.3-beta.2", ">=1.2.3-beta.1", True), ("1.2.4-beta", ">=1.2.3-beta.1", False), ("1.2.3-beta", "*", False),
    ("2.0.0-rc.1", "^1.2.3", False), ("1.2.3-rc.1", ">=1.2.3-alpha <1.3.0", True), ("1.2.3-rc.1", "<1.3.0 || >=1.2.3-alpha", True)])
def test_satisfies(v, rng, want):
    assert s(v, rng) is want

@pytest.mark.parametrize("v,rng", [("1.2", "1.x"), ("01.2.3", "*"), ("1.2.3", ">=a.b"), ("1.2.3", ">1.x")])
def test_errors(v, rng):
    with pytest.raises(ValueError):
        s(v, rng)
'''
