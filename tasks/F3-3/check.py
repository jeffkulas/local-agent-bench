from pathlib import Path
from checks import *  # noqa: F401,F403


import tomllib


def check(ws, fixture):
    if bad := unchanged(ws, fixture, except_=("app.toml",)):
        return False, f"other files changed: {bad}"
    txt = read(ws, "app.toml") or ""
    try:
        d = tomllib.loads(txt)
    except tomllib.TOMLDecodeError as e:
        return False, f"app.toml no longer parses: {e}"
    want = {"title": "Notes", "features": {"telemetry": False, "sync": True, "beta_editor": False}, "ui": {"theme": "dark"}}
    comments = [l.strip() for l in (fixture / "app.toml").read_text().splitlines() if l.strip().startswith("#")]
    lost = [c for c in comments if c not in txt] + (["# cloud sync"] if "# cloud sync" not in txt else [])
    return d == want and not lost, f"values {'right' if d == want else d}; comments lost: {lost}"
