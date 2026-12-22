from pathlib import Path
import json
from checks import csv_rows, read

WANT = json.loads((Path(__file__).parent / "want.json").read_text())


def check(ws, fixture):
    got = csv_rows(read(ws, "answers.csv"))
    if not got:
        return False, "answers.csv missing or empty"
    norm = lambda rows: [[c.strip().lower() for c in r] for r in rows if any(c.strip() for c in r)]
    g, w = norm(got), norm(WANT)
    if g[0] != w[0]:
        return False, f"header: got {g[0]}, want {w[0]}"
    gd = {r[0]: r for r in g[1:]}
    wrong = [f"{r[0]}: got {gd.get(r[0])}, want {r}" for r in w[1:] if gd.get(r[0]) != r]
    return (not wrong), ("all rows right" if not wrong else "; ".join(wrong)[:1500])
