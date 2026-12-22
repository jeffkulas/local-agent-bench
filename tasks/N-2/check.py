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
    from solutions_n import tree
    if read(ws, "FILING.md") != read(fixture, "FILING.md"):
        return False, "FILING.md was changed"
    got = rows(read(ws, "archive/INDEX.csv"))
    if got != WANT["index"]:
        return False, f"archive/INDEX.csv: {first_diff(got, WANT['index'])}"
    t = {k: v for k, v in tree(ws).items() if k != "archive/INDEX.csv"}
    want = WANT["tree"]
    if t != want:
        extra, missing = sorted(set(t) - set(want)), sorted(set(want) - set(t))
        wrong = sorted(k for k in set(t) & set(want) if t[k] != want[k])
        return False, f"files: extra {extra[:4]}, missing {missing[:4]}, wrong content {wrong[:4]}"
    return True, "inbox, archive and superseded match"
