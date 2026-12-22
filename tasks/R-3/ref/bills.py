import csv, sys, datetime as dt
from decimal import Decimal
from pathlib import Path

month = sys.argv[1]
rows = []
for f in sorted(Path("bills").glob(f"{month}-*.csv")):
    utility = f.stem[len(month) + 1:]
    for r in csv.DictReader(open(f, newline="")):
        d, due, amt = r["date"], r["due"], Decimal(r["amount"])
        if "/" in d:            # the new export: MM/DD/YYYY and cents
            iso = lambda s: dt.datetime.strptime(s, "%m/%d/%Y").date().isoformat()
            d, due, amt = iso(d), iso(due), amt / 100
        rows.append([utility, d, f"{amt:.2f}", due])
rows.sort(key=lambda r: (r[3], r[0]))
Path("out").mkdir(exist_ok=True)
with open(f"out/{month}.csv", "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["utility", "bill_date", "amount", "due"])
    w.writerows(rows)
