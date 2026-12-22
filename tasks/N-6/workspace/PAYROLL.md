# Payroll from timesheets

Write payroll.csv and exceptions.csv from punches.csv, rates.csv and holidays.txt. Leave those files as they are.

1. Round each punch time to the nearest quarter hour: 7 minutes past a quarter or less rounds down, 8 or more
   rounds up (08:07 -> 08:00, 08:08 -> 08:15).
2. A shift whose out time (after rounding) is not after its in time ends the next day. All its hours belong to
   the day it started.
3. Hours worked are out minus in. A shift of more than 6 hours has 30 minutes of unpaid break taken off (a shift
   of exactly 6 hours does not).
4. A punch with no out time is not paid. It goes in exceptions.csv: columns employee,date,problem with the
   problem "missing punch-out", a header row, sorted by employee then date.
5. Rate: the employee's rate in rates.csv with the latest "from" date on or before the day the shift started.
6. Hours on a day in holidays.txt are holiday hours, paid at 2 times the rate. They do not count toward 40.
7. Weeks run Monday to Sunday. In each week, an employee's first 40 hours that are not holiday hours, in the
   order they were worked, are regular hours; the rest are overtime, paid at 1.5 times the rate. A shift that
   crosses 40 is split.
8. payroll.csv: columns employee,regular_hours,overtime_hours,holiday_hours,pay, a header row, one row per
   employee in punches.csv, sorted by employee. Hours and pay have two decimals. Work out pay exactly and round
   half up to cents only at the end.
