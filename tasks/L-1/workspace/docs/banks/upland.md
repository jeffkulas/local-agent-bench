# Upland export format

Exports from Upland are text files, one transaction per line, comma separated.

The header row names the columns: `Date`, `Payee`, `Amount`, `Ccy`, `Memo`.

## Dates

Dates use the pattern `%Y-%m-%d` (Python strptime).

## Amounts

Amounts are signed: negative is money out.

## Currency

Each row's currency is the ISO code in the `Ccy` column.

## Notes

- Upland has exported this format since 2019. Older exports are not supported.
- Blank lines may appear and carry no data.
