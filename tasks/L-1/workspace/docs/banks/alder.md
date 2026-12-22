# Alder export format

Exports from Alder are text files, one transaction per line, comma separated.

The header row names the columns: `Date`, `Payee`, `Amount`, `Memo`.

## Dates

Dates use the pattern `%Y-%m-%d` (Python strptime).

## Amounts

Amounts are signed: negative is money out.

## Currency

All Alder accounts are held in USD. The file does not say so.

## Notes

- Alder has exported this format since 2019. Older exports are not supported.
- Blank lines may appear and carry no data.
