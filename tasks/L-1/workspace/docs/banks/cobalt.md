# Cobalt export format

Exports from Cobalt are text files, one transaction per line, comma separated.

The file starts with 3 line(s) of bank information before the header row.
The header row names the columns: `Date`, `Payee`, `Debit`, `Credit`, `Memo`.
The last line is a footer (`End of statement...`), not a transaction.

## Dates

Dates use the pattern `%m/%d/%Y` (Python strptime).

## Amounts

Money out is in `Debit` and money in is in `Credit`; the other cell is empty. Both are positive.

## Currency

The account currency is given in the bank information above the header, on the line starting `Currency: ` followed by the ISO code. All rows are in that currency.

## Notes

- Cobalt has exported this format since 2019. Older exports are not supported.
- Blank lines may appear and carry no data.
