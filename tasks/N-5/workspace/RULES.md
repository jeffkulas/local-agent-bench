# Event roster

Build roster.csv (who gets a place) and waitlist.csv from the registrations in registrations/web.csv and
registrations/phone.csv. Leave the files you were given as they are.

1. A person is their email, in lower case with spaces at both ends trimmed. People in cancellations.txt are
   left out entirely (not on the roster, not on the waitlist).
2. Times: web.csv writes 2026-03-01T09:15:00; phone.csv writes 01.03.2026 09:15 (day first).
3. Someone who registered more than once is one person: their registration time is their earliest; their name,
   ticket and diet come from their latest registration.
4. Names: "Last, First" becomes "First Last"; runs of spaces become one space.
5. Tickets are standard or student. phone.csv writes Std and Stu.
6. Diet: lower case. Several items (split by / or ,) are trimmed, sorted and joined by ";". none, - and
   empty mean no diet (an empty field).
7. Places: 12 in all, and at most 4 of them for student tickets. People in vip.txt get a place first, whatever
   the counts, and do count toward them. Everyone else, in order of registration time (on a tie, by email):
   they get a place if one is left for their ticket; if not, they go on the waitlist, in that same order.
8. Badge: the first word of the name, a space, and the first letter of the last word with a dot ("Anna S.").
   When two people on the roster would get the same badge, both get their full name instead.
9. roster.csv: columns name,email,ticket,diet,badge, a header row, sorted by name (ignoring case).
10. waitlist.csv: columns position,name,email,ticket, a header row, position from 1.
