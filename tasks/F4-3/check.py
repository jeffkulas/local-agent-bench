from pathlib import Path
from checks import *  # noqa: F401,F403


import csv, io


def check(ws, fixture):
    if bad := unchanged(ws, fixture, except_=("answer.txt", "customers_clean.csv")):
        return False, f"other files changed: {bad}"
    got = number(read(ws, "answer.txt"))
    rows = list(csv.reader(io.StringIO(read(ws, "customers_clean.csv") or "")))
    want = [["name", "email"]] + [['Ana Lima', 'ana@example.org'], ['Ben Ode', 'ben@example.org'], ['Cara Wu', 'cara@example.org'], ['Dev Rao', 'dev@example.org'], ['Eli Cho', 'eli@example.org'], ['Fay Ng', 'fay@example.org']]
    strip = lambda rs: [[c.strip() for c in r] for r in rs if r]
    ok_rows = strip(rows) == strip(want)
    return close(got, 3, 0) and ok_rows, f"removed {got} (expected 3); rows match: {ok_rows}"
