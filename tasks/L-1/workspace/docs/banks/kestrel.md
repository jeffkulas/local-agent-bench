# Kestrel export format

Exports from Kestrel are text files, one transaction per line, tab separated.

The file starts with 3 line(s) of bank information before the header row.
The header row names the columns: `Date`, `Payee`, `Amount`, `Memo`.
The last line is a footer (`--- end ---...`), not a transaction.

## Dates

Dates use the pattern `%m-%d-%Y` (Python strptime).

## Amounts

Money out is written in parentheses, e.g. (12.50).

## Currency

The account currency is given in the bank information above the header, on the line starting `Account currency=` followed by the ISO code. All rows are in that currency.

## Notes

- Kestrel has exported this format since 2019. Older exports are not supported.
- Blank lines may appear and carry no data.
