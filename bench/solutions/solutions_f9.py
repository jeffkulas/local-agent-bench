"""Reference solutions for family F9 (make_f9.py), and the functions that compute the expected
answers stored with the fixtures. Used only to build and validate the hidden checks."""
from __future__ import annotations

import csv
import datetime as dt
import io
import re
from pathlib import Path


def _w(ws: Path, rel: str, text: str) -> None:
    (ws / rel).parent.mkdir(parents=True, exist_ok=True)
    (ws / rel).write_text(text)


# F9-1 ---------------------------------------------------------------------------------------
def f9_1_answer(ws: Path) -> float:
    fx = {r["month"]: float(r["usd_per_eur"]) for r in csv.DictReader(io.StringIO((ws / "fx.csv").read_text()))}
    seen, total = set(), 0.0
    for r in list(csv.reader(io.StringIO((ws / "sales.csv").read_text())))[1:]:
        if not r or r[1].strip().upper() == "SUBTOTAL":
            continue
        key = tuple(r)
        if key in seen:
            continue
        seen.add(key)
        d = r[0]
        day = dt.date.fromisoformat(d) if re.fullmatch(r"\d{4}-\d{2}-\d{2}", d) else dt.datetime.strptime(d, "%d/%m/%Y").date()
        if r[1].strip().lower() != "north" or not (dt.date(2026, 7, 1) <= day <= dt.date(2026, 9, 30)):
            continue
        amount = int(r[3]) * float(r[4].replace(",", ""))
        if r[5] == "EUR":
            amount *= fx[f"{day:%Y-%m}"]
        total += amount
    return round(total, 2)


# F9-5 ---------------------------------------------------------------------------------------
F9_5_REF = '''import datetime as dt
import re


def holidays(path):
    """Observed days off: a Saturday holiday moves to the Friday before, a Sunday one to the Monday after."""
    out = set()
    for line in open(path).read().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"(\\d{4}-\\d{2}-\\d{2})", line)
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
'''


# F9-6 ---------------------------------------------------------------------------------------
LOG = re.compile(r"^(\S+Z) \w+ req=\S+ user=(\S+) path=(\S+) status=(\d+)")


def f9_6_answer(ws: Path) -> int:
    reqs = []
    for line in (ws / "app.log").read_text().splitlines():
        m = LOG.match(line)
        if m:
            reqs.append((dt.datetime.strptime(m.group(1), "%Y-%m-%dT%H:%M:%SZ"), m.group(2), m.group(3), int(m.group(4))))
    bad = set()
    for t, u, p, s in reqs:
        if s < 500 or u == "-":
            continue
        if not any(u2 == u and p2 == p and s2 < 400 and 0 < (t2 - t).total_seconds() <= 60 for t2, u2, p2, s2 in reqs):
            bad.add(u)
    return len(bad)


# F9-10 --------------------------------------------------------------------------------------
def f9_10_rows(ws: Path) -> list[list[str]]:
    def parse(name, when):
        out = {}
        for r in csv.DictReader(io.StringIO((ws / name).read_text())):
            e = r["email"].strip().lower()
            if e:
                out[e] = {**r, "email": e, "t": when(r["updated_at"])}
        return out
    a = parse("a.csv", lambda s: dt.datetime.fromisoformat(s).astimezone(dt.timezone.utc))
    b = parse("b.csv", lambda s: dt.datetime.fromtimestamp(int(s), dt.timezone.utc))
    rows = [["email", "name", "phone", "updated_at"]]
    for e in sorted(a.keys() | b.keys()):
        both = [x for x in (a.get(e), b.get(e)) if x]
        both.sort(key=lambda x: x["t"], reverse=True)          # newest first
        new, old = both[0], both[-1]
        pick = lambda f: new[f] if new[f] or len(both) == 1 else old[f]
        rows.append([e, pick("name"), pick("phone"), new["t"].strftime("%Y-%m-%dT%H:%M:%SZ")])
    return rows


# Reference solutions ------------------------------------------------------------------------
def s9_1(ws):
    _w(ws, "answer.txt", f"{f9_1_answer(ws):.2f}\n")


def s9_2(ws):
    for p in ws.rglob("*"):
        if p.is_file() and ".git" not in p.parts:
            t = p.read_text()
            if re.search(r"\bget_user\b", t):
                p.write_text(re.sub(r"\bget_user\b", "fetch_user", t))


def s9_3(ws):
    _w(ws, "billing/checkout.py", '''from decimal import ROUND_HALF_UP, Decimal

from billing.coupons import COUPONS


def total(lines, coupon=None):
    """Total in cents for these lines, with the coupon applied if one is given (CONVENTIONS.md)."""
    pct = 0
    if coupon is not None:
        code = coupon.strip().upper()
        if code not in COUPONS:
            raise ValueError(f"unknown coupon: {code}")
        pct = COUPONS[code]
    out = 0
    for line in lines:
        amount = line.cents * line.qty
        if pct and line.kind == "item":
            off = int((Decimal(amount) * pct / 100).quantize(Decimal(1), rounding=ROUND_HALF_UP))
            amount = max(0, amount - off)
        out += amount
    return out
''')
    _w(ws, "tests/test_coupon.py", '''from billing.checkout import total
from billing.models import Line


def test_coupon():
    assert total([Line("a", 150, 1)], "tiny") == 145
''')


def s9_4(ws):
    _w(ws, "pager.py", (ws / "pager.py").read_text().replace("return n_items // per_page", "return -(-n_items // per_page)"))
    _w(ws, "export.py", (ws / "export.py").read_text().replace("range(1, total_pages(len(items), per_page))",
                                                              "range(1, total_pages(len(items), per_page) + 1)"))
    _w(ws, "tests/test_export.py", '''from export import all_pages


def test_uneven():
    items = list(range(10))
    assert [x for p in all_pages(items, 3) for x in p] == items
''')


def s9_5(ws):
    ref = F9_5_REF.replace("def holidays(path):", "def holidays(path=None):").replace(
        "open(path)", "open(path or HOLIDAYS_FILE)")
    _w(ws, "workdays.py", "from pathlib import Path\n\nHOLIDAYS_FILE = Path(__file__).parent / 'holidays.txt'\n\n" + ref
       + "\n\ndef business_days_between(start, end):\n    return between(start, end, holidays())\n")


def s9_6(ws):
    _w(ws, "answer.txt", f"{f9_6_answer(ws)}\n")


def s9_7(ws):
    _w(ws, "todo/store.py", '''"""Items live in todo.tsv in the current folder: done (0/1), text, due (YYYY-MM-DD or empty)."""
from pathlib import Path

FILE = Path("todo.tsv")
OLD = Path("todo.txt")


def migrate():
    if OLD.exists() and not FILE.exists():
        items = [{"done": l.startswith("[x]"), "text": l[4:], "due": ""} for l in OLD.read_text().splitlines() if l.strip()]
        save(items)
        OLD.rename("todo.txt.bak")


def load():
    migrate()
    if not FILE.exists():
        return []
    out = []
    for line in FILE.read_text().splitlines():
        if line.strip():
            done, text, due = (line.split("\\t") + ["", ""])[:3]
            out.append({"done": done == "1", "text": text, "due": due})
    return out


def save(items):
    FILE.write_text("".join(f"{int(i['done'])}\\t{i['text']}\\t{i['due']}\\n" for i in items))
''')
    _w(ws, "todo/cli.py", '''import datetime as dt
import os

from todo import store


def today():
    t = os.environ.get("TODO_TODAY")
    return dt.date.fromisoformat(t) if t else dt.date.today()


def main(argv):
    items = store.load()
    if argv[:1] == ["add"]:
        args, due = argv[1:], ""
        if "--due" in args:
            k = args.index("--due")
            due = args[k + 1]
            args = args[:k] + args[k + 2:]
        items.append({"done": False, "text": " ".join(args), "due": due})
        store.save(items)
    elif argv[:1] == ["done"]:
        items[int(argv[1]) - 1]["done"] = True
        store.save(items)
    elif argv[:1] == ["list"]:
        now = today()
        num = list(enumerate(items, 1))
        late = [x for x in num if not x[1]["done"] and x[1]["due"] and dt.date.fromisoformat(x[1]["due"]) < now]
        late.sort(key=lambda x: (x[1]["due"], x[0]))
        rest = [x for x in num if x not in late]
        for n, i in late + rest:
            line = f"{n}. [{'x' if i['done'] else ' '}] {i['text']}" + (f" (due {i['due']})" if i["due"] else "")
            print(("! " if (n, i) in late else "") + line)
    else:
        print("usage: python -m todo add TEXT [--due YYYY-MM-DD] | list | done N")
        return 2
    return 0
''')
    _w(ws, "pyproject.toml", (ws / "pyproject.toml").read_text().replace('"1.2.0"', '"1.3.0"'))
    _w(ws, "CHANGELOG.md", (ws / "CHANGELOG.md").read_text().replace(
        "# Changelog\n", "# Changelog\n\n## 1.3.0\n- Due dates (`add TEXT --due YYYY-MM-DD`); overdue items listed first.\n"
        "- Items are stored in todo.tsv; todo.txt is converted on first use.\n"))


def s9_8(ws):
    _w(ws, "config/merge.py", '''import copy


def merge(base, override):
    """See SPEC.md."""
    out = copy.deepcopy(base)
    for k, v in override.items():
        if k.startswith("+"):
            name = k[1:]
            if name in out and not isinstance(out[name], list):
                raise TypeError(f"{name} is not a list")
            out[name] = out.get(name, []) + copy.deepcopy(v)
        elif v is None:
            out.pop(k, None)
        elif isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out
''')


def s9_9(ws):
    _w(ws, "answer.txt", "2027-04-29 (notes/vendor-sync.md)\n")


def s9_10(ws):
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(f9_10_rows(ws))
    _w(ws, "customers.csv", buf.getvalue())


SOL_F9 = {"F9-1": s9_1, "F9-2": s9_2, "F9-3": s9_3, "F9-4": s9_4, "F9-5": s9_5, "F9-6": s9_6, "F9-7": s9_7,
          "F9-8": s9_8, "F9-9": s9_9, "F9-10": s9_10}
