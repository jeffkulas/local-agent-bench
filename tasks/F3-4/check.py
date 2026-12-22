from pathlib import Path
from checks import *  # noqa: F401,F403


def check(ws, fixture):
    if bad := unchanged(ws, fixture, except_=("config/app.yaml", "deploy/env.sh")):
        return False, f"other files changed: {bad}"
    ok = True
    for rel in ("config/app.yaml", "deploy/env.sh"):
        want = (fixture / rel).read_text().replace("/var/cache/app", "/srv/cache/app")
        ok &= read(ws, rel) == want
    return ok, "both files changed exactly" if ok else "a file differs from the expected edit"
