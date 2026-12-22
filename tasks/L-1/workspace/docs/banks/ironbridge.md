# Ironbridge export format

Exports from Ironbridge are text files, one transaction per line, comma separated.

The header row names the columns: `Date`, `Payee`, `Amount`, `Currency`, `Memo`.

## Dates

Dates use the pattern `%d-%m-%Y` (Python strptime).

## Amounts

Amounts are signed: negative is money out.

## Currency

Each row's currency is the ISO code in the `Currency` column.

## Notes

- Ironbridge has exported this format since 2019. Older exports are not supported.
- Blank lines may appear and carry no data.
