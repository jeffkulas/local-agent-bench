# Thornbury export format

Exports from Thornbury are text files, one transaction per line, semicolon separated.

The header row names the columns: `Buchungstag`, `Empfaenger`, `Debit`, `Credit`, `Verwendungszweck`.

## Dates

Dates use the pattern `%Y/%m/%d` (Python strptime).

## Amounts

Amounts use a decimal comma (12,50 means 12.50). There is no thousands separator.
Money out is in `Debit` and money in is in `Credit`; the other cell is empty. Both are positive.

## Currency

Each amount is followed by a space and the ISO currency code, e.g. `12.50 EUR`.

## Notes

- Thornbury has exported this format since 2019. Older exports are not supported.
- Blank lines may appear and carry no data.
