from pathlib import Path
from checks import *  # noqa: F401,F403

import csv, io


def check(ws, fixture):
    bad = unchanged(ws, fixture)
    if bad:
        return False, f"changed: {bad}"
    got = read(ws, "customers.csv")
    if got is None:
        return False, "no customers.csv"
    want = (Path(__file__).parent / "expected.csv").read_text()
    g = [tuple(r) for r in csv.reader(io.StringIO(got)) if r]
    w = [tuple(r) for r in csv.reader(io.StringIO(want)) if r]
    if g == w:
        return True, f"{len(g) - 1} rows match"
    diff = [x for x in g if x not in w][:3]
    return False, f"{len(g) - 1} rows (expected {len(w) - 1}); first differences: {diff}"
