from pathlib import Path
from checks import *  # noqa: F401,F403


def check(ws, fixture):
    want = (fixture / "config.yaml").read_text().replace("  port: 8080   # public port", "  port: 9090   # public port")
    got = read(ws, "config.yaml")
    if bad := unchanged(ws, fixture, except_=("config.yaml",)):
        return False, f"other files changed: {bad}"
    if got == want:
        return True, "exact"
    import yaml
    try:
        d = yaml.safe_load(got or "")
    except yaml.YAMLError as e:
        return False, f"config.yaml no longer parses: {e}"
    ok = d == {"server": {"host": "0.0.0.0", "port": 9090, "workers": 4}, "database": {"host": "db.internal", "port": 5432}}
    lost = [l for l in (fixture / "config.yaml").read_text().splitlines() if l.strip().startswith("#") and l not in (got or "")]
    return ok and not lost, f"values {'right' if ok else 'wrong'}; comments lost: {lost}"
