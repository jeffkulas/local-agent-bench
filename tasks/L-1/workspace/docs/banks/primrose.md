# Primrose export format

Exports from Primrose are text files, one transaction per line, comma separated.

The file starts with 2 line(s) of bank information before the header row.
The header row names the columns: `Booking date`, `Counterparty`, `Amount (cents)`, `CUR`, `Reference`.

## Dates

Dates use the pattern `%b %d %Y` (Python strptime).

## Amounts

Amounts are whole cents, signed: -1250 means 12.50 out.

## Currency

Each row's currency is the ISO code in the `CUR` column.

## Notes

- Primrose has exported this format since 2019. Older exports are not supported.
- Blank lines may appear and carry no data.
