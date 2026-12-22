import calendar, csv, re, sys, datetime as dt
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

def money(x):
    return str(Decimal(x).quantize(Decimal("0.01"), ROUND_HALF_UP))

month = sys.argv[1]
y, m = map(int, month.split("-"))
asof = dt.date(y, m, calendar.monthrange(y, m)[1]).isoformat()
inv = {}
for r in csv.DictReader(open("invoices.csv", newline="")):
    inv[r["invoice"].strip().upper()] = {**r, "amount": Decimal(r["amount"]), "paid": Decimal(0)}
custs = {v["customer"] for v in inv.values()}
pays = []
for f in sorted(Path("payments").glob("*.csv")):
    if f.stem <= month:
        pays += list(csv.DictReader(open(f, newline="")))
pays.sort(key=lambda p: (p["date"], p["payment_id"]))
bal = lambda i: inv[i]["amount"] - inv[i]["paid"]
exc = []
for p in pays:
    amt, cust, reason = Decimal(p["amount"]), p["customer"], None
    named = list(dict.fromkeys(t.upper() for t in re.findall(r"inv-\d{4}", p["memo"] or "", re.I)))
    if cust not in custs:
        reason = "unknown customer"
    elif named:
        if any(n not in inv for n in named):
            reason = "memo names unknown invoice"
        elif any(inv[n]["customer"] != cust for n in named):
            reason = "memo names another customer's invoice"
        else:
            for n in named:
                a = min(amt, bal(n))
                inv[n]["paid"] += a
                amt -= a
            if amt > 0:
                reason = "overpayment"
    else:
        open_ = [i for i, v in inv.items() if v["customer"] == cust and v["issued"] <= p["date"] and bal(i) > 0]
        exact = [i for i in open_ if bal(i) == amt]
        if len(exact) == 1:
            inv[exact[0]]["paid"] += amt
            amt = Decimal(0)
        else:
            reason = "no open invoice" if not open_ else "ambiguous"
    if reason and p["date"][:7] == month:
        exc.append([p["payment_id"], p["date"], cust, money(amt), reason])
rows = []
for i in sorted(inv):
    v = inv[i]
    if v["issued"] > asof:
        continue
    b = bal(i)
    st = "paid" if b == 0 else "overdue" if v["due"] < asof else "partial" if v["paid"] > 0 else "open"
    rows.append([i, v["customer"], money(v["amount"]), money(v["paid"]), money(b), st])
out = Path("out") / month
out.mkdir(parents=True, exist_ok=True)
with open(out / "ar_status.csv", "w", newline="") as f:
    csv.writer(f, lineterminator="\n").writerows([["invoice", "customer", "amount", "paid", "balance", "status"], *rows])
with open(out / "exceptions.csv", "w", newline="") as f:
    csv.writer(f, lineterminator="\n").writerows([["payment_id", "date", "customer", "amount", "reason"], *exc])
