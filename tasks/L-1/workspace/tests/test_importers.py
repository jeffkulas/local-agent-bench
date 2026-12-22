"""Each importer reads its sample export (samples/)."""
from decimal import Decimal
from pathlib import Path

import pytest

from ledgerkit.importers import BANKS, load

SAMPLES = Path(__file__).resolve().parent.parent / "samples"
EXPECT = __import__("json").loads((SAMPLES / "expected.json").read_text())


@pytest.mark.parametrize("bank", sorted(BANKS))
def test_sample(bank):
    e = EXPECT[bank]
    recs = load(bank, SAMPLES / e["file"])
    assert len(recs) == e["count"]
    assert sum((r.amount for r in recs), Decimal(0)) == Decimal(e["total"])
    assert recs[0].date.isoformat() == e["first_date"]
