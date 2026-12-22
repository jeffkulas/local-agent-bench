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
    if read(ws, "contacts.csv") != read(fixture, "contacts.csv"):
        return False, "contacts.csv was changed"
    for name in ("clean.csv", "rejects.csv"):
        got = rows(read(ws, name))
        if got != WANT[name]:
            return False, f"{name}: {first_diff(got, WANT[name])}"
    return True, "clean.csv and rejects.csv match"
