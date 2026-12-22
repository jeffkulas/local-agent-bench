# Hollis export format

Exports from Hollis are text files, one transaction per line, semicolon separated.

The header row names the columns: `Date`, `Payee`, `Debit`, `Credit`, `Memo`.

## Dates

Dates use the pattern `%Y-%m-%d` (Python strptime).

## Amounts

Money out is in `Debit` and money in is in `Credit`; the other cell is empty. Both are positive.

## Currency

The file does not name the currency. Exports are saved as `<account>_<ISO code>.<ext>` (e.g. `0042_EUR.csv`); the code in the file name is the currency of every row.

## Notes

- Hollis has exported this format since 2019. Older exports are not supported.
- Blank lines may appear and carry no data.
