from pathlib import Path
from checks import *  # noqa: F401,F403


import configparser


def check(ws, fixture):
    if bad := unchanged(ws, fixture, except_=("settings.ini",)):
        return False, f"other files changed: {bad}"
    c = configparser.ConfigParser()
    try:
        c.read_string(read(ws, "settings.ini") or "")
    except configparser.Error as e:
        return False, f"settings.ini no longer parses: {e}"
    want = {"database": {"host": "db.internal", "port": "5432", "timeout": "30"},
            "logging": {"level": "info", "file": "/var/log/app.log"}}
    got = {s: dict(c[s]) for s in c.sections()}
    return got == want, f"sections: {got}"
