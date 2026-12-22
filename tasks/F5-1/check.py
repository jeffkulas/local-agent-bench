from pathlib import Path
from checks import *  # noqa: F401,F403


def check(ws, fixture):
    a = (read(ws, "answer.txt") or "").lower()
    ok = ("14 april" in a or "april 14" in a or "2026-04-14" in a) and "team-meeting" in a
    return ok, a[:200]
