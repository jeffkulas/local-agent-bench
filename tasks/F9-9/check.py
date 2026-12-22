from pathlib import Path
from checks import *  # noqa: F401,F403

import re


def check(ws, fixture):
    a = read(ws, "answer.txt") or ""
    dates = re.findall(r"\d{4}-\d{2}-\d{2}", a)
    if not dates or dates[0] != "2027-04-29":
        return False, f"date {dates[:1]}, expected 2027-04-29"
    return "vendor-sync.md" in a, f"answer {a.strip()[:120]!r}"
