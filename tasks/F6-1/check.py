from pathlib import Path
from checks import *  # noqa: F401,F403


def check(ws, fixture):
    want = {f"photos/holiday_{i:03d}.jpg": f"jpeg-bytes-{i}\n".encode() for i in range(1, 6)}
    want["notes.txt"] = b"trip photos\n"
    got = {r: b for r, b in files(ws).items() if r.startswith("photos/") or r in want}
    return got == want, f"files: {sorted(got)}"
