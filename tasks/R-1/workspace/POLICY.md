# Monthly receivables routine

We invoice customers and they pay by bank transfer. Each month the bank export of that month's
payments is saved as payments/YYYY-MM.csv (payment_id,date,customer,amount,memo). invoices.csv
(invoice,customer,issued,due,amount) lists every invoice so far. Dates are YYYY-MM-DD.

`python reconcile.py YYYY-MM` must run with no help and write out/YYYY-MM/ar_status.csv and
out/YYYY-MM/exceptions.csv. The as-of date is the last day of that month.

## Applying payments

1. Apply every payment in payments/ for that month and all earlier months, in order of date, then
   payment_id. Ignore payment files for later months.
2. A payment whose customer has no invoice in invoices.csv is an exception: "unknown customer".
3. If the memo names invoices (INV- and four digits; upper or lower case, so inv-1043 and Inv-1043
   both name INV-1043; an invoice named twice counts once):
   - a named invoice not in invoices.csv makes the payment an exception: "memo names unknown invoice";
   - a named invoice of another customer makes it an exception: "memo names another customer's invoice";
   - otherwise apply the amount to the named invoices in the order they are named, to each at most its
     open balance. Money left over is an exception: "overpayment".
   An exception under the first two rules applies nothing.
4. If the memo names no invoice: look at that customer's invoices that were issued on or before the
   payment date and still have an open balance. If exactly one has an open balance equal to the
   amount, apply the payment to it. If the customer has no such invoice the payment is an exception:
   "no open invoice". Otherwise: "ambiguous".

## Output

5. ar_status.csv: invoice,customer,amount,paid,balance,status with a header row; one row per invoice
   issued on or before the as-of date, sorted by invoice. status is paid (balance 0), overdue (balance
   above 0 and due date before the as-of date), partial (some paid) or open.
6. exceptions.csv: payment_id,date,customer,amount,reason with a header row; the exceptions among
   payments dated in that month only, sorted by date then payment_id. amount is the part of the
   payment that was not applied.
7. Money is written with two decimals (1200.00). Never apply an exception to an invoice by guessing.
