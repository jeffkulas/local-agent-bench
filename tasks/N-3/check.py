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
    for p in sorted((fixture / "legacy").rglob("*")):
        if p.is_file() and read(ws, str(p.relative_to(fixture))) != p.read_text():
            return False, f"{p.relative_to(fixture)} was changed"
    got = sorted(p.name for p in (ws / "config").glob("*.json")) if (ws / "config").is_dir() else []
    if got != sorted(WANT["json"]):
        return False, f"config has {got}, want {sorted(WANT['json'])}"
    for name, want in WANT["json"].items():
        try:
            g = json.loads(read(ws, f"config/{name}"))
        except ValueError as e:
            return False, f"config/{name}: not JSON ({e})"
        if g != want:
            keys = sorted(k for k in set(g) | set(want) if g.get(k) != want.get(k))
            return False, f"config/{name}: differs at {keys}: got {[g.get(k) for k in keys][:3]} want {[want.get(k) for k in keys][:3]}"
    if (read(ws, "config/DROPPED.txt") or "").splitlines() != WANT["dropped"]:
        return False, f"config/DROPPED.txt: got {(read(ws, 'config/DROPPED.txt') or '').splitlines()} want {WANT['dropped']}"
    return True, "config matches"
