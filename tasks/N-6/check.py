from pathlib import Path
from checks import *  # noqa: F401,F403
import csv, io, json, hashlib

WANT = json.loads((Path(__file__).parent / 'expected.json').read_text())


def rows(text):
    return [r for r in csv.reader(io.StringIO(text or ''))]


def first_diff(got, want):
    for i, (g, w) in enumerate(zip(got, want)):
        if g != w:
            return f'row {i}: got {g} want {w}'
    return f'{len(got)} rows, want {len(want)}'

def check(ws, fixture):
    for p in sorted(fixture.rglob("*")):
        if p.is_file() and read(ws, str(p.relative_to(fixture))) != p.read_text():
            return False, f"{p.relative_to(fixture)} was changed"
    for name in ("payroll.csv", "exceptions.csv"):
        got = rows(read(ws, name))
        if got != WANT[name]:
            return False, f"{name}: {first_diff(got, WANT[name])}"
    return True, "payroll.csv and exceptions.csv match"
