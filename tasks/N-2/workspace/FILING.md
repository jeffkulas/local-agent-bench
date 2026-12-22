# Filing the inbox

Every file in inbox/ is deleted, left where it is, or moved, by these rules. Leave FILING.md as it is.

1. Junk is deleted: names starting with "~$", the names ".DS_Store" and "Thumbs.db", and names ending in ".tmp".
2. inbox/KEEP.txt lists names, one per line. Those files stay in inbox/ as they are, and so does KEEP.txt.
3. Every other file moves to archive/YYYY/MM/ by its date, with the new name YYYY-MM-DD_<slug>.<ext>.
4. The date is the first date in the file name, written YYYY-MM-DD, YYYY.MM.DD, YYYYMMDD or YYYY-MM (that one
   means day 01). With no date in the name, it is the date on a line "Date: YYYY-MM-DD" inside the file. A file
   with neither goes to archive/undated/ with the name <slug>.<ext>.
5. The slug: take the name without its extension; drop a copy mark " (N)" at its end; take out the date (as it is
   written in the name, only the first date); make it lower case; replace each run of characters other than a-z
   and 0-9 by one "-"; drop any "-" at the start or end.
6. The extension (after the last dot) is written in lower case.
7. Versions: files whose slugs end in -v<N> (N a number) are versions of one document when the rest of the slug
   and the date are the same. Only the highest N is filed (its slug keeps -v<N>); each other version moves to
   superseded/ with its name unchanged.
8. When two files would get the same archive path, take them in order of their original names (plain
   character-code order, as `LC_ALL=C sort`: capitals before small letters). If a file's content is the same as
   the file already there, delete it; if not, add "-2" to its slug (then "-3", and so on).
9. Write archive/INDEX.csv with the columns path,original and a header row: one row per file filed in archive/
   (path relative to archive/, original as the file's name was in inbox/), sorted by path. INDEX.csv does not
   list itself.
