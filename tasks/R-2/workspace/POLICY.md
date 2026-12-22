# Resolving payment exceptions

The receivables routine could not apply the payments in exceptions.csv. Decide each one and write
resolutions.csv with the columns payment_id,action,invoices (a header row, then one row per
exception, sorted by payment_id).

Evidence is an email in emails/ sent from the paying customer's email domain, or from the domain of
a company whose parent (customers.csv) is the paying customer. Nothing else counts as evidence.

- **apply**: the evidence names the invoice(s) the payment is for; every one belongs to the paying
  customer or to a company whose parent is the paying customer; and their open balances in
  ar_status.csv add up to exactly the payment amount. invoices: those invoice numbers, in
  increasing order, separated by one space.
- **refund**: the evidence says the payment was made twice or by mistake and asks for it back.
  invoices: empty.
- **needs_owner**: every other case. invoices: empty. Do not guess.
