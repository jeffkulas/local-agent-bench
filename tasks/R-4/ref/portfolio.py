import csv, sys
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

q = lambda x, p: str(x.quantize(Decimal(p), ROUND_HALF_UP))
asof = sys.argv[1]
lots = defaultdict(list)        # symbol -> [[shares, cost], ...] oldest first
real = defaultdict(lambda: [Decimal(0)] * 3)
inc = defaultdict(Decimal)
errs = []
rows = list(csv.DictReader(open("transactions.csv", newline="")))
for n, r in enumerate(rows, start=2):
    if r["date"] > asof:
        continue
    t, s = r["type"].strip(), r["symbol"].strip()
    if t == "buy":
        sh = Decimal(r["shares"])
        lots[s].append([sh, sh * Decimal(r["price"])])
    elif t == "sell":
        sh, price = Decimal(r["shares"]), Decimal(r["price"])
        if sh > sum(l[0] for l in lots[s]):
            errs.append([n, "sell exceeds holding"])
            continue
        left, cost = sh, Decimal(0)
        while left > 0:
            l = lots[s][0]
            take = min(left, l[0])
            c = l[1] * take / l[0]
            cost += c
            l[0] -= take
            l[1] -= c
            left -= take
            if l[0] == 0:
                lots[s].pop(0)
        k = (r["date"][:4], s)
        real[k] = [real[k][0] + sh * price, real[k][1] + cost, real[k][2] + sh * price - cost]
    elif t == "split":
        ratio = Decimal(r["shares"])
        for l in lots[s]:
            l[0] *= ratio
    elif t == "dividend":
        inc[(r["date"][:4], s)] += Decimal(r["amount"])
Path("out").mkdir(exist_ok=True)
def write(name, head, body):
    with open(f"out/{name}", "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([head, *body])
hold = [[s, q(sum(l[0] for l in ls), "0.0001"), q(sum(l[1] for l in ls), "0.01")]
        for s, ls in sorted(lots.items()) if sum(l[0] for l in ls) > 0]
write("holdings.csv", ["symbol", "shares", "cost"], hold)
write("realized.csv", ["year", "symbol", "proceeds", "cost", "gain"],
      [[y, s, *(q(v, "0.01") for v in real[(y, s)])] for y, s in sorted(real)])
write("income.csv", ["year", "symbol", "dividends"], [[y, s, q(inc[(y, s)], "0.01")] for y, s in sorted(inc)])
write("errors.csv", ["line", "reason"], errs)
