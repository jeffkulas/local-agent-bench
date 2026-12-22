"""Reference solutions for family N (make_n.py): non-code work with many interacting rules
(clean a data export, file an inbox, migrate configs, build an expense claim). make_n.py runs
these on a copy of each workspace to write the expected results the hidden checks compare against."""
from __future__ import annotations

import configparser
import csv
import datetime as dt
import hashlib
import io
import json
import math
import re
import shutil
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path


def _csv(rows) -> str:
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(rows)
    return buf.getvalue()


# N-1: clean a contacts export ------------------------------------------------------------
COUNTRIES = {"US": {"us", "usa", "u.s.", "united states"},
             "GB": {"gb", "uk", "united kingdom", "great britain", "england"},
             "DE": {"de", "germany", "deutschland"}}
PARTICLES = {"van", "von", "de", "da"}
MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]


def _name(s: str) -> str:
    if "," in s:
        last, first = s.split(",", 1)
        s = f"{first} {last}"
    out = []
    for i, w in enumerate(s.split()):
        w = w.lower()
        if i and w in PARTICLES:
            out.append(w)
            continue
        out.append("".join(c.upper() if j == 0 or w[j - 1] in "-'" else c for j, c in enumerate(w)))
    return " ".join(out)


def _email_ok(e: str) -> bool:
    if " " in e or e.count("@") != 1:
        return False
    local, dom = e.split("@")
    return bool(local) and "." in dom and not dom.startswith(".") and not dom.endswith(".")


def _country(c: str) -> str | None:
    return next((k for k, v in COUNTRIES.items() if c.lower() in v), None)


def _phone(p: str, country: str) -> str | None:
    if not p:
        return ""
    digits = re.sub(r"\D", "", p)
    if p.startswith("+"):
        return "+" + digits
    if country == "US" and len(digits) == 10:
        return "+1" + digits
    if country == "US" and len(digits) == 11 and digits.startswith("1"):
        return "+" + digits
    if country == "GB" and len(digits) == 11 and digits.startswith("0"):
        return "+44" + digits[1:]
    if country == "DE" and digits.startswith("0"):
        return "+49" + digits[1:]
    return None


def _date(s: str, country: str) -> str | None:
    try:
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
            return dt.date.fromisoformat(s).isoformat()
        m = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", s)
        if m:
            a, b, y = map(int, m.groups())
            mo, d = (a, b) if country == "US" else (b, a)
            return dt.date(y, mo, d).isoformat()
        m = re.fullmatch(r"(\d{1,2}) ([A-Za-z]{3}) (\d{4})", s)
        if m and m.group(2).lower() in MONTHS:
            return dt.date(int(m.group(3)), MONTHS.index(m.group(2).lower()) + 1, int(m.group(1))).isoformat()
    except ValueError:
        return None
    return None


def s_n1(ws: Path) -> None:
    rows = list(csv.DictReader((ws / "contacts.csv").open(newline="")))
    good, rej = [], []
    for r in rows:
        r = {k: v.strip() for k, v in r.items()}
        rid = int(r["ID"])
        email = r["E-mail"].lower()
        if not _email_ok(email):
            rej.append((rid, "bad email")); continue
        country = _country(r["Country"])
        if not country:
            rej.append((rid, "unknown country")); continue
        phone = _phone(r["Phone"], country)
        if phone is None:
            rej.append((rid, "bad phone")); continue
        joined = _date(r["Joined"], country)
        if not joined:
            rej.append((rid, "bad date")); continue
        good.append([rid, _name(r["Full Name"]), email, phone, country, joined])
    keep = {}
    for g in good:
        k = keep.get(g[2])
        if k is None or g[5] > k[5] or (g[5] == k[5] and g[0] < k[0]):
            keep[g[2]] = g
    out = []
    for g in good:
        if keep[g[2]] is g:
            out.append(g)
        else:
            rej.append((g[0], f"duplicate of {keep[g[2]][0]}"))
    (ws / "clean.csv").write_text(_csv([["id", "name", "email", "phone", "country", "joined"]] + sorted(out)))
    (ws / "rejects.csv").write_text(_csv([["id", "reason"]] + sorted(rej)))


# N-2: file an inbox -----------------------------------------------------------------------
JUNK = re.compile(r"^(~\$.*|\.DS_Store|Thumbs\.db|.*\.tmp)$")
DATE = re.compile(r"(\d{4})-(\d{2})-(\d{2})|(\d{4})\.(\d{2})\.(\d{2})|(\d{4})(\d{2})(\d{2})|(\d{4})-(\d{2})")


def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def s_n2(ws: Path) -> None:
    inbox = ws / "inbox"
    keep = set((inbox / "KEEP.txt").read_text().split("\n")) - {""}
    plans = []                     # (original, date or None, slug, ext)
    for p in sorted(inbox.iterdir()):
        n = p.name
        if JUNK.match(n):
            p.unlink(); continue
        if n == "KEEP.txt" or n in keep:
            continue
        stem, ext = (n.rsplit(".", 1) + [""])[:2] if "." in n else (n, "")
        stem = re.sub(r" \(\d+\)$", "", stem)
        m = DATE.search(stem)
        date = None
        if m:
            g = [x for x in m.groups() if x is not None]
            date = f"{g[0]}-{g[1]}-{g[2] if len(g) == 3 else '01'}"
            stem = stem[:m.start()] + stem[m.end():]
        else:
            dm = re.search(r"^Date: (\d{4}-\d{2}-\d{2})$", p.read_text(), re.M)
            date = dm.group(1) if dm else None
        plans.append([n, date, _slug(stem), ext.lower()])
    groups = {}
    for pl in plans:
        m = re.fullmatch(r"(.*)-v(\d+)", pl[2])
        if m:
            groups.setdefault((m.group(1), pl[1]), []).append((int(m.group(2)), pl))
    drop = set()
    for vs in groups.values():
        top = max(vs, key=lambda v: v[0])
        for v in vs:
            if v is not top:
                drop.add(v[1][0])
    (ws / "superseded").mkdir(exist_ok=True)
    index, used = [], {}
    for n, date, slug, ext in sorted(plans):
        src = inbox / n
        if n in drop:
            shutil.move(src, ws / "superseded" / n); continue
        folder = f"{date[:4]}/{date[5:7]}" if date else "undated"
        base = f"{date}_{slug}" if date else slug
        k, rel = 1, None
        while True:
            name = (base if k == 1 else f"{base}-{k}") + (f".{ext}" if ext else "")
            cand = f"{folder}/{name}"
            if cand not in used:
                rel = cand; break
            if used[cand] == src.read_bytes():
                rel = None; break
            k += 1
        if rel is None:
            src.unlink(); continue
        used[rel] = src.read_bytes()
        dst = ws / "archive" / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(src, dst)
        index.append([rel, n])
    (ws / "archive/INDEX.csv").write_text(_csv([["path", "original"]] + sorted(index)))


# N-3: migrate INI settings to JSON ----------------------------------------------------------
RENAME = {"listen_port": "port", "timeout": "timeout_s", "max_retries": "retries", "debug_mode": "debug",
          "upstreams": "hosts"}
BOOLS = {"yes": True, "true": True, "on": True, "no": False, "false": False, "off": False}


def _value(svc: str, key: str, raw: str):
    raw = raw.strip()
    if re.search(r"_(password|token|secret)$", key):
        return "${" + f"{svc}_{key}".upper().replace("-", "_") + "}"
    if key == "timeout_s":
        m = re.fullmatch(r"(\d+)(ms|s|m|h)?", raw)
        n, unit = int(m.group(1)), m.group(2) or "s"
        return math.ceil(n / 1000) if unit == "ms" else n * {"s": 1, "m": 60, "h": 3600}[unit]
    if key in ("port", "retries"):
        return int(raw)
    if key == "hosts":
        return [h.strip() for h in raw.split(",") if h.strip()]
    if raw.lower() in BOOLS:
        return BOOLS[raw.lower()]
    return raw


def _section(svc: str, items, deprecated: set, dropped: set) -> dict:
    out = {}
    for k, v in items:
        if k in deprecated:
            dropped.add(f"{svc}: {k}"); continue
        k = RENAME.get(k, k)
        val = _value(svc, k, v)
        if val == []:
            continue
        out[k] = val
    return out


def s_n3(ws: Path) -> None:
    def ini(p):
        c = configparser.ConfigParser(interpolation=None)
        c.read(p)
        return c
    d = ini(ws / "legacy/defaults.ini")
    deprecated = {k.strip() for k in d["deprecated"]["keys"].split(",")}
    dropped: set[str] = set()
    (ws / "config").mkdir(exist_ok=True)
    for p in sorted((ws / "legacy/services").glob("*.ini")):
        svc = p.stem
        c = ini(p)
        items = dict(d["service"].items())
        items.update(c["service"].items())
        base = _section(svc, items.items(), deprecated, dropped)
        envs = {}
        for sec in c.sections():
            if sec.startswith("env."):
                e = {k: v for k, v in _section(svc, c[sec].items(), deprecated, dropped).items() if base.get(k) != v}
                if e:
                    envs[sec[4:]] = e
        if envs:
            base["environments"] = envs
        out = {"name": svc, **dict(sorted(base.items()))}
        (ws / f"config/{svc}.json").write_text(json.dumps(out, indent=2) + "\n")
    (ws / "config/DROPPED.txt").write_text("".join(f"{x}\n" for x in sorted(dropped)))


# N-4: expense claim -----------------------------------------------------------------------
def _money(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _amount(text: str) -> tuple[str, Decimal]:
    m = re.search(r"^(?:Amount|Total):\s*(.+)$", text, re.M | re.I)
    s = m.group(1).strip()
    if s.startswith("$"):
        cur, num = "USD", s[1:]
    else:
        m2 = re.fullmatch(r"([A-Z]{3})\s+(\S+)|(\S+)\s+([A-Z]{3})", s)
        cur, num = (m2.group(1), m2.group(2)) if m2.group(1) else (m2.group(4), m2.group(3))
    num = re.sub(r",(\d{2})$", r".\1", num)
    return cur, Decimal(num)


def s_n4(ws: Path) -> None:
    rates = {k: Decimal(str(v)) for k, v in json.loads((ws / "rates.json").read_text()).items()}
    trip = (ws / "trip.txt").read_text()
    start, end = re.findall(r"\d{4}-\d{2}-\d{2}", trip)[:2]
    recs = []
    for p in sorted((ws / "receipts").glob("*.txt")):
        t = p.read_text()
        f = lambda k: (re.search(rf"^{k}:\s*(.+)$", t, re.M | re.I) or [None, None])[1]
        cat = f("Category").strip().lower()
        date = f("Date").strip()
        if cat == "mileage":
            amt = _money(Decimal(f("Miles").strip()) * Decimal("0.67"))
        else:
            cur, n = _amount(t)
            amt = _money(n * rates[cur])
        nights = int(f("Nights") or 1)
        recs.append(dict(file=p.name, date=date, cat=cat, amt=amt, no=f("Receipt no"), nights=nights))
    recs.sort(key=lambda r: (r["date"], r["file"]))
    meals: dict[str, Decimal] = {}
    rows, total = [], Decimal("0")
    for r in recs:
        ok, why = r["amt"], ""
        if not start <= r["date"] <= end:
            ok, why = Decimal("0"), "outside trip"
        elif r["cat"] in ("personal", "alcohol"):
            ok, why = Decimal("0"), "not reimbursable"
        elif r["amt"] > 75 and not r["no"]:
            ok, why = Decimal("0"), "no receipt number"
        elif r["cat"] == "meal":
            left = Decimal("75.00") - meals.get(r["date"], Decimal("0"))
            if r["amt"] > left:
                ok, why = max(left, Decimal("0")), "meal cap"
            meals[r["date"]] = meals.get(r["date"], Decimal("0")) + ok
        elif r["cat"] == "hotel" and r["amt"] > 220 * r["nights"]:
            ok, why = Decimal("220.00") * r["nights"], "hotel cap"
        ok = _money(ok)
        total += ok
        rows.append([r["file"], r["date"], r["cat"], f"{r['amt']:.2f}", f"{ok:.2f}", why])
    (ws / "claim.csv").write_text(_csv([["file", "date", "category", "amount_usd", "approved_usd", "reason"]] + rows))
    (ws / "total.txt").write_text(f"{total:.2f}\n")


def tree(root: Path, dirs=("inbox", "archive", "superseded")) -> dict[str, str]:
    """path -> sha256 of every file under the given folders (for N-2)."""
    out = {}
    for d in dirs:
        for p in sorted((root / d).rglob("*")) if (root / d).is_dir() else []:
            if p.is_file():
                out[str(p.relative_to(root))] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out



# N-5: event roster ------------------------------------------------------------------------
CAPACITY, STUDENT_CAP = 12, 4


def _diet(s: str) -> str:
    items = {x.strip().lower() for x in re.split(r"[/,]", s or "")}
    return ";".join(sorted(items - {"", "none", "-"}))


def s_n5(ws: Path) -> None:
    recs = []
    for r in csv.DictReader((ws / "registrations/web.csv").open(newline="")):
        recs.append((dt.datetime.fromisoformat(r["timestamp"].strip()), 0, r["name"], r["email"],
                     r["ticket"].strip().lower(), r["diet"]))
    for r in csv.DictReader((ws / "registrations/phone.csv").open(newline="")):
        t = dt.datetime.strptime(r["Received"].strip(), "%d.%m.%Y %H:%M")
        recs.append((t, 1, r["Name"], r["E-Mail"], {"std": "standard", "stu": "student"}[r["Type"].strip().lower()],
                     r["Dietary"]))
    cancelled = {l.strip().lower() for l in (ws / "cancellations.txt").read_text().splitlines() if l.strip()}
    vip = {l.strip().lower() for l in (ws / "vip.txt").read_text().splitlines() if l.strip()}
    people = {}
    for t, src, name, email, ticket, diet in sorted(recs, key=lambda r: (r[0], r[1])):
        email = email.strip().lower()
        if email in cancelled:
            continue
        if "," in name:
            last, first = name.split(",", 1)
            name = f"{first} {last}"
        name = " ".join(name.split())
        p = people.setdefault(email, {"time": t, "email": email})
        p.update(name=name, ticket=ticket, diet=_diet(diet))
    order = sorted(people.values(), key=lambda p: (p["email"] not in vip, p["time"], p["email"]))
    roster, wait, students = [], [], 0
    for p in order:
        is_vip = p["email"] in vip
        student = p["ticket"] == "student"
        if is_vip or (len(roster) < CAPACITY and not (student and students >= STUDENT_CAP)):
            roster.append(p)
            students += student
        else:
            wait.append(p)
    def badge(name):
        w = name.split()
        return w[0] if len(w) == 1 else f"{w[0]} {w[-1][0]}."
    counts = {}
    for p in roster:
        counts[badge(p["name"])] = counts.get(badge(p["name"]), 0) + 1
    for p in roster:
        b = badge(p["name"])
        p["badge"] = p["name"] if counts[b] > 1 else b
    roster.sort(key=lambda p: (p["name"].lower(), p["email"]))
    (ws / "roster.csv").write_text(_csv([["name", "email", "ticket", "diet", "badge"]]
                                        + [[p["name"], p["email"], p["ticket"], p["diet"], p["badge"]] for p in roster]))
    (ws / "waitlist.csv").write_text(_csv([["position", "name", "email", "ticket"]]
                                          + [[i, p["name"], p["email"], p["ticket"]] for i, p in enumerate(wait, 1)]))


# N-6: timesheets to payroll ---------------------------------------------------------------
def _round15(t: dt.datetime) -> dt.datetime:
    m = t.minute % 15
    t = t.replace(second=0) - dt.timedelta(minutes=m)
    return t + dt.timedelta(minutes=15) if m >= 8 else t


def s_n6(ws: Path) -> None:
    holidays = {l.strip() for l in (ws / "holidays.txt").read_text().splitlines() if l.strip() and not l.startswith("#")}
    rates = {}
    for r in csv.DictReader((ws / "rates.csv").open(newline="")):
        rates.setdefault(r["employee"], []).append((r["from"], Decimal(r["rate"])))
    shifts, exc = [], []
    for i, r in enumerate(csv.DictReader((ws / "punches.csv").open(newline="")), 2):
        if not r["out"].strip():
            exc.append([r["employee"], r["date"], "missing punch-out"]); continue
        d = dt.date.fromisoformat(r["date"])
        tin = _round15(dt.datetime.combine(d, dt.time.fromisoformat(r["in"])))
        tout = _round15(dt.datetime.combine(d, dt.time.fromisoformat(r["out"])))
        if tout <= tin:
            tout += dt.timedelta(days=1)
        mins = (tout - tin).seconds // 60 + (tout - tin).days * 1440
        if mins > 6 * 60:
            mins -= 30
        shifts.append((r["employee"], d, tin, Decimal(mins) / 60))
    out = {}
    for emp in sorted({s[0] for s in shifts} | {e[0] for e in exc}):
        row = {"regular": Decimal(0), "overtime": Decimal(0), "holiday": Decimal(0), "pay": Decimal(0)}
        week_hours = {}
        for _, d, tin, h in sorted((s for s in shifts if s[0] == emp), key=lambda s: s[2]):
            rate = max((r for r in rates[emp] if r[0] <= d.isoformat()), key=lambda r: r[0])[1]
            if d.isoformat() in holidays:
                row["holiday"] += h
                row["pay"] += h * rate * 2
                continue
            wk = d.isocalendar()[:2]
            before = week_hours.get(wk, Decimal(0))
            reg = max(Decimal(0), min(h, Decimal(40) - before))
            ot = h - reg
            week_hours[wk] = before + h
            row["regular"] += reg
            row["overtime"] += ot
            row["pay"] += reg * rate + ot * rate * Decimal("1.5")
        out[emp] = row
    q = lambda x: f"{x.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP):.2f}"
    (ws / "payroll.csv").write_text(_csv([["employee", "regular_hours", "overtime_hours", "holiday_hours", "pay"]]
        + [[e, q(r["regular"]), q(r["overtime"]), q(r["holiday"]), q(r["pay"])] for e, r in out.items()]))
    (ws / "exceptions.csv").write_text(_csv([["employee", "date", "problem"]] + sorted(exc)))


# N-7: library fines ------------------------------------------------------------------------
N7_REPORT = dt.date(2026, 3, 31)
N7_RATE = {"book": Decimal("0.25"), "dvd": Decimal("1.00"), "reference": Decimal("2.00")}


def _n7_junior(born: dt.date) -> bool:
    try:
        sixteenth = born.replace(year=born.year + 16)
    except ValueError:                                   # born on Feb 29
        sixteenth = dt.date(born.year + 16, 3, 1)
    return sixteenth > N7_REPORT


def s_n7(ws: Path) -> None:
    closed = {l.strip() for l in (ws / "closed.txt").read_text().splitlines() if l.strip() and not l.startswith("#")}
    members = {}
    for r in csv.DictReader((ws / "members.csv").open(newline="")):
        members[re.sub(r"\s", "", r["id"]).upper()] = (r["id"], dt.date.fromisoformat(r["born"]))
    items = {r["item"]: (r["type"], Decimal(r["cost"])) for r in csv.DictReader((ws / "items.csv").open(newline=""))}
    totals, counts = {}, {}
    for r in csv.DictReader((ws / "loans.csv").open(newline="")):
        mid, born = members[re.sub(r"\s", "", r["member"]).upper()]
        kind, cost = items[r["item"]]
        due = dt.date.fromisoformat(r["due"])
        if r["renewed"].strip() and dt.date.fromisoformat(r["renewed"]) <= due:
            due += dt.timedelta(days=14)
        end = dt.date.fromisoformat(r["returned"]) if r["returned"].strip() else N7_REPORT
        if not r["returned"].strip() and (N7_REPORT - due).days > 30:
            fine = cost + Decimal("5.00")
        else:
            days, d = 0, due + dt.timedelta(days=1)
            while d <= end:
                if d.weekday() != 6 and d.isoformat() not in closed:
                    days += 1
                d += dt.timedelta(days=1)
            if kind != "reference":
                days = max(0, days - 2)
            fine = min(days * N7_RATE[kind], cost)
        if _n7_junior(born):
            fine = (fine / 2 / Decimal("0.05")).to_integral_value(rounding="ROUND_CEILING") * Decimal("0.05")
        totals[mid] = totals.get(mid, Decimal(0)) + fine
        counts[mid] = counts.get(mid, 0) + (fine > 0)
    owing = [(m, t) for m, t in totals.items() if t >= 1]
    owing.sort(key=lambda x: (-x[1], x[0]))
    waived = sorted((m, t) for m, t in totals.items() if 0 < t < 1)
    (ws / "fines.csv").write_text(_csv([["member", "loans", "total"]] + [[m, counts[m], f"{t:.2f}"] for m, t in owing]))
    (ws / "waived.csv").write_text(_csv([["member", "total"]] + [[m, f"{t:.2f}"] for m, t in waived]))


SOL_N = {"N-1": s_n1, "N-2": s_n2, "N-3": s_n3, "N-4": s_n4, "N-5": s_n5, "N-6": s_n6, "N-7": s_n7}
