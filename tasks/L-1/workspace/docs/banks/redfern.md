# Redfern export format

Exports from Redfern are text files, one transaction per line, tab separated.

The file starts with 3 line(s) of bank information before the header row.
The header row names the columns: `Date`, `Payee`, `Amount`, `Memo`.

## Dates

Dates use the pattern `%d-%m-%Y` (Python strptime).

## Amounts

Amounts are signed: negative is money out.

## Currency

The account currency is given in the bank information above the header, on the line starting `# currency ` followed by the ISO code. All rows are in that currency.

## Notes

- Redfern has exported this format since 2019. Older exports are not supported.
- Blank lines may appear and carry no data.
