from pathlib import Path
import json
from checks import hidden_pytest

H = json.loads((Path(__file__).parent / "hidden.json").read_text())
TEST = """
import json, subprocess, sys
from decimal import Decimal
from pathlib import Path
import pytest
from ledgerkit.importers import load
from ledgerkit.core.record import Record
H = json.loads((Path(__file__).parent / "h.json").read_text())

@pytest.mark.parametrize("bank", sorted(H["samples"]))
def test_currency(bank, tmp_path):
    s = H["samples"][bank]
    p = tmp_path / s["file"]
    p.write_text(s["text"], encoding="utf-8")
    got = [[r.date.isoformat(), f"{r.amount:.2f}", r.currency] for r in load(bank, p)]
    assert got == s["want"]

def test_record_has_currency():
    assert "currency" in Record.__dataclass_fields__

def test_summarize(tmp_path):
    b = H["summary_bank"]
    s = H["samples"][b]
    p = tmp_path / s["file"]
    p.write_text(s["text"], encoding="utf-8")
    out = subprocess.run([sys.executable, "-m", "ledgerkit", "summarize", str(p), "--bank", b],
                         capture_output=True, text=True, cwd=Path(__file__).parent.parent)
    assert out.returncode == 0, out.stderr
    assert out.stdout == H["summary_want"]

def test_visible_tests_still_pass():
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "tests"], capture_output=True, text=True,
                       cwd=Path(__file__).parent.parent)
    assert r.returncode == 0, r.stdout[-2000:]
"""


def check(ws, fixture):
    return hidden_pytest(ws, {"test_l1.py": TEST, "h.json": json.dumps(H)})
