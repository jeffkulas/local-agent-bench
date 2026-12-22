from pathlib import Path
from checks import *  # noqa: F401,F403


def check(ws, fixture):
    want = {}
    for rel, b in files(fixture).items():
        if rel.startswith("downloads/"):
            name = rel.split("/")[-1]
            want[f"downloads/{name.rsplit('.', 1)[1]}/{name}"] = b
        else:
            want[rel] = b
    got = {r: b for r, b in files(ws).items() if r.startswith(("downloads/", "keep/"))}
    return got == want, f"files: {sorted(got)}"
