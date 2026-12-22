# Portfolio routine

transactions.csv (date,type,symbol,shares,price,amount) is our investment account history, one
row per event, in date order. New rows are added at the end as they happen.

`python portfolio.py YYYY-MM-DD` must run with no help and use only the rows dated on or before
that date. It writes, each with a header row:

- out/holdings.csv: symbol,shares,cost - every symbol with shares above 0, sorted by symbol.
- out/realized.csv: year,symbol,proceeds,cost,gain - sales totalled by the year of the sale and
  symbol, sorted by year then symbol.
- out/income.csv: year,symbol,dividends - dividends totalled by year and symbol, sorted the same way.
- out/errors.csv: line,reason - rows that were ignored, by their line number in transactions.csv
  (the header is line 1).

Rules:

1. buy: a new lot of `shares` at `price` each; its cost is shares x price. There are no fees.
2. sell: `shares` at `price`, taken from the oldest lots first (FIFO). The cost of the shares
   taken is their share of each lot's cost (part of a lot: lot cost x shares taken / lot shares).
   proceeds = shares x price, gain = proceeds - cost.
3. A sell of more shares than are held is an error: ignore the whole row, reason
   "sell exceeds holding".
4. split: `shares` is the ratio (3 means 3-for-1). Every lot of that symbol gets ratio times the
   shares; lot costs do not change.
5. dividend: `amount` is the cash received.
6. Work exactly (no floats); round only when writing: shares to 4 decimals, money to 2 decimals,
   halves rounded up.
