"""Drop records that appear in two overlapping exports."""
from __future__ import annotations


def key(r) -> tuple:
    return (r.account, r.date, r.amount, r.payee.lower())


def dedupe(records) -> list:
    seen, out = set(), []
    for r in records:
        k = key(r)
        if k not in seen:
            seen.add(k)
            out.append(r)
    return out
