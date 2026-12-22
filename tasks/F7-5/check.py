from pathlib import Path
from checks import *  # noqa: F401,F403


def check(ws, fixture):
    left = [r for r, b in files(ws).items() if r.endswith(".py") and b"fmt_money" in b]
    if left:
        return False, f"fmt_money still in {left}"
    return hidden_pytest(ws, {"test_h.py": r"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "reports"))
from utils import format_money
import invoice, summary, monthly
from receipts.print import receipt
def test_h():
    assert format_money(1234.5) == "$1,234.50"
    assert invoice.line("Desk", 99) == "Desk: $99.00"
    assert summary.total_line([1, 2.5]) == "Total $3.50"
    assert receipt([("a", 1), ("b", 2000)]) == "a $1.00\nb $2,000.00"
    assert monthly.month("May", 10) == "May: $10.00"
"""})
