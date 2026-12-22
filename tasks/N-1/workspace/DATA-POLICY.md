# Cleaning contacts.csv

Write clean.csv (the rows that pass) and rejects.csv (the rows that don't). Leave contacts.csv as it is.

## clean.csv

1. Columns, in this order: id,name,email,phone,country,joined. A header row first. Rows sorted by id as a number.
2. Trim spaces at the start and end of every field.
3. name: a name written "Last, First" becomes "First Last". A run of spaces inside becomes one space. Each word
   starts with a capital and the rest is lower case; inside a word, a letter right after - or ' is also a capital
   (o'brien -> O'Brien, smith-jones -> Smith-Jones). The words van, von, de and da stay lower case unless they are
   the first word.
4. email: lower case.
5. phone: keep only the digits, and a + if the phone starts with one. Then:
   - it starts with +: keep it so;
   - country US and 10 digits: +1 then the digits;
   - country US and 11 digits starting with 1: + then the digits;
   - country GB and 11 digits starting with 0: +44 then the digits without that 0;
   - country DE and starting with 0: +49 then the digits without that 0;
   - empty: stays empty.
   Anything else is a bad phone.
6. country: a code in capitals. US for US, USA, U.S., United States. GB for GB, UK, United Kingdom, Great
   Britain, England. DE for DE, Germany, Deutschland. Case does not matter. Anything else is an unknown country.
7. joined: written as YYYY-MM-DD. contacts.csv has three forms: YYYY-MM-DD; with slashes, which is MM/DD/YYYY
   for US rows and DD/MM/YYYY for GB and DE rows; and D Mon YYYY (3 Feb 2024). A date that does not exist is a
   bad date.

## rejects.csv

8. Columns: id,reason. A header row first. Rows sorted by id as a number.
9. A row is rejected for the first problem found, in this order: bad email, unknown country, bad phone, bad date.
   An email is good when it has no spaces, exactly one @, something before the @, and a dot in the part after
   the @ that is not its first or last character.
10. Rows that pass and have the same email (after rule 4) are duplicates: keep the one with the latest joined
    date (on a tie, the lowest id). Each other one is rejected with the reason "duplicate of <id kept>". Rows
    rejected for another reason are not duplicates of anything.
11. The reasons are exactly: bad email, unknown country, bad phone, bad date, duplicate of <id>.
