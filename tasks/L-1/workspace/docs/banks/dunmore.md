# Dunmore export format

Exports from Dunmore are text files, one transaction per line, tab separated.

The file starts with 1 line(s) of bank information before the header row.
The header row names the columns: `Booking date`, `Counterparty`, `Amount (cents)`, `Ccy`, `Reference`.

## Dates

Dates use the pattern `%Y%m%d` (Python strptime).

## Amounts

Amounts are whole cents, signed: -1250 means 12.50 out.

## Currency

Each row's currency is the ISO code in the `Ccy` column.

## Notes

- Dunmore has exported this format since 2019. Older exports are not supported.
- Blank lines may appear and carry no data.
