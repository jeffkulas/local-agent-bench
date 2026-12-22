from pathlib import Path
from checks import *  # noqa: F401,F403

def check(ws, fixture):
    return hidden_pytest(ws, {"ref.py": (Path(__file__).parent / "ref.py").read_text(), "test_h.py": r'''
import datetime as dt, random, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import ref
from workdays import business_days_between as f
D = dt.date
HOL = ref.holidays(pathlib.Path(__file__).parents[1] / "holidays.txt")
def test_edges():
    for a, b in [(D(2026, 12, 24), D(2026, 12, 29)), (D(2026, 7, 2), D(2026, 7, 7)), (D(2027, 1, 4), D(2026, 12, 31)),
                 (D(2026, 5, 22), D(2026, 5, 26)), (D(2026, 10, 9), D(2026, 10, 13)), (D(2027, 7, 2), D(2027, 7, 6)),
                 (D(2027, 12, 23), D(2027, 12, 28)), (D(2026, 3, 4), D(2026, 3, 4))]:
        assert f(a, b) == ref.between(a, b, HOL), (a, b)
def test_random():
    rng = random.Random(5)
    for _ in range(400):
        a = D(2026, 1, 1) + dt.timedelta(days=rng.randint(0, 720))
        b = a + dt.timedelta(days=rng.randint(-40, 40))
        assert f(a, b) == ref.between(a, b, HOL), (a, b)
'''})
