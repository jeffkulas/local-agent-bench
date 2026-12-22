# Vale export format

Exports from Vale are text files, one transaction per line, comma separated.

The header row names the columns: `Booking date`, `Counterparty`, `Amount (cents)`, `Reference`.

## Dates

Dates use the pattern `%d/%m/%Y` (Python strptime).

## Amounts

Amounts are whole cents, signed: -1250 means 12.50 out.

## Currency

The file does not name the currency. Exports are saved as `<account>_<ISO code>.<ext>` (e.g. `0042_EUR.csv`); the code in the file name is the currency of every row.

## Notes

- Vale has exported this format since 2019. Older exports are not supported.
- Blank lines may appear and carry no data.
