from pathlib import Path
from checks import *  # noqa: F401,F403

def check(ws, fixture):
    ok, msg = hidden_pytest(ws, {"test_h.py": r'''
from pager import total_pages, page
from export import all_pages, export_lines
def test_every_item_once():
    for n in range(0, 31):
        items = [f"i{k}" for k in range(n)]
        for per in range(1, 8):
            assert [x for p in all_pages(items, per) for x in p] == items, (n, per)
            assert total_pages(n, per) == -(-n // per)
def test_lines():
    assert export_lines(["a", "b", "c"], 2) == ["page 1: a, b", "page 2: c"]
    assert export_lines([], 3) == []
def test_page_still_one_based():
    assert page(list("abcdefg"), 3, 3) == ["g"]
'''})
    if not ok:
        return ok, msg
    from checks import run_pytest
    import shutil, tempfile
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copytree(ws, Path(tmp) / "w", ignore=shutil.ignore_patterns(".git"))
        r = run_pytest(Path(tmp) / "w", "tests/")
    return r["exit_code"] == 0, msg + f"; own tests exit {r['exit_code']}"
