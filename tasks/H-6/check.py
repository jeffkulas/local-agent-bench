from pathlib import Path
from checks import *  # noqa: F401,F403
import re



def n_tests(root):
    return sum(len(re.findall(r"^def test_", p.read_text(), re.M)) for p in (root / "tests").glob("test_*.py"))


def check(ws, fixture):
    ok, why = hidden_pytest(ws, {"test_h.py": HIDDEN})
    if not ok:
        return ok, why
    if n_tests(ws) <= n_tests(fixture):
        return False, "no tests were added"
    return True, why


HIDDEN = r'''from decimal import Decimal as D
import pytest
from ledgerx.ledger import balance

JOURNAL = open("journal.txt").read()

def test_journal():
    assert balance(JOURNAL) == {
        "Assets": {"USD": D("1153.20"), "EUR": D("55.50")},
        "Assets:Bank": {"USD": D("1153.20")},
        "Assets:Bank:Checking": {"USD": D("1133.20")},
        "Assets:Bank:Savings": {"USD": D("20")},
        "Assets:Wallet": {"EUR": D("55.50")},
        "Equity": {"USD": D("-1254.50"), "EUR": D("-10")},
        "Equity:Opening": {"USD": D("-1254.50"), "EUR": D("-10")},
        "Expenses": {"USD": D("45.30"), "EUR": D("4.50")},
        "Expenses:Food": {"USD": D("45.30"), "EUR": D("4.50")},
        "Expenses:Food:Eating Out": {"EUR": D("4.50")},
        "Expenses:Food:Groceries": {"USD": D("45.10")},
        "Expenses:Food:Snacks": {"USD": D("0.20")}}

def test_exact_decimals():
    b = balance("2026-01-01 a\n  A  0.1 USD\n  A  0.2 USD\n  B  -0.3 USD\n")
    assert b == {"A": {"USD": D("0.3")}, "B": {"USD": D("-0.3")}}

def test_zero_balances_are_left_out():
    b = balance("2026-01-01 a\n  A:X  5 USD\n  B  -5 USD\n2026-01-02 b\n  A:X  -5 USD\n  B  5 USD\n")
    assert b == {}

def test_total_price_with_a_negative_amount():
    b = balance("2026-01-01 a\n  A  -50 EUR @@ 54 USD\n  B  54 USD\n")
    assert b == {"A": {"EUR": D("-50")}, "B": {"USD": D("54")}}

def test_empty_posting_gets_each_commodity():
    b = balance("2026-01-01 a\n  A  10 EUR\n  B  20 USD\n  C\n")
    assert b["C"] == {"EUR": D("-10"), "USD": D("-20")}

@pytest.mark.parametrize("text,line", [
    ("2026-01-01 a\n  A  1 USD\n  B  -1 USD\n\n2026-01-02 b\n  A  5 USD\n  B  -4.99 USD\n", 5),
    ("2026-01-01 a\n  A  1 USD\n  B\n  C\n", 1),
    ("; x\n  A  1 USD\n", 2),
    ("2026-01-01 a\n  A  1 USD\n  B\n2026-02-30 b\n  A  1 USD\n  B\n", 4),
    ("2026-01-01 a\n  A  1.2.3 USD\n  B\n", 2),
])
def test_errors_name_the_line(text, line):
    with pytest.raises(ValueError, match=f"line {line}"):
        balance(text)
'''
