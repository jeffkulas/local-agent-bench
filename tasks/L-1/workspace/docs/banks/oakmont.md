# Oakmont export format

Exports from Oakmont are text files, one transaction per line, pipe (|) separated.

The header row names the columns: `Date`, `Payee`, `Amount`, `Memo`.

## Dates

Dates use the pattern `%d/%m/%Y` (Python strptime).

## Amounts

Amounts are signed: negative is money out.

## Currency

The file does not name the currency. Exports are saved as `<account>_<ISO code>.<ext>` (e.g. `0042_EUR.csv`); the code in the file name is the currency of every row.

## Notes

- Oakmont has exported this format since 2019. Older exports are not supported.
- Blank lines may appear and carry no data.
