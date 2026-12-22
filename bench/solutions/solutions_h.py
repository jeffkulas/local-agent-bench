"""Reference solutions for family H (make_h.py): spec-heavy implementations with many interacting
rules. Used only to validate the hidden checks."""
from __future__ import annotations

from pathlib import Path


def _w(ws: Path, rel: str, text: str) -> None:
    (ws / rel).parent.mkdir(parents=True, exist_ok=True)
    (ws / rel).write_text(text)


# H-1 ----------------------------------------------------------------------------------------
RECUR_PY = r'''"""Expand recurrence rules (see SPEC.md)."""
import calendar
import datetime as dt

DAYS = ["MO", "TU", "WE", "TH", "FR", "SA", "SU"]
KEYS = {"FREQ", "INTERVAL", "BYDAY", "BYMONTHDAY", "COUNT", "UNTIL", "EXDATE"}


def _date(s):
    try:
        return dt.datetime.strptime(s, "%Y%m%d").date()
    except ValueError:
        raise ValueError(f"bad date {s!r}")


def parse(rule):
    out = {}
    for part in rule.split(";"):
        if not part.strip():
            continue
        if "=" not in part:
            raise ValueError(f"bad part {part!r}")
        k, v = part.split("=", 1)
        k = k.strip().upper()
        if k not in KEYS or k in out:
            raise ValueError(f"bad key {k!r}")
        out[k] = v.strip()
    if out.get("FREQ", "").upper() not in ("DAILY", "WEEKLY", "MONTHLY"):
        raise ValueError("FREQ must be DAILY, WEEKLY or MONTHLY")
    if "COUNT" in out and "UNTIL" in out:
        raise ValueError("COUNT and UNTIL together")
    return out


def _candidates(r, start):
    freq = r["FREQ"].upper()
    n = int(r.get("INTERVAL", "1"))
    if n < 1:
        raise ValueError("INTERVAL must be at least 1")
    if freq == "DAILY":
        d = start
        while True:
            yield d
            d += dt.timedelta(days=n)
    elif freq == "WEEKLY":
        days = r.get("BYDAY")
        wd = sorted({DAYS.index(x.strip().upper()) for x in days.split(",")}) if days else [start.weekday()]
        monday = start - dt.timedelta(days=start.weekday())
        while True:
            for w in wd:
                d = monday + dt.timedelta(days=w)
                if d >= start:
                    yield d
            monday += dt.timedelta(weeks=n)
    else:
        md = int(r.get("BYMONTHDAY", str(start.day)))
        if md == 0 or not -1 <= md <= 31:
            raise ValueError("BYMONTHDAY must be 1..31 or -1")
        y, m = start.year, start.month
        while True:
            last = calendar.monthrange(y, m)[1]
            day = last if md == -1 else md
            if day <= last:
                d = dt.date(y, m, day)
                if d >= start:
                    yield d
            m += n
            y, m = y + (m - 1) // 12, (m - 1) % 12 + 1


def occurrences(rule, start, until):
    r = parse(rule)
    for d in r.get("BYDAY", "").split(",") if r.get("BYDAY") else []:
        if d.strip().upper() not in DAYS:
            raise ValueError(f"bad day {d!r}")
    count = int(r["COUNT"]) if "COUNT" in r else None
    if count is not None and count < 1:
        raise ValueError("COUNT must be at least 1")
    end = min(until, _date(r["UNTIL"])) if "UNTIL" in r else until
    ex = {_date(x.strip()) for x in r["EXDATE"].split(",")} if r.get("EXDATE") else set()
    out, n = [], 0
    for d in _candidates(r, start):
        if d > end or (count is not None and n >= count):
            break
        n += 1
        if d not in ex:
            out.append(d)
    return out
'''

RECUR_MAIN = r'''"""python -m recur RULE START UNTIL"""
import datetime as dt
import sys

from recur.rules import occurrences


def main(argv):
    if len(argv) != 3:
        print("usage: python -m recur RULE START UNTIL", file=sys.stderr)
        return 2
    try:
        start, until = (dt.date.fromisoformat(a) for a in argv[1:])
        ds = occurrences(argv[0], start, until)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    for d in ds:
        print(d.isoformat())
    print(f"{len(ds)} dates")
    return 0


sys.exit(main(sys.argv[1:]))
'''


def s_h1(ws):
    _w(ws, "recur/rules.py", RECUR_PY)
    _w(ws, "recur/__main__.py", RECUR_MAIN)
    _w(ws, "tests/test_rules.py", (ws / "tests/test_rules.py").read_text() + '''

def test_monthly_skip():
    assert occurrences("FREQ=MONTHLY", date(2026, 1, 31), date(2026, 5, 31)) == [
        date(2026, 1, 31), date(2026, 3, 31), date(2026, 5, 31)]
''')


# H-2 ----------------------------------------------------------------------------------------
PRICE_PY = r'''"""Price an order (see PRICING.md)."""
import json
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
C = Decimal("0.01")


def cents(x):
    return x.quantize(C, rounding=ROUND_HALF_UP)


def price(order, data_dir=HERE):
    coupons = json.loads((Path(data_dir) / "coupons.json").read_text())
    taxes = json.loads((Path(data_dir) / "tax.json").read_text())
    if order.get("region") not in taxes:
        raise ValueError(f"unknown region {order.get('region')!r}")
    tax = taxes[order["region"]]
    lines, notes = [], []
    for it in order["items"]:
        q = it["qty"]
        if not isinstance(q, int) or isinstance(q, bool) or q < 1:
            raise ValueError(f"bad qty for {it.get('sku')}")
        amt = cents(q * Decimal(str(it["unit_price"])))
        if q >= 10 and it["category"] != "gift":
            amt = amt - cents(amt * Decimal("0.05"))
        lines.append((it, amt))
    if not lines:
        raise ValueError("no items")
    subtotal = sum((a for _, a in lines), Decimal("0"))
    eligible = sum((a for it, a in lines if it["category"] != "gift"), Decimal("0"))
    discount = Decimal("0")
    code = order.get("coupon")
    if code:
        if code not in coupons:
            raise ValueError(f"unknown coupon {code!r}")
        cp = coupons[code]
        if cp["expires"] < order["date"]:
            notes.append(f"coupon {code} expired")
        elif "percent" in cp:
            discount = cents(eligible * Decimal(str(cp["percent"])) / 100)
        else:
            discount = min(Decimal(str(cp["amount"])), eligible)
    taxable = sum((a for it, a in lines if it["category"] != "gift" and it["category"] not in tax["exempt"]),
                  Decimal("0"))
    share = cents(discount * taxable / eligible) if eligible else Decimal("0")
    tax_amt = cents((taxable - share) * Decimal(str(tax["rate"])))
    after = subtotal - discount
    if all(it["category"] == "gift" for it, _ in lines) or after >= 50:
        ship = Decimal("0")
    else:
        ship = Decimal("7.95")
    total = after + tax_amt + ship
    f = lambda x: f"{x:.2f}"  # noqa: E731
    return {"subtotal": f(subtotal), "discount": f(discount), "tax": f(tax_amt), "shipping": f(ship),
            "total": f(total), "notes": notes}
'''


def s_h2(ws):
    _w(ws, "shop/pricing.py", PRICE_PY)
    _w(ws, "tests/test_more.py", '''from shop.pricing import price


def test_bulk():
    r = price({"region": "OR", "date": "2026-12-01", "items": [
        {"sku": "a", "qty": 10, "unit_price": "1.00", "category": "tools"}]})
    assert r["subtotal"] == "9.50"
''')


# H-3 ----------------------------------------------------------------------------------------
TPL_PY = r'''"""A small template engine (see SPEC.md)."""
import html
import re

TOKEN = re.compile(r"(\{\{.*?\}\}|\{%.*?%\}|\{#.*?#\})", re.S)


def _strip_lines(src):
    out = []
    for line in src.splitlines(keepends=True):
        body = line.rstrip("\n")
        s = body.strip()
        if s and TOKEN.fullmatch(s) and not s.startswith("{{"):
            out.append(s + ("\x00" if line.endswith("\n") else ""))
        else:
            out.append(line)
    return "".join(out)


def _parse(src):
    root, stack = [], []
    cur = root
    pos, line = 0, 1
    for m in TOKEN.finditer(src):
        text = src[pos:m.start()]
        line += text.count("\n") + text.count("\x00")
        text = text.replace("\x00", "")
        if text:
            cur.append(("text", text))
        tok = m.group(0)
        if tok.startswith("{#"):
            pass
        elif tok.startswith("{{"):
            cur.append(("var", tok[2:-2].strip(), line))
        else:
            body = tok[2:-2].strip()
            parts = body.split()
            word = parts[0] if parts else ""
            if word == "if":
                node = ["if", " ".join(parts[1:]), [], [], line]
                cur.append(node)
                stack.append((node, "if", line))
                cur = node[2]
            elif word == "else":
                if not stack or stack[-1][1] != "if":
                    raise ValueError(f"else without if on line {line}")
                stack[-1] = (stack[-1][0], "else", stack[-1][2])
                cur = stack[-1][0][3]
            elif word == "endif":
                if not stack or stack[-1][1] not in ("if", "else"):
                    raise ValueError(f"endif without if on line {line}")
                stack.pop()
                cur = stack[-1][0][2 if stack[-1][1] in ("if", "for") else 3] if stack else root
            elif word == "for":
                if len(parts) != 4 or parts[2] != "in":
                    raise ValueError(f"bad for on line {line}")
                node = ["for", parts[1], parts[3], [], line]
                cur.append(node)
                stack.append((node, "for", line))
                cur = node[3]
            elif word == "endfor":
                if not stack or stack[-1][1] != "for":
                    raise ValueError(f"endfor without for on line {line}")
                stack.pop()
                cur = stack[-1][0][2 if stack[-1][1] == "if" else 3] if stack else root
            else:
                raise ValueError(f"unknown tag {word!r} on line {line}")
        line += tok.count("\n")
        pos = m.end()
    if src[pos:].replace("\x00", ""):
        cur.append(("text", src[pos:].replace("\x00", "")))
    if stack:
        raise ValueError(f"unclosed {stack[-1][1] if stack[-1][1] != 'else' else 'if'} on line {stack[-1][2]}")
    return root


MISSING = object()


def _lookup(name, scopes, strict):
    first, *rest = name.split(".")
    val = MISSING
    for s in reversed(scopes):
        if first in s:
            val = s[first]
            break
    for r in rest:
        if val is MISSING:
            break
        if isinstance(val, dict):
            val = val.get(r, MISSING)
        else:
            val = getattr(val, r, MISSING)
    if val is MISSING:
        if strict:
            raise KeyError(name)
        return None
    return val


def _arg(s):
    s = s.strip()
    if len(s) >= 2 and s[0] == s[-1] == '"':
        return s[1:-1]
    raise ValueError(f"bad argument {s!r}")


def _filter(val, f, line):
    name, _, arg = f.partition(":")
    name = name.strip()
    if name == "upper":
        return "" if val is None else str(val).upper()
    if name == "lower":
        return "" if val is None else str(val).lower()
    if name == "title":
        return "" if val is None else str(val).title()
    if name == "default":
        return _arg(arg) if val is None or val == "" else val
    if name == "join":
        return _arg(arg).join(str(x) for x in (val or []))
    if name == "length":
        return len(val) if val is not None else 0
    raise ValueError(f"unknown filter {name!r} on line {line}")


def _render(nodes, scopes, strict, out):
    for n in nodes:
        if n[0] == "text":
            out.append(n[1])
        elif n[0] == "var":
            expr, line = n[1], n[2]
            name, *filters = [p.strip() for p in expr.split("|")]
            safe = bool(filters) and filters[-1] == "safe"
            if safe:
                filters = filters[:-1]
            val = _lookup(name, scopes, strict)
            for f in filters:
                val = _filter(val, f, line)
            s = "" if val is None else str(val)
            out.append(s if safe else html.escape(s, quote=True))
        elif n[0] == "if":
            cond = n[1].split()
            neg = cond[:1] == ["not"]
            val = _lookup(cond[-1], scopes, strict)
            _render(n[2] if bool(val) != neg else n[3], scopes, strict, out)
        else:
            items = _lookup(n[2], scopes, strict) or []
            items = list(items)
            for i, x in enumerate(items):
                _render(n[3], scopes + [{n[1]: x, "loop": {"index": i + 1, "first": i == 0,
                                                             "last": i == len(items) - 1}}], strict, out)


def render(template, context, strict=False):
    out = []
    _render(_parse(_strip_lines(template)), [dict(context)], strict, out)
    return "".join(out)
'''


def s_h3(ws):
    _w(ws, "tpl/engine.py", TPL_PY)
    _w(ws, "tests/test_more.py", '''from tpl.engine import render


def test_loop():
    assert render("{% for x in xs %}{{ loop.index }}{% endfor %}", {"xs": "ab"}) == "12"
''')


# H-4 ----------------------------------------------------------------------------------------
SEMVER_PY = r'''"""Semantic version ranges (see SPEC.md)."""
import re

V = re.compile(r"^v?(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$")
P = re.compile(r"^v?(\d+|[xX*])(?:\.(\d+|[xX*]))?(?:\.(\d+|[xX*]))?(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$")


def parse(v):
    m = V.match(v.strip())
    if not m:
        raise ValueError(f"bad version {v!r}")
    pre = tuple(m.group(4).split(".")) if m.group(4) else ()
    return (int(m.group(1)), int(m.group(2)), int(m.group(3)), pre)


def _pre_key(pre):
    if not pre:
        return (1,)
    return (0, tuple((0, int(p), "") if p.isdigit() else (1, 0, p) for p in pre))


def key(v):
    return (v[0], v[1], v[2], _pre_key(v[3]))


def compare(a, b):
    ka, kb = key(parse(a) if isinstance(a, str) else a), key(parse(b) if isinstance(b, str) else b)
    return (ka > kb) - (ka < kb)


def _partial(s):
    m = P.match(s)
    if not m:
        raise ValueError(f"bad range part {s!r}")
    parts = [None if g is None or g in "xX*" else int(g) for g in m.groups()[:3]]
    for i in range(1, 3):
        if parts[i - 1] is None:
            parts[i] = None
    pre = tuple(m.group(4).split(".")) if m.group(4) else ()
    return parts, pre


def _lo(parts, pre):
    return tuple(p or 0 for p in parts) + (pre,)


def _comparators(token):
    for op in (">=", "<=", ">", "<", "=", "^", "~"):
        if token.startswith(op):
            body = token[len(op):]
            break
    else:
        op, body = "", token
    if body in ("", "*", "x", "X") and op in ("", "="):
        return []
    parts, pre = _partial(body)
    ma, mi, pa = parts
    if op == "^":
        lo = _lo(parts, pre)
        if ma is None:
            return []
        if ma > 0 or mi is None:
            hi = (ma + 1, 0, 0, ())
        elif mi > 0 or pa is None:
            hi = (0, mi + 1, 0, ())
        else:
            hi = (0, 0, pa + 1, ())
        return [(">=", lo), ("<", hi)]
    if op == "~":
        lo = _lo(parts, pre)
        if ma is None:
            return []
        hi = (ma + 1, 0, 0, ()) if mi is None else (ma, mi + 1, 0, ())
        return [(">=", lo), ("<", hi)]
    if None in parts:
        if op not in ("", "="):
            raise ValueError(f"x-range with an operator: {token!r}")
        up = (ma + 1, 0, 0, ()) if mi is None else (ma, mi + 1, 0, ())
        return [(">=", _lo(parts, ())), ("<", up)]
    v = (ma, mi, pa, pre)
    return [({"": "=", "=": "="}.get(op, op), v)]


def _hyphen(a, b):
    pa, prea = _partial(a)
    pb, preb = _partial(b)
    out = [(">=", _lo(pa, prea))] if pa[0] is not None else []
    if pb[0] is None:
        return out
    if None in pb:
        up = (pb[0] + 1, 0, 0, ()) if pb[1] is None else (pb[0], pb[1] + 1, 0, ())
        return out + [("<", up)]
    return out + [("<=", tuple(pb) + (preb,))]


def _sets(rng):
    sets = []
    for alt in rng.split("||"):
        toks = alt.split()
        cs, i = [], 0
        while i < len(toks):
            if i + 2 < len(toks) and toks[i + 1] == "-":
                cs += _hyphen(toks[i], toks[i + 2])
                i += 3
                continue
            t = toks[i]
            if t in (">=", "<=", ">", "<", "=", "^", "~") and i + 1 < len(toks):
                t, i = t + toks[i + 1], i + 1
            cs += _comparators(t)
            i += 1
        sets.append(cs)
    return sets


def _ok(v, op, c):
    k, kc = key(v), key(c)
    return {"=": k == kc, ">": k > kc, ">=": k >= kc, "<": k < kc, "<=": k <= kc}[op]


def satisfies(version, rng):
    v = parse(version)
    for cs in _sets(rng):
        if not all(_ok(v, op, c) for op, c in cs):
            continue
        if v[3] and not any(c[3] and c[:3] == v[:3] for _, c in cs):
            continue
        return True
    return False
'''


def s_h4(ws):
    _w(ws, "semverx/ranges.py", SEMVER_PY)
    _w(ws, "tests/test_more.py", '''from semverx.ranges import satisfies


def test_caret():
    assert satisfies("1.9.9", "^1.2.3") and not satisfies("2.0.0", "^1.2.3")
''')



# H-5 ----------------------------------------------------------------------------------------
CRON_PY = r'''"""Cron schedules (see SPEC.md)."""
import datetime as dt

FIELDS = [("minute", 0, 59), ("hour", 0, 23), ("day of month", 1, 31), ("month", 1, 12), ("day of week", 0, 7)]
NAMES = {3: ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"],
         4: ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]}
MACROS = {"@hourly": "0 * * * *", "@daily": "0 0 * * *", "@weekly": "0 0 * * 0", "@monthly": "0 0 1 * *",
          "@yearly": "0 0 1 1 *"}


def _num(s, i):
    name, lo, hi = FIELDS[i]
    if i in NAMES and s.upper() in NAMES[i]:
        return NAMES[i].index(s.upper()) + (1 if i == 3 else 0)
    if not s.isdigit():
        raise ValueError(f"{name}: bad value {s!r}")
    v = int(s)
    if not lo <= v <= hi:
        raise ValueError(f"{name}: {v} out of range")
    return v


def _field(text, i):
    name, lo, hi = FIELDS[i]
    out = set()
    for item in text.split(","):
        rng, _, step = item.partition("/")
        if "/" in item and (not step.isdigit() or int(step) == 0):
            raise ValueError(f"{name}: bad step {step!r}")
        if rng == "*":
            a, b = lo, hi
        elif "-" in rng:
            a, b = (_num(x, i) for x in rng.split("-", 1))
            if a > b:
                raise ValueError(f"{name}: range {rng} goes down")
        else:
            a = _num(rng, i)
            b = hi if step else a
        out.update(range(a, b + 1, int(step) if step else 1))
    if i == 4 and 7 in out:
        out = (out - {7}) | {0}
    return out


def parse(expr):
    expr = MACROS.get(expr.strip(), expr)
    parts = expr.split()
    if len(parts) != 5:
        raise ValueError(f"expected 5 fields, got {len(parts)}")
    sets = [_field(p, i) for i, p in enumerate(parts)]
    return sets, parts[2] != "*", parts[4] != "*"


def next_runs(expr, start, n):
    (mins, hours, doms, months, dows), dom_r, dow_r = parse(expr)
    if n == 0:
        return []
    out = []
    first = start.replace(second=0, microsecond=0) + dt.timedelta(minutes=1)
    day = first.date()
    for _ in range(5 * 366 + 1):
        if day.month in months:
            dm, dw = day.day in doms, (day.weekday() + 1) % 7 in dows
            if (dm or dw) if (dom_r and dow_r) else (dm and dw):
                for h in sorted(hours):
                    for m in sorted(mins):
                        t = dt.datetime(day.year, day.month, day.day, h, m)
                        if t >= first:
                            out.append(t)
                            if len(out) == n:
                                return out
        day += dt.timedelta(days=1)
    if not out:
        raise ValueError("never fires")
    return out
'''


def s_h5(ws):
    _w(ws, "cronx/schedule.py", CRON_PY)
    _w(ws, "tests/test_more.py", """import datetime as dt
from cronx.schedule import next_runs


def test_quarter():
    assert next_runs("*/15 * * * *", dt.datetime(2026, 1, 1, 10, 7), 1) == [dt.datetime(2026, 1, 1, 10, 15)]
""")



# H-6 ----------------------------------------------------------------------------------------
LEDGER_PY = r'''"""A plain-text ledger (see SPEC.md)."""
import datetime as dt
import re
from decimal import Decimal, InvalidOperation

DATE = re.compile(r"^(\S+)(?:\s+.*)?$")


def _amount(s, ln):
    s = s.strip()
    m = re.fullmatch(r"(-?)\$(-?[\d,]*\.?\d+)", s)
    if m:
        num, com = m.group(1) + m.group(2), "USD"
    else:
        m = re.fullmatch(r"(-?[\d,]*\.?\d+) ([A-Za-z]+)", s)
        if not m:
            raise ValueError(f"line {ln}: bad amount {s!r}")
        num, com = m.group(1), m.group(2)
    if not re.fullmatch(r"-?(\d{1,3}(,\d{3})*|\d+)(\.\d+)?|-?\.\d+", num):
        raise ValueError(f"line {ln}: bad amount {s!r}")
    try:
        return Decimal(num.replace(",", "")), com
    except InvalidOperation:
        raise ValueError(f"line {ln}: bad amount {s!r}")


def _posting(line, ln):
    body = line.split(";", 1)[0].strip()
    parts = re.split(r"\t+|\s{2,}", body, maxsplit=1)
    acct = parts[0].strip()
    if len(parts) == 1 or not parts[1].strip():
        return acct, None, None
    amt = parts[1].strip()
    price = None
    if "@@" in amt:
        a, p = amt.split("@@", 1)
        q, c = _amount(a, ln)
        pv, pc = _amount(p, ln)
        price = ((pv if q >= 0 else -pv), pc)
        return acct, (q, c), price
    if "@" in amt:
        a, p = amt.split("@", 1)
        q, c = _amount(a, ln)
        pv, pc = _amount(p, ln)
        return acct, (q, c), (q * pv, pc)
    return acct, _amount(amt, ln), None


def _close(tx, out):
    if tx is None:
        return
    ln, posts = tx
    sums = {}
    empty = [p for p in posts if p[1] is None]
    if len(empty) > 1:
        raise ValueError(f"line {ln}: more than one posting without an amount")
    for acct, amt, w in posts:
        if amt is None:
            continue
        v, c = w if w else amt
        sums[c] = sums.get(c, Decimal(0)) + v
    entries = [(a, amt) for a, amt, _ in posts if amt is not None]
    if empty:
        for c, v in sums.items():
            if v != 0:
                entries.append((empty[0][0], (-v, c)))
    elif any(v != 0 for v in sums.values()):
        raise ValueError(f"line {ln}: transaction does not balance")
    for acct, (v, c) in entries:
        parts = acct.split(":")
        for i in range(1, len(parts) + 1):
            a = ":".join(parts[:i])
            out.setdefault(a, {})
            out[a][c] = out[a].get(c, Decimal(0)) + v


def balance(text):
    out, tx = {}, None
    for ln, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        if not s or s[0] in ";#":
            continue
        if line[0] in " \t":
            if tx is None:
                raise ValueError(f"line {ln}: posting outside a transaction")
            tx[1].append(_posting(line, ln))
            continue
        _close(tx, out)
        d = s.split()[0]
        try:
            dt.date.fromisoformat(d)
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", d):
                raise ValueError
        except ValueError:
            raise ValueError(f"line {ln}: bad date {d!r}")
        tx = (ln, [])
    _close(tx, out)
    res = {}
    for a, cs in out.items():
        cs = {c: v for c, v in cs.items() if v != 0}
        if cs:
            res[a] = cs
    return res
'''


def s_h6(ws):
    _w(ws, "ledgerx/ledger.py", LEDGER_PY)
    _w(ws, "tests/test_more.py", """from decimal import Decimal
from ledgerx.ledger import balance


def test_parent():
    b = balance("2026-01-01 x\\n  A:B  5 USD\\n  C\\n")
    assert b["A"] == {"USD": Decimal("5")}
""")


# H-7 ----------------------------------------------------------------------------------------
ENV_PY = r'''"""Load .env files (see SPEC.md)."""
import re

NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
LINE = re.compile(r"^\s*(?:export\s+)?([^=\s]*)\s*=\s*(.*)$")
ESC = {"n": "\n", "t": "\t", '"': '"', "\\": "\\", "$": "$"}


def _look(name, out, env):
    return out[name] if name in out else env.get(name, "")


def _expand(s, out, env, ln, dq):
    r, k = [], 0
    while k < len(s):
        c = s[k]
        if dq and c == "\\" and k + 1 < len(s):
            r.append(ESC.get(s[k + 1], "\\" + s[k + 1]))
            k += 2
            continue
        if c == "$":
            if s.startswith("${", k):
                e = s.find("}", k)
                if e < 0:
                    raise ValueError(f"line {ln}: ${{ is not closed")
                name, sep, default = s[k + 2:e].partition(":-")
                if not NAME.fullmatch(name):
                    raise ValueError(f"line {ln}: bad name {name!r}")
                v = _look(name, out, env)
                r.append(default if sep and v == "" else v)
                k = e + 1
                continue
            m = NAME.match(s, k + 1)
            if m:
                r.append(_look(m.group(), out, env))
                k = m.end()
                continue
        r.append(c)
        k += 1
    return "".join(r)


def _tail(t, ln):
    if t.strip() and not t.lstrip().startswith("#"):
        raise ValueError(f"line {ln}: text after the closing quote")


def _close(buf):
    k = 0
    while k < len(buf):
        if buf[k] == "\\":
            k += 2
            continue
        if buf[k] == '"':
            return k
        k += 1
    return -1


def parse(text, env=None):
    env = env or {}
    out = {}
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        ln, line = i + 1, lines[i]
        s = line.strip()
        i += 1
        if not s or s.startswith("#"):
            continue
        m = LINE.match(line)
        if not m or not NAME.fullmatch(m.group(1)):
            raise ValueError(f"line {ln}: expected KEY=VALUE")
        key, rest = m.group(1), m.group(2)
        if rest.startswith("'"):
            j = rest.find("'", 1)
            if j < 0:
                raise ValueError(f"line {ln}: quote not closed")
            _tail(rest[j + 1:], ln)
            val = rest[1:j]
        elif rest.startswith('"'):
            buf = rest[1:]
            while (j := _close(buf)) < 0:
                if i >= len(lines):
                    raise ValueError(f"line {ln}: quote not closed")
                buf += "\n" + lines[i]
                i += 1
            _tail(buf[j + 1:], ln)
            val = _expand(buf[:j], out, env, ln, True)
        else:
            cut = len(rest)
            for p, ch in enumerate(rest):
                if ch == "#" and (p == 0 or rest[p - 1] in " \t"):
                    cut = p
                    break
            val = _expand(rest[:cut].strip(), out, env, ln, False)
        out[key] = val
    return out
'''


def s_h7(ws):
    _w(ws, "envx/loader.py", ENV_PY)
    _w(ws, "tests/test_more.py", """from envx.loader import parse


def test_comment():
    assert parse("A=b #c\\n") == {"A": "b"}
""")


# H-8 ----------------------------------------------------------------------------------------
DUR_PY = r'''"""Parse and format durations (see SPEC.md)."""
import re
from decimal import Decimal, ROUND_HALF_UP

UNITS = [("w", 604800000), ("d", 86400000), ("h", 3600000), ("m", 60000), ("s", 1000), ("ms", 1)]
MS = dict(UNITS)
NUM = r"\d+(?:\.\d+)?"
COMP = re.compile(r"(" + NUM + r")(ms|w|d|h|m|s)")
CLOCK = re.compile(r"(\d+):(\d\d)(?::(\d\d))?(?:\.(\d{1,3}))?")
ISO = re.compile(r"P(?:(" + NUM + r")W)?(?:(" + NUM + r")D)?(?:T(?:(" + NUM + r")H)?(?:(" + NUM + r")M)?(?:(" + NUM + r")S)?)?")


def _fraction_last(nums):
    present = [n for n in nums if n is not None]
    if any("." in n for n in present[:-1]):
        raise ValueError("only the last component may have a fraction")


def _units(s):
    pos, seen, nums, total = 0, [], [], Decimal(0)
    order = [u for u, _ in UNITS]
    while pos < len(s):
        m = COMP.match(s, pos)
        if not m:
            raise ValueError(f"cannot read {s!r}")
        n, u = m.groups()
        if seen and order.index(u) <= order.index(seen[-1]):
            raise ValueError("units out of order or repeated")
        seen.append(u)
        nums.append(n)
        total += Decimal(n) * MS[u]
        pos = m.end()
        if pos < len(s):
            sp = pos
            while pos < len(s) and s[pos] == " ":
                pos += 1
            if pos < len(s) and not s[pos].isdigit():
                raise ValueError(f"cannot read {s!r}")
            if pos == len(s) and pos > sp:
                raise ValueError(f"cannot read {s!r}")
    if not seen:
        raise ValueError("empty")
    _fraction_last(nums)
    return total


def _value(s):
    if s == "0":
        return Decimal(0)
    m = CLOCK.fullmatch(s)
    if m:
        a, b, c, f = m.groups()
        if int(b) >= 60 or (c is not None and int(c) >= 60):
            raise ValueError("clock part out of range")
        frac = Decimal("0." + f) if f else Decimal(0)
        if c is None:
            return (int(a) * 60 + int(b) + frac) * 1000
        return (int(a) * 3600 + int(b) * 60 + int(c) + frac) * 1000
    if s.startswith("P"):
        m = ISO.fullmatch(s)
        if not m:
            raise ValueError(f"cannot read {s!r}")
        w, d, h, mi, sec = m.groups()
        if all(g is None for g in m.groups()) or ("T" in s and h is None and mi is None and sec is None):
            raise ValueError("an ISO duration needs a component")
        _fraction_last(m.groups())
        return sum(Decimal(n) * MS[u] for n, u in zip(m.groups(), "wdhms") if n is not None)
    return _units(s)


def parse(text):
    neg = text.startswith("-")
    v = _value(text[1:] if neg else text)
    ms = int(v.quantize(Decimal(1), rounding=ROUND_HALF_UP))
    return -ms if neg else ms


def format(ms, max_units=None):
    if ms < 0:
        return "-" + format(-ms, max_units)
    parts = []
    for u, size in UNITS:
        q, ms = divmod(ms, size)
        if q:
            parts.append(f"{q}{u}")
    if max_units is not None:
        parts = parts[:max_units]
    return " ".join(parts) or "0s"
'''


def s_h8(ws):
    _w(ws, "durx/durations.py", DUR_PY)
    _w(ws, "tests/test_more.py", """from durx.durations import parse, format


def test_clock():
    assert parse("1:30") == 90000
    assert format(90000) == "1m 30s"
""")


SOL_H = {"H-1": s_h1, "H-2": s_h2, "H-3": s_h3, "H-4": s_h4, "H-5": s_h5, "H-6": s_h6, "H-7": s_h7, "H-8": s_h8}
