# Northgate export format

Exports from Northgate are text files, one transaction per line, comma separated.

The header row names the columns: `Date`, `Payee`, `Debit`, `Credit`, `Memo`.

## Dates

Dates use the pattern `%Y%m%d` (Python strptime).

## Amounts

Money out is in `Debit` and money in is in `Credit`; the other cell is empty. Both are positive.

## Currency

All Northgate accounts are held in CHF. The file does not say so.

## Notes

- Northgate has exported this format since 2019. Older exports are not supported.
- Blank lines may appear and carry no data.
