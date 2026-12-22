# Ledger balances

`balance(text)` in ledgerx/ledger.py reads a plain-text ledger and returns the balance of every account as
`{account: {commodity: Decimal}}`.

1. A transaction starts with a line that begins (in its first column) with a date `YYYY-MM-DD`, then a
   description. Its postings are the lines after it that start with a space or a tab.
2. A posting is an account name, then two or more spaces or a tab, then an amount. Account names may
   contain single spaces (`Expenses:Food:Eating Out`). A posting may have no amount (see 5).
3. Blank lines, and lines whose first non-space character is `;` or `#`, are ignored, inside transactions
   too. In a posting or a date line, a `;` starts a comment that runs to the end of the line.
4. An amount is a number and then a space and a commodity of letters (`10.50 USD`, `-3 EUR`), or a `$`
   and a number, which is USD (`$45.10`; `-$45.30` is -45.30 USD). Numbers may group thousands with commas
   (`1,234.50`). Amounts are exact decimals (Decimal), never floats.
5. At most one posting in a transaction may have no amount. It gets what balances the transaction: for each
   commodity whose sum is not 0, the negative of that sum (so it may get more than one commodity).
6. A transaction must balance: for each commodity, its postings sum to exactly 0. A price changes what a
   posting counts as for this (not what the account gets): `100 EUR @ 1.10 USD` counts as 110.00 USD (a
   price per unit); `-50 EUR @@ 54 USD` counts as -54 USD (a total price, with the sign of the amount).
7. Accounts are a hierarchy split by `:`. Each parent account's balance includes all its children's
   (`Assets` includes `Assets:Bank:Checking`).
8. In the result, commodities whose balance is 0 are left out, and so are accounts with nothing left.
9. Errors raise ValueError with `line N` in the message (lines count from 1): a transaction that does not
   balance (N is its date line), more than one posting without an amount (its date line), a posting
   outside any transaction, a date that does not exist or is not YYYY-MM-DD, an amount that cannot be read
   (the posting's line).
