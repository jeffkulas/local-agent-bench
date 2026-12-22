# Glenrock export format

Exports from Glenrock are text files, one transaction per line, comma separated.

The file starts with 1 line(s) of bank information before the header row.
The header row names the columns: `Date`, `Payee`, `Amount`, `Memo`.

## Dates

Dates use the pattern `%b %d %Y` (Python strptime).

## Amounts

Amounts are signed: negative is money out.

## Currency

Each amount carries a currency symbol before the number: $ is USD, € is EUR, £ is GBP. A minus sign or parenthesis comes before the symbol.

## Notes

- Glenrock has exported this format since 2019. Older exports are not supported.
- Blank lines may appear and carry no data.
