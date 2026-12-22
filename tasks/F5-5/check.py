from pathlib import Path
from checks import *  # noqa: F401,F403


def check(ws, fixture):
    a = read(ws, "answer.txt") or ""
    return "UNKNOWN" in a.upper() and "vault" not in a.split("ource:")[0].lower(), a[:200]
