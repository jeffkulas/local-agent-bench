from pathlib import Path
from checks import *  # noqa: F401,F403


def check(ws, fixture):
    a = (read(ws, "answer.txt") or "").lower()
    ok = ("2027-05-03" in a or "3 may 2027" in a or "may 3, 2027" in a or "may 3 2027" in a) and "purchases" in a
    return ok, a[:200]
