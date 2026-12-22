from pathlib import Path
from checks import *  # noqa: F401,F403


import ast


def check(ws, fixture):
    src = read(ws, "report.py") or ""
    try:
        n = sum(isinstance(x, ast.FunctionDef) for x in ast.walk(ast.parse(src)))
    except SyntaxError as e:
        return False, f"report.py does not parse: {e}"
    if n < 4:
        return False, f"{n} functions (make_report plus at least three)"
    orig = (fixture / "report.py").read_text()
    return hidden_pytest(ws, {"orig_report.py": orig, "test_h.py": r"""
import random, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import orig_report
import report
def test_same():
    rng = random.Random(7)
    for k in range(60):
        rows = [{"name": rng.choice(["Ann", "Bo", "Cy", "Dee", "Ed"]) + str(i), "dept": rng.choice(["ops", "dev", "hr"]),
                 "hours": round(rng.uniform(0, 60), 1), "rate": round(rng.uniform(15, 80), 2)} for i in range(rng.randint(0, 8))]
        assert report.make_report(rows) == orig_report.make_report(rows)
"""})
