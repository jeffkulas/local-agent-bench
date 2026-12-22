"""Reports over records."""
from __future__ import annotations

from collections import OrderedDict
from decimal import Decimal


def monthly_totals(records) -> "OrderedDict[str, tuple[Decimal, Decimal]]":
    """month -> (money out, money in), both positive, months in order."""
    out: dict[str, list[Decimal]] = {}
    for r in records:
        m = r.date.strftime("%Y-%m")
        o, i = out.setdefault(m, [Decimal(0), Decimal(0)])
        if r.amount < 0:
            out[m][0] = o - r.amount
        else:
            out[m][1] = i + r.amount
    return OrderedDict((m, tuple(v)) for m, v in sorted(out.items()))
