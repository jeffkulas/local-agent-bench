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
    for p in sorted((fixture / "receipts").glob("*")):
        if read(ws, f"receipts/{p.name}") != p.read_text():
            return False, f"receipts/{p.name} was changed"
    got = rows(read(ws, "claim.csv"))
    if got != WANT["claim"]:
        return False, f"claim.csv: {first_diff(got, WANT['claim'])}"
    if (read(ws, "total.txt") or "").strip() != WANT["total"]:
        return False, f"total.txt: got {(read(ws, 'total.txt') or '').strip()!r} want {WANT['total']!r}"
    return True, "claim.csv and total.txt match"
