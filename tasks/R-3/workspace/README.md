# Bill tracker

Each month the statements are downloaded as CSV into bills/YYYY-MM-<utility>.csv, and
`python bills.py YYYY-MM` writes out/YYYY-MM.csv: utility,bill_date,amount,due, with dates as
YYYY-MM-DD and amounts in dollars with two decimals, sorted by due date. It runs on its own each
month; we check out/ to see what to pay.
