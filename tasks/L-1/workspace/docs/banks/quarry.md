# Quarry export format

Exports from Quarry are text files, one transaction per line, comma separated.

The header row names the columns: `Date`, `Payee`, `Amount`, `Memo`.
The last line is a footer (`Closing balance shown in app...`), not a transaction.

## Dates

Dates use the pattern `%Y-%m-%d` (Python strptime).

## Amounts

Money out is written in parentheses, e.g. (12.50).

## Currency

Each amount carries a currency symbol before the number: $ is USD, € is EUR, £ is GBP. A minus sign or parenthesis comes before the symbol.

## Notes

- Quarry has exported this format since 2019. Older exports are not supported.
- Blank lines may appear and carry no data.
