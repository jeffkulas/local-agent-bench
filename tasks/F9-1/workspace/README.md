# Sales export

`sales.csv` is the nightly export from the till system. Things to know:

- Columns: date, region, product, qty, unit_price, currency.
- Dates: rows exported before the October upgrade use DD/MM/YYYY; newer rows use YYYY-MM-DD.
- Region names were typed by hand: case and spaces vary ("north", "North ", "NORTH" are all North).
- Refunds are rows with a negative qty. They reduce revenue.
- Some prices are in euros (currency EUR). Convert them with the rate for that month in fx.csv
  (usd_per_eur: US dollars for one euro).
- unit_price may contain a thousands separator ("1,250.00").
- The export sometimes writes the same row twice. Identical rows are one sale, not two.
- At the end of each month there is a SUBTOTAL row. It is a summary, not a sale.
- Revenue of a row = qty × unit_price (in USD).
