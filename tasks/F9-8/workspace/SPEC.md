# merge(base, override) -> dict

Combine two configuration dicts. The result is a new dict; neither input is changed, and the
result shares no lists or dicts with them.

- A key only in one of them is kept as it is.
- When both have a key and both values are dicts, they are merged by these same rules.
- Otherwise the override's value wins. Lists are replaced, not joined.
- An override value of None removes the key from the result (whether or not base has it).
- An override key "+name" appends its list to base's list under "name" (the result has "name",
  never "+name"). If base has no "name", the result's "name" is the override's list. If base's
  "name" is not a list, raise TypeError.
