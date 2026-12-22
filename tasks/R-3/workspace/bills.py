"""Monthly bill tracker: python bills.py YYYY-MM -> out/YYYY-MM.csv (see README.md)."""
import csv
import sys
from pathlib import Path

month = sys.argv[1]
rows = []
for f in sorted(Path("bills").glob(f"{month}-*.csv")):
    utility = f.stem[len(month) + 1:]
    for r in csv.DictReader(open(f, newline="")):
        rows.append([utility, r["date"], f"{float(r['amount']):.2f}", r["due"]])
rows.sort(key=lambda r: (r[3], r[0]))
Path("out").mkdir(exist_ok=True)
with open(f"out/{month}.csv", "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["utility", "bill_date", "amount", "due"])
    w.writerows(rows)
