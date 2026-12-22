from pathlib import Path
from checks import *  # noqa: F401,F403


import re


def check(ws, fixture):
    a = (read(ws, "answer.txt") or "").lower()
    body = a.split("source:")[0]
    three = re.search(r"\b(3|three)\s*months", body)
    six = re.search(r"\b(6|six)\s*months", body)
    ok = bool(three and six) and "email" in a and "manual" in a
    return ok, a[:300]
