from pathlib import Path
from checks import *  # noqa: F401,F403


import csv, io


def check(ws, fixture):
    if bad := unchanged(ws, fixture, except_=("totals.csv",)):
        return False, f"other files changed: {bad}"
    rows = [r for r in csv.reader(io.StringIO(read(ws, "totals.csv") or "")) if r]
    want = [('Brazil', 1338.63), ('Canada', 2348.34), ('Mexico', 1961.33)]
    if not rows or [c.strip().lower() for c in rows[0]] != ["country", "total"]:
        return False, f"header {rows[:1]}"
    try:
        got = [(r[0].strip(), float(r[1])) for r in rows[1:]]
    except (ValueError, IndexError):
        return False, f"rows {rows[1:]}"
    ok = [c for c, _ in got] == [c for c, _ in want] and all(abs(a - b) < 0.006 for (_, a), (_, b) in zip(got, want))
    return ok, f"got {got}, expected {want}"
