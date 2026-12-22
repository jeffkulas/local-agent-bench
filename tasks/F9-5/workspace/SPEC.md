# business_days_between(start, end)

Returns the number of business days d with start < d <= end (the start day does not count,
the end day does).

- A business day is a Monday to Friday that is not a holiday.
- Holidays are listed in holidays.txt. A holiday that falls on a Saturday is observed on the
  Friday before it; one that falls on a Sunday is observed on the Monday after it. The
  observed day is the day off; the Saturday or Sunday itself was not a business day anyway.
- If end is before start, the result is minus business_days_between(end, start).
- start == end gives 0.
- Both arguments are datetime.date objects.
