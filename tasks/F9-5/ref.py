import datetime as dt
import re


def holidays(path):
    """Observed days off: a Saturday holiday moves to the Friday before, a Sunday one to the Monday after."""
    out = set()
    for line in open(path).read().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"(\d{4}-\d{2}-\d{2})", line)
        d = dt.date.fromisoformat(m.group(1)) if m else dt.datetime.strptime(" ".join(line.split()[:3]), "%d %b %Y").date()
        if d.weekday() == 5:
            d -= dt.timedelta(days=1)
        elif d.weekday() == 6:
            d += dt.timedelta(days=1)
        out.add(d)
    return out


def between(a, b, hol):
    if b < a:
        return -between(b, a, hol)
    n, d = 0, a
    while d < b:
        d += dt.timedelta(days=1)
        if d.weekday() < 5 and d not in hol:
            n += 1
    return n
