import datetime as dt
from pathlib import Path

HOLIDAYS_FILE = Path(__file__).parent / "holidays.txt"


def business_days_between(start: dt.date, end: dt.date) -> int:
    """See SPEC.md."""
    raise NotImplementedError
