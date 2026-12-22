# Millbrook export format

Exports from Millbrook are text files, one transaction per line, semicolon separated.

The header row names the columns: `Buchungstag`, `Empfaenger`, `Amount`, `Verwendungszweck`.

## Dates

Dates use the pattern `%d.%m.%Y` (Python strptime).

## Amounts

Amounts use a decimal comma (12,50 means 12.50). There is no thousands separator.
Amounts are signed: negative is money out.

## Currency

Each amount is followed by a space and the ISO currency code, e.g. `12.50 EUR`.

## Notes

- Millbrook has exported this format since 2019. Older exports are not supported.
- Blank lines may appear and carry no data.
