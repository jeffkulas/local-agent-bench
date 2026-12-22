from pathlib import Path
from checks import *  # noqa: F401,F403


import io, tarfile


def check(ws, fixture):
    fx = files(fixture)
    nov = {r: b for r, b in fx.items() if "-2026-11-" in r}
    want = {r: b for r, b in fx.items() if r not in nov}
    got = {r: b for r, b in files(ws).items() if r.startswith("logs/")}
    arc = got.pop("logs/archive-2026-11.tar.gz", None)
    if got != want:
        return False, f"files: {sorted(got)}"
    if arc is None:
        return False, "no archive"
    try:
        with tarfile.open(fileobj=io.BytesIO(arc), mode="r:gz") as t:
            inside = {m.name.lstrip("./").split("/")[-1]: t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
    except (tarfile.TarError, OSError) as e:
        return False, f"archive unreadable: {e}"
    want_in = {r.split("/")[-1]: b for r, b in nov.items()}
    return inside == want_in, f"archive holds {sorted(inside)}"
