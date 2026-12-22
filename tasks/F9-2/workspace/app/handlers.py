"""Route requests to functions in app/users.py by name (see routes.txt)."""
from pathlib import Path

from app import users

ROUTES = {}
for line in (Path(__file__).parent / "routes.txt").read_text().splitlines():
    if line.strip() and not line.startswith("#"):
        route, name = (x.strip() for x in line.split("="))
        ROUTES[route] = name


def dispatch(route, arg):
    fn = getattr(users, ROUTES[route])
    return fn() if arg is None else fn(arg)
