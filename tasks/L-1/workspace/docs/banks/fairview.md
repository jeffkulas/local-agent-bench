# Fairview export format

Exports from Fairview are text files, one transaction per line, pipe (|) separated.

The header row names the columns: `Date`, `Payee`, `Amount`, `D/C`, `Memo`.
The last line is a footer (`#EOF...`), not a transaction.

## Dates

Dates use the pattern `%Y-%m-%d` (Python strptime).

## Amounts

Amounts are positive; the `D/C` column says D (money out) or C (money in).

## Currency

Each amount is followed by a space and the ISO currency code, e.g. `12.50 EUR`.

## Notes

- Fairview has exported this format since 2019. Older exports are not supported.
- Blank lines may appear and carry no data.
