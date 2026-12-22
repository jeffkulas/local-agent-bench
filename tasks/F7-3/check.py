from pathlib import Path
from checks import *  # noqa: F401,F403


import re


def check(ws, fixture):
    t = read(ws, "tests/test_inventory.py") or ""
    if not re.search(r"def test\w*\(.*\):(.|\n)*?low_stock", t):
        return False, "no test calling low_stock"
    for name in ("test_add_remove", "test_remove_too_many"):
        if f"def {name}" not in t:
            return False, f"existing test {name} removed"
    ok, msg = hidden_pytest(ws, {"test_h.py": r"""
from inventory import Inventory
def test_h():
    inv = Inventory()
    for n, q in [("washer", 1), ("bolt", 5), ("nut", 2), ("screw", 10)]:
        inv.add(n, q)
    assert inv.low_stock(3) == ["nut", "washer"]
    assert inv.low_stock(1) == []
    assert inv.low_stock(100) == ["bolt", "nut", "screw", "washer"]
    assert Inventory().low_stock(5) == []
"""})
    if not ok:
        return ok, msg
    from checks import run_pytest
    import shutil, tempfile
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copytree(ws, Path(tmp) / "w", ignore=shutil.ignore_patterns(".git"))
        r = run_pytest(Path(tmp) / "w", "tests/")
    return r["exit_code"] == 0, msg + f"; own tests exit {r['exit_code']}"
