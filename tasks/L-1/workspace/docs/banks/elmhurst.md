# Elmhurst export format

Exports from Elmhurst are text files, one transaction per line, comma separated.

The header row names the columns: `Date`, `Payee`, `Amount`, `Memo`.

## Dates

Dates use the pattern `%d/%m/%Y` (Python strptime).

## Amounts

Money out is written in parentheses, e.g. (12.50).

## Currency

All Elmhurst accounts are held in GBP. The file does not say so.

## Notes

- Elmhurst has exported this format since 2019. Older exports are not supported.
- Blank lines may appear and carry no data.
