"""The record every importer produces."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class Record:
    date: date
    amount: Decimal          # negative = money out
    payee: str
    memo: str
    account: str             # the bank the record came from
    currency: str = 'USD'   # ISO 4217 code, upper case
