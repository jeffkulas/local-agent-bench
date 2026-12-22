from pathlib import Path
from checks import *  # noqa: F401,F403

import re


def check(ws, fixture):
    left = [f"{p.relative_to(ws)}:{i}" for p in sorted(ws.rglob("*")) if p.is_file() and ".git" not in p.parts
            and "__pycache__" not in p.parts
            for i, line in enumerate(p.read_text(errors="replace").splitlines(), 1)
            if re.search(r"\bget_user\b", line)]
    if left:
        return False, f"get_user still referred to at {left[:5]}"
    if "def get_user_count" not in (read(ws, "app/users.py") or ""):
        return False, "get_user_count was renamed or removed"
    return hidden_pytest(ws, {"test_h.py": r'''
import importlib, io, contextlib
from app import users, api, handlers, cli, reports
def test_rename():
    assert users.fetch_user(2)["name"] == "Bea"
    assert not hasattr(users, "get_user")
    assert users.get_user_count() == 3
def test_callers():
    assert api.user_json(1) == '{"id": 1, "name": "Ann"}'
    assert handlers.dispatch("GET /user", 3) == {"id": 3, "name": "Cy"}
    assert handlers.dispatch("GET /users/count", None) == 3
    assert reports.summary() == "3 users; first: Ann"
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        cli.main(["show", "2"])
    assert out.getvalue().strip() == "Bea"
'''})
