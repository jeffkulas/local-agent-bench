from pathlib import Path
from checks import *  # noqa: F401,F403


def check(ws, fixture):
    want = {r: b for r, b in files(fixture).items() if not (r.startswith("data/") and b == b"")}
    got = {r: b for r, b in files(ws).items() if r.startswith(("data/", "other/"))}
    return got == want, f"files: {sorted(got)}"
