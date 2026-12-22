# Library fines

Work out the fines owed on 2026-03-31 (the report date) from loans.csv, members.csv, items.csv and closed.txt.
Write fines.csv and waived.csv. Leave the input files as they are.

1. A loan is late when it was returned after its due date, or when it has not been returned (`returned` is
   empty) and its due date is before the report date.
2. Renewals: when `renewed` is on or before the due date, the due date becomes the ORIGINAL due date plus 14
   days. A renewal after the due date changes nothing.
3. Late days are the days after the due date, up to and including the return date (or the report date, for
   a loan not returned), counting only the days the library is open. It is closed on Sundays and on the
   dates in closed.txt.
4. The first 2 late days are free, except for items of type `reference`, which get no free days.
5. The fine for each late day depends on the item's type: book 0.25, dvd 1.00, reference 2.00.
6. A loan's daily fines are capped at the item's replacement cost (`cost` in items.csv).
7. Lost items: a loan not returned whose due date is more than 30 calendar days before the report date is
   lost. Its fine is the item's replacement cost plus 5.00, instead of daily fines.
8. Juniors (members who are not yet 16 on the report date) pay half of each loan's fine, rounded UP to the
   next multiple of 0.05.
9. Member ids in loans.csv may differ from members.csv in upper/lower case and spaces (`m 007` is `M007`).
   Write the id as members.csv has it.
10. A member whose total is above 0 but below 1.00 is waived: they go in waived.csv instead of fines.csv.
11. fines.csv has the columns member,loans,total: loans is the number of that member's loans with a fine
    above 0, and total has two decimals. Sort by total, highest first, then by member id. waived.csv has the
    columns member,total, sorted by member id. Members who owe nothing appear in neither file.
