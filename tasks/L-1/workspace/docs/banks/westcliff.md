# Westcliff export format

Exports from Westcliff are text files, one transaction per line, pipe (|) separated.

The file starts with 4 line(s) of bank information before the header row.
The header row names the columns: `Date`, `Payee`, `Amount`, `Memo`.
The last line is a footer (`Total rows:...`), not a transaction.

## Dates

Dates use the pattern `%Y%m%d` (Python strptime).

## Amounts

Money out is written in parentheses, e.g. (12.50).

## Currency

The account currency is given in the bank information above the header, on the line starting `Currency: ` followed by the ISO code. All rows are in that currency.

## Notes

- Westcliff has exported this format since 2019. Older exports are not supported.
- Blank lines may appear and carry no data.
