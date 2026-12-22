# Expense claims

Write claim.csv for the receipts in receipts/ (one row per receipt) and the total paid in total.txt.

1. claim.csv columns: file,date,category,amount_usd,approved_usd,reason. A header row first. Rows sorted by
   date, then by file name. category is the receipt's category in lower case.
2. amount_usd is the receipt's amount in US dollars, at the rate in rates.json for its currency (US dollars for
   1 unit), rounded half up to whole cents (1.085 -> 1.09). A receipt writes its amount on an "Amount:" or
   "Total:" line, as "USD 12.00", "$12.00", "12.00 EUR" or "EUR 12,00" (a comma before exactly two digits at the
   end is a decimal point).
3. A mileage receipt has "Miles: N" and no amount: amount_usd is N times 0.67.
4. approved_usd is what is paid. reason says why it is less than amount_usd, and is empty when it is not. The
   first of these that applies decides:
   a. the receipt is dated before the trip's first day or after its last day (trip.txt): 0, "outside trip";
   b. category personal or alcohol: 0, "not reimbursable";
   c. amount_usd is over 75.00 and the receipt has no "Receipt no:" line: 0, "no receipt number";
   d. meal: all meals on one day together are paid at most 75.00. Take that day's meals in claim.csv order; the
      one that goes over is paid what is left, later ones get 0; reason "meal cap". Meals paid 0 under a-c do
      not count toward the 75.00;
   e. hotel: at most 220.00 a night; a receipt is one night unless it says "Nights: N". Reason "hotel cap";
   f. anything else is paid in full.
5. Amounts in claim.csv are written with two decimals (12.50).
6. total.txt holds the sum of approved_usd with two decimals, and nothing else.
