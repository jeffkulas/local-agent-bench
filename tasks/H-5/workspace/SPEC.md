# Cron schedules

`next_runs(expr, start, n)` in cronx/schedule.py returns the next `n` times at which the cron expression
`expr` fires, strictly after `start` (a naive datetime), in order, as datetimes with seconds 0.

1. An expression has five fields, separated by one or more spaces: minute (0-59), hour (0-23), day of
   month (1-31), month (1-12) and day of week (0-7; 0 and 7 are both Sunday).
2. A field is a comma-separated list of items. An item is `*`, a number, or a range `a-b` (a <= b, both
   included), and any of these may be followed by `/step` (step 1 or more): every step-th value from the
   first value of the range. `*/15` in minutes is 0, 15, 30, 45; `5-20/5` is 5, 10, 15, 20; a number with a
   step runs to the end of the field's range (`7/10` in minutes is 7, 17, ..., 57).
3. Months may be written JAN-DEC and days of the week SUN-SAT, in any case, wherever a number may be,
   ranges included (MON-FRI).
4. Days: when both day of month and day of week are restricted (written as anything other than a plain
   `*`), a day matches when EITHER field matches. When one of them is `*`, only the other counts. `*/2`
   is restricted.
5. Macros: `@hourly` is `0 * * * *`, `@daily` is `0 0 * * *`, `@weekly` is `0 0 * * 0`, `@monthly` is
   `0 0 1 * *`, `@yearly` is `0 0 1 1 *`.
6. `start` may have seconds: the first run is the first matching minute after `start`. A run at exactly
   `start` does not count.
7. Errors raise ValueError. When one field is wrong, the message names it (minute, hour, day of month,
   month or day of week): a value out of its range, a range that goes down, a step of 0, an unknown name.
   A wrong number of fields is an error too.
8. An expression that cannot fire within 5 years of `start` (`0 0 30 2 *`) raises ValueError("never
   fires"). `n` = 0 gives an empty list (no error).
