# Yarrow export format

Exports from Yarrow are text files, one transaction per line, comma separated.

The header row names the columns: `Date`, `Payee`, `Amount`, `Memo`.

## Dates

Dates use the pattern `%m-%d-%Y` (Python strptime).

## Amounts

Amounts are signed: negative is money out.

## Currency

All Yarrow accounts are held in NZD. The file does not say so.

## Notes

- Yarrow has exported this format since 2019. Older exports are not supported.
- Blank lines may appear and carry no data.
