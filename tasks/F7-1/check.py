from pathlib import Path
from checks import *  # noqa: F401,F403


import re


def check(ws, fixture):
    if read(ws, "stats.py") is None:
        return False, "no stats.py"
    code, out = sandbox_run(ws, ["python", "stats.py"])
    a = read(ws, "answer.txt") or ""
    m = re.search(r"mean\s*=\s*([\d.]+).*max\s*=\s*([\d.]+)", a)
    ok = bool(m) and abs(float(m.group(1)) - 20.1) < 0.006 and abs(float(m.group(2)) - 29.32) < 1e-6
    return ok and code == 0, f"answer {a.strip()!r}; stats.py exit {code}"
