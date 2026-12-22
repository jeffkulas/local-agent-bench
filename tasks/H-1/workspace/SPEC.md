# Recurrence rules

`occurrences(rule, start, until)` returns the dates (`datetime.date`) on which an event happens,
sorted, without duplicates. `rule` is a string of `KEY=VALUE` parts separated by `;`.

1. Keys and values are case-insensitive. The keys are FREQ, INTERVAL, BYDAY, BYMONTHDAY, COUNT,
   UNTIL and EXDATE. An unknown key, a key given twice, or a part without `=` is a ValueError.
2. FREQ is required and is DAILY, WEEKLY or MONTHLY; anything else is a ValueError.
3. INTERVAL (default 1) is a whole number of at least 1 (otherwise ValueError): every INTERVAL-th
   day, week or month, counted from the one that holds `start`.
4. DAILY: `start`, then every INTERVAL days.
5. WEEKLY: BYDAY lists weekdays (MO, TU, WE, TH, FR, SA, SU, comma-separated; others are a
   ValueError); without BYDAY, the weekday of `start`. Weeks run Monday to Sunday. In every
   INTERVAL-th week, counting from the week that holds `start`, each listed weekday is a date.
6. MONTHLY: BYMONTHDAY is a day of the month (1..31), or -1 for the last day of the month; without
   it, the day of `start`. A month that has no such day (31 in April) has no date; it is skipped,
   not moved.
7. No date is before `start`. `start` itself is a date only when it fits the rule.
8. COUNT stops after that many dates. UNTIL (YYYYMMDD) is the last day that may be a date, as is
   the `until` argument; when both are given, the earlier one applies. COUNT and UNTIL together
   are a ValueError.
9. EXDATE lists dates (YYYYMMDD, comma-separated) that are left out of the result. A left-out date
   still counts towards COUNT.

## Command line

`python -m recur RULE START UNTIL` (START and UNTIL as YYYY-MM-DD) prints each date as YYYY-MM-DD
on its own line, then a line `N dates`, and exits 0. On a bad rule or date it prints
`error: <message>` to stderr, nothing to stdout, and exits 2.
