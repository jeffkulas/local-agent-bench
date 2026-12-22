from decimal import Decimal
from ledgerx.ledger import balance


def test_one_transaction():
    b = balance("2026-01-01 pay\n  Assets:Cash  5 USD\n  Income  -5 USD\n")
    assert b["Assets:Cash"] == {"USD": Decimal("5")}
