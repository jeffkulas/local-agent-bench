# Juniper export format

Exports from Juniper are text files, one transaction per line, comma separated.

The header row names the columns: `Booking date`, `Counterparty`, `Amount (cents)`, `Reference`.

## Dates

Dates use the pattern `%Y/%m/%d` (Python strptime).

## Amounts

Amounts are whole cents, signed: -1250 means 12.50 out.

## Currency

All Juniper accounts are held in CAD. The file does not say so.

## Notes

- Juniper has exported this format since 2019. Older exports are not supported.
- Blank lines may appear and carry no data.
