import calendar, csv, sys, datetime as dt
from pathlib import Path

day = dt.date.fromisoformat(sys.argv[1])
rd = lambda f: list(csv.DictReader(open(f, newline="")))
inst = {r["asset"]: r["installed"] for r in rd("assets.csv")}
sched = {(r["asset"], r["task"]): int(r["every_months"]) for r in rd("schedule.csv")}
log = {}
for r in rd("service_log.csv"):
    k = (r["asset"], r["task"])
    if r["date"] <= day.isoformat() and r["date"] > log.get(k, ""):
        log[k] = r["date"]
def add(d, n):
    y, m = divmod(d.month - 1 + n, 12)
    y, m = d.year + y, m + 1
    return dt.date(y, m, min(d.day, calendar.monthrange(y, m)[1]))
rows = []
for (a, t), n in sched.items():
    last = log.get((a, t), inst[a])
    due = add(dt.date.fromisoformat(last), n)
    st = "overdue" if due < day else "due_soon" if due <= day + dt.timedelta(days=30) else "ok"
    rows.append([a, t, last, due.isoformat(), st])
rows.sort(key=lambda r: (r[3], r[0], r[1]))
need = sorted([r["asset"], r["task"]] for r in rd("tasks.csv") if (r["asset"], r["task"]) not in sched)
Path("out").mkdir(exist_ok=True)
for name, head, body in (("due.csv", ["asset", "task", "last_done", "due", "status"], rows),
                         ("needs_info.csv", ["asset", "task"], need)):
    with open(f"out/{name}", "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([head, *body])
