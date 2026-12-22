"""Importer for Kestrel exports (see docs/banks/kestrel.md)."""
from __future__ import annotations

import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

from ledgerkit.core.record import Record
from ledgerkit.core.errors import ImportFormatError

BANK = "kestrel"
DELIMITER = '\t'
DATE_FORMAT = "%m-%d-%Y"
PREAMBLE_LINES = 3
FOOTER = '--- end ---'


def _number(text: str) -> Decimal:
    text = text.strip()
    try:
        return Decimal(text)
    except InvalidOperation as e:
        raise ImportFormatError(f'{BANK}: bad amount {text!r}') from e


def _amount(row: dict) -> tuple[Decimal, str | None]:
    """Signed amount (negative = money out) and the currency written on the row, if any."""
    cur = None
    raw, sign = row['Amount'].strip(), 1
    if raw.startswith('(') and raw.endswith(')'):
        raw, sign = raw[1:-1], -1
    value = _number(raw)
    return value * sign, cur


def _file_currency(path: Path, preamble: list[str]) -> str | None:
    """The currency that applies to the whole file, if the format gives one."""
    for line in preamble:
        if line.startswith('Account currency='):
            return line[len('Account currency='):].strip().upper()
    raise ImportFormatError(f'{BANK}: no currency line')


def parse(path: str | Path) -> list[Record]:
    """Read a Kestrel export."""
    path = Path(path)
    lines = path.read_text(encoding='utf-8').splitlines()
    preamble, body = lines[:PREAMBLE_LINES], lines[PREAMBLE_LINES:]
    body = [ln for ln in body if ln.strip() and not (FOOTER and ln.startswith(FOOTER))]
    file_cur = _file_currency(path, preamble)
    records = []
    for i, row in enumerate(csv.DictReader(body, delimiter=DELIMITER), start=1):
        try:
            when = datetime.strptime(row['Date'].strip(), DATE_FORMAT).date()
        except ValueError as e:
            raise ImportFormatError(f'{BANK}: row {i}: bad date') from e
        amount, row_cur = _amount(row)
        currency = row_cur or file_cur
        if not currency:
            raise ImportFormatError(f'{BANK}: row {i}: no currency')
        records.append(Record(date=when, amount=amount, payee=row['Payee'].strip(),
                              memo=row['Memo'].strip(), account=BANK, currency=currency))
    return records
