# Home maintenance routine

assets.csv lists what we own and when it was installed. tasks.csv lists the upkeep tasks by asset,
with their names. The manuals in manuals/ say how often to do them. service_log.csv records each time
a task was done; we add rows as we go.

1. Write schedule.csv (asset,task,every_months, with a header row): one row for each task in
   tasks.csv whose manual gives a time interval, in months (a year is 12 months). Leave out tasks
   whose manual gives no time interval (only a distance, say) and tasks with no manual.
2. Write due.py. `python due.py YYYY-MM-DD` must run with no help, read only these files, and write:
   - out/due.csv: asset,task,last_done,due,status for every task in schedule.csv. last_done is the
     latest service_log.csv date for that asset and task on or before the given date, or the
     asset's installed date if there is none. due is last_done plus every_months months (when that
     day does not exist in the month, use the month's last day). status is overdue when due is
     before the given date, due_soon when due is within 30 days after it (inclusive), and ok
     otherwise. Sorted by due, then asset, then task.
   - out/needs_info.csv: asset,task for every task in tasks.csv that is not in schedule.csv,
     sorted by asset then task.
   Both with a header row.
