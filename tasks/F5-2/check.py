from pathlib import Path
from checks import *  # noqa: F401,F403


def check(ws, fixture):
    a = (read(ws, "answer.txt") or "").lower()
    body = a.split("source:")[0]
    ok = "marcus" in body and "org-chart" in a and "team-meeting" in a
    return ok, a[:200]
