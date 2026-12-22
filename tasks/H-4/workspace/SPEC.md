# Versions and ranges

## Versions

A version is `MAJOR.MINOR.PATCH`, optionally followed by `-PRERELEASE`, and may start with `v`.
The three numbers have no leading zeros. PRERELEASE is identifiers made of [0-9A-Za-z-],
separated by dots. Anything else is a ValueError.

`compare(a, b)` returns -1, 0 or 1:
1. MAJOR, MINOR and PATCH compare as numbers, in that order.
2. A version with a prerelease is lower than the same version without one.
3. Prereleases compare identifier by identifier, left to right: identifiers of digits only
   compare as numbers and are lower than other identifiers; others compare as ASCII text. When
   every identifier compared is equal, the one with more identifiers is greater.

## Ranges

`satisfies(version, range)` says whether the version is in the range (True or False).
4. A comparator is an operator (`>`, `>=`, `<`, `<=`, `=`, or none, meaning `=`) and a version;
   spaces may follow the operator. Comparators separated by spaces must all hold. `||` separates
   alternatives: the range is satisfied when any alternative is.
5. `^1.2.3` means `>=1.2.3 <2.0.0`: it allows changes that do not touch the leftmost non-zero
   number. `^0.2.3` is `>=0.2.3 <0.3.0`; `^0.0.3` is `>=0.0.3 <0.0.4`; `^1.2` is `>=1.2.0 <2.0.0`.
6. `~1.2.3` means `>=1.2.3 <1.3.0`; `~1.2` is `>=1.2.0 <1.3.0`; `~1` is `>=1.0.0 <2.0.0`.
7. X-ranges: `*`, `x` and an empty range match any version; `1.x` and `1` mean `>=1.0.0 <2.0.0`;
   `1.2.x` and `1.2` mean `>=1.2.0 <1.3.0`. An x-range with an operator (`>1.x`) is a ValueError.
8. Hyphen ranges: `1.2.3 - 2.3.4` means `>=1.2.3 <=2.3.4`. A partial version on the right allows
   everything it covers: `1.2.3 - 2.3` is `>=1.2.3 <2.4.0`, `1 - 2` is `>=1.0.0 <3.0.0`.
9. A version with a prerelease satisfies an alternative only when that alternative also has a
   comparator whose version has the same MAJOR.MINOR.PATCH and a prerelease. So
   `1.2.3-beta.2` satisfies `>=1.2.3-beta.1`, but `1.2.4-beta` does not, and `*` matches no
   prerelease.
10. A version or range that cannot be read is a ValueError.
