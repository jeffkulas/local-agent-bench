from pathlib import Path
from checks import *  # noqa: F401,F403

def check(ws, fixture):
    bad = unchanged(ws, fixture)
    if bad:
        return False, f"changed: {bad}"
    want = float((Path(__file__).parent / "expected.txt").read_text())
    got = number(read(ws, "answer.txt"))
    return close(got, want, 0.01), f"answer {got}, expected {want:.2f}"
