# Larkspur export format

Exports from Larkspur are text files, one transaction per line, comma separated.

The header row names the columns: `Date`, `Payee`, `Amount`, `D/C`, `Memo`.

## Dates

Dates use the pattern `%Y-%m-%d` (Python strptime).

## Amounts

Amounts are positive; the `D/C` column says D (money out) or C (money in).

## Currency

Each amount carries a currency symbol before the number: $ is USD, € is EUR, £ is GBP. A minus sign or parenthesis comes before the symbol.

## Notes

- Larkspur has exported this format since 2019. Older exports are not supported.
- Blank lines may appear and carry no data.
