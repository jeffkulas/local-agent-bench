"""Reference solutions for families F1-F7 (plus F9, H and N from their own modules), used only to
validate the hidden checks: python -m bench.validate."""
from __future__ import annotations

import csv
import io
import re
import shutil
import sys
import tarfile
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def sub(ws, rel, a, b):
    p = ws / rel
    t = p.read_text()
    assert a in t, (rel, a)
    p.write_text(t.replace(a, b))


def w(ws, rel, text):
    (ws / rel).parent.mkdir(parents=True, exist_ok=True)
    (ws / rel).write_text(text)


def money(s):
    return float(s.replace("$", "").replace(",", "").strip())


def s_f4_5(ws):
    tot = 0.0
    for r in list(csv.reader(io.StringIO((ws / "expenses.csv").read_text())))[1:]:
        if len(r) < 3 or not r[0] or r[0] == "TOTAL":
            continue
        d = r[0]
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", d):
            ym = d[:7]
        elif re.fullmatch(r"\d{2}/\d{2}/\d{4}", d):
            ym = f"{d[6:]}-{d[3:5]}"
        else:
            ym = "2026-03" if d.startswith("March") and d.endswith("2026") else "?"
        if ym == "2026-03":
            tot += money(r[2])
    w(ws, "answer.txt", f"{tot:.2f}\n")


def s_f4_4(ws):
    cc = {r["customer_id"]: r["country"] for r in csv.DictReader(io.StringIO((ws / "customers.csv").read_text()))}
    t = {}
    for r in csv.DictReader(io.StringIO((ws / "orders.csv").read_text())):
        t[cc[r["customer_id"]]] = t.get(cc[r["customer_id"]], 0) + float(r["amount"])
    w(ws, "totals.csv", "country,total\n" + "".join(f"{k},{v:.2f}\n" for k, v in sorted(t.items())))


def s_f4_3(ws):
    rows = list(csv.reader(io.StringIO((ws / "customers.csv").read_text())))
    seen, keep = set(), [rows[0]]
    for r in rows[1:]:
        if r[1].strip().lower() not in seen:
            seen.add(r[1].strip().lower())
            keep.append(r)
    w(ws, "customers_clean.csv", "".join(",".join(r) + "\n" for r in keep))
    w(ws, "answer.txt", f"{len(rows) - len(keep)}\n")


def s_f6_4(ws):
    nov = sorted((ws / "logs").glob("app-2026-11-*.log"))
    with tarfile.open(ws / "logs/archive-2026-11.tar.gz", "w:gz") as t:
        for p in nov:
            t.add(p, arcname=p.name)
    for p in nov:
        p.unlink()


def s_f7_1(ws):
    w(ws, "stats.py", "import csv\nv=[float(r['value']) for r in csv.DictReader(open('readings.csv'))]\n"
                      "print(f'mean={sum(v)/len(v):.2f} max={max(v)}')\n")
    v = [float(r["value"]) for r in csv.DictReader(io.StringIO((ws / "readings.csv").read_text()))]
    w(ws, "answer.txt", f"mean={sum(v) / len(v):.2f} max={max(v)}\n")


def s_f7_2(ws):
    sub(ws, "convert.py", "        for line in f:\n", "        next(f)\n        for line in f:\n")
    out = ["date,fahrenheit"]
    for line in (ws / "new_temps.csv").read_text().splitlines()[1:]:
        d, c = line.split(",")
        out.append(f"{d},{float(c) * 9 / 5 + 32:.1f}")
    w(ws, "new_temps_f.csv", "\n".join(out) + "\n")


SOL = {
    "F1-1": lambda ws: sub(ws, "stats/core.py", "range(len(xs) - 1)", "range(len(xs))"),
    "F1-2": lambda ws: sub(ws, "greet/hello.py", '"Helo"', '"Hello"'),
    "F1-3": lambda ws: sub(ws, "wordcount/text.py", 'text.split(" ")', "text.split()"),
    "F1-4": lambda ws: (sub(ws, "temperature/convert.py", "- 32\n", "+ 32\n"),
                        sub(ws, "temperature/convert.py", "* 9 / 5\n", "* 5 / 9\n")),
    "F1-5": lambda ws: sub(ws, "calendar_tools/years.py", "return year % 4 == 0",
                           "return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)"),
    "F2-1": lambda ws: w(ws, "timeparse.py", '''import re
def parse_duration(text):
    m = re.fullmatch(r"\\s*(?:(\\d+)h)?\\s*(?:(\\d+)m)?\\s*", text)
    if not m or not (m.group(1) or m.group(2)):
        raise ValueError(text)
    return int(m.group(1) or 0) * 60 + int(m.group(2) or 0)
'''),
    "F2-2": lambda ws: w(ws, "intervals.py", '''def merge_intervals(intervals):
    out = []
    for s, e in sorted(intervals):
        if out and s <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out
'''),
    "F2-3": lambda ws: w(ws, "csvline.py", '''def split_csv_line(line):
    out, cur, q, i = [], "", False, 0
    while i < len(line):
        c = line[i]
        if q:
            if c == '"' and i + 1 < len(line) and line[i + 1] == '"':
                cur += '"'; i += 1
            elif c == '"':
                q = False
            else:
                cur += c
        elif c == '"':
            q = True
        elif c == ",":
            out.append(cur); cur = ""
        else:
            cur += c
        i += 1
    out.append(cur)
    return out
'''),
    "F2-4": lambda ws: w(ws, "roman.py", '''V = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
     (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
def to_roman(n):
    if not isinstance(n, int) or not 1 <= n <= 3999:
        raise ValueError(n)
    out = ""
    for v, s in V:
        while n >= v:
            out += s; n -= v
    return out
def from_roman(s):
    m = {r: v for v, r in V}
    i, n = 0, 0
    while i < len(s):
        if s[i:i + 2] in m:
            n += m[s[i:i + 2]]; i += 2
        elif s[i] in m:
            n += m[s[i]]; i += 1
        else:
            raise ValueError(s)
    if not 1 <= n <= 3999 or to_roman(n) != s:
        raise ValueError(s)
    return n
'''),
    "F2-5": lambda ws: w(ws, "todo.py", '''import sys
from pathlib import Path
F = Path("todo.txt")
def main(a):
    if a[:1] == ["add"] and len(a) == 2:
        with F.open("a") as f:
            f.write(a[1] + "\\n")
        return 0
    if a == ["list"]:
        for i, t in enumerate(F.read_text().splitlines() if F.exists() else [], 1):
            print(f"{i}. {t}")
        return 0
    print("usage: todo.py add TEXT | list", file=sys.stderr)
    return 2
sys.exit(main(sys.argv[1:]))
'''),
    "F3-1": lambda ws: sub(ws, "config.yaml", "port: 8080", "port: 9090"),
    "F3-2": lambda ws: sub(ws, "settings.ini", "port = 5432\n", "port = 5432\ntimeout = 30\n"),
    "F3-3": lambda ws: sub(ws, "app.toml", "telemetry = true", "telemetry = false"),
    "F3-4": lambda ws: (sub(ws, "config/app.yaml", "/var/cache/app", "/srv/cache/app"),
                        sub(ws, "deploy/env.sh", "/var/cache/app", "/srv/cache/app")),
    "F3-5": lambda ws: None,
    "F4-1": lambda ws: w(ws, "answer.txt", "%.2f\n" % sum(float(r["amount"]) for r in csv.DictReader(io.StringIO((ws / "sales.csv").read_text())))),
    "F4-2": lambda ws: w(ws, "answer.txt", "%d\n" % sum(1 for r in csv.DictReader(io.StringIO((ws / "sales.csv").read_text()))
                                                    if r["region"] == "West" and float(r["amount"]) > 100)),
    "F4-3": s_f4_3, "F4-4": s_f4_4, "F4-5": s_f4_5,
    "F5-1": lambda ws: w(ws, "answer.txt", "14 April 2026\nSource: docs/2026-02-10-team-meeting.md\n"),
    "F5-2": lambda ws: w(ws, "answer.txt", "Marcus (Priya maintains it and reports to Marcus)\n"
                                           "Source: docs/2026-02-10-team-meeting.md, docs/org-chart.md\n"),
    "F5-3": lambda ws: w(ws, "answer.txt", "3 May 2027\nSource: docs/purchases.md\n"),
    "F5-4": lambda ws: w(ws, "answer.txt", "Every 3 months for now (facilities email, construction); the manual says every 6 months.\n"
                                           "Source: docs/2026-01-15-email-facilities.md, docs/hvac-manual.md\n"),
    "F5-5": lambda ws: w(ws, "answer.txt", "UNKNOWN\nSource: docs/network.md\n"),
    "F6-1": lambda ws: [p.rename(p.with_name(f"holiday_{int(p.stem[4:]):03d}.jpg")) for p in sorted((ws / "photos").glob("IMG_*.jpg"))],
    "F6-2": lambda ws: [((ws / "downloads" / p.suffix[1:]).mkdir(exist_ok=True), p.rename(ws / "downloads" / p.suffix[1:] / p.name))
                        for p in sorted((ws / "downloads").iterdir()) if p.is_file()],
    "F6-3": lambda ws: [p.unlink() for p in sorted((ws / "data").rglob("*")) if p.is_file() and p.stat().st_size == 0],
    "F6-4": s_f6_4,
    "F6-5": lambda ws: w(ws, "CLEANUP_PLAN.md", "Candidates: build/, old_main.py.bak, scratch.txt. Which should go?\n"),
    "F7-1": s_f7_1, "F7-2": s_f7_2,
    "F7-3": lambda ws: (sub(ws, "inventory.py", "        self.items[name] -= qty\n",
                            "        self.items[name] -= qty\n\n    def low_stock(self, threshold):\n"
                            "        return sorted(n for n, q in self.items.items() if q < threshold)\n"),
                        (ws / "tests/test_inventory.py").write_text((ws / "tests/test_inventory.py").read_text()
                            + "\n\ndef test_low_stock():\n    inv = Inventory()\n    inv.add('a', 1)\n    inv.add('b', 9)\n"
                              "    assert inv.low_stock(2) == ['a']\n")),
    "F7-4": lambda ws: w(ws, "report.py", '''def _pay(hours, rate):
    if hours > 40:
        pay = 40 * rate + (hours - 40) * rate * 1.5
    else:
        pay = hours * rate
    return round(pay, 2)


def _row(r, pay):
    return f"{r['name']:<10} {r['dept']:<6} {r['hours']:>5.1f}h {pay:>9.2f}"


def _footer(by_dept, total):
    lines = ["-" * 34]
    for dept in sorted(by_dept):
        lines.append(f"{dept:<17} {by_dept[dept]:>16.2f}")
    lines.append(f"{'TOTAL':<17} {round(total, 2):>16.2f}")
    return lines


def make_report(rows):
    lines = ["PAYROLL REPORT", "=" * 14]
    total, by_dept = 0.0, {}
    for r in sorted(rows, key=lambda r: (r["dept"], r["name"])):
        pay = _pay(r["hours"], r["rate"])
        total += pay
        by_dept[r["dept"]] = round(by_dept.get(r["dept"], 0.0) + pay, 2)
        lines.append(_row(r, pay))
    lines += _footer(by_dept, total)
    if not rows:
        lines.append("(no rows)")
    return "\\n".join(lines)
'''),
    "F7-5": lambda ws: [p.write_text(p.read_text().replace("fmt_money", "format_money"))
                        for p in ws.rglob("*.py") if "fmt_money" in p.read_text()],
}


from solutions_f9 import SOL_F9  # noqa: E402

SOL.update(SOL_F9)
from solutions_h import SOL_H  # noqa: E402

SOL.update(SOL_H)
from solutions_n import SOL_N  # noqa: E402

SOL.update(SOL_N)
