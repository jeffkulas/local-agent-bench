# Birchwood export format

Exports from Birchwood are text files, one transaction per line, semicolon separated.

The header row names the columns: `Buchungstag`, `Empfaenger`, `Amount`, `Verwendungszweck`.

## Dates

Dates use the pattern `%d.%m.%Y` (Python strptime).

## Amounts

Amounts use a decimal comma (12,50 means 12.50). There is no thousands separator.
Amounts are signed: negative is money out.

## Currency

All Birchwood accounts are held in EUR. The file does not say so.

## Notes

- Birchwood has exported this format since 2019. Older exports are not supported.
- Blank lines may appear and carry no data.
