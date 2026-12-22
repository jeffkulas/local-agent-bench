# Durations

`parse(text)` reads a duration and returns it as a whole number of milliseconds (an int).
`format(ms, max_units=None)` writes a number of milliseconds as text. Units: `w` (7 days), `d` (24
hours), `h`, `m` (minute), `s`, `ms`.

## parse

1. Unit form: one or more components `<number><unit>`, such as `1h30m`. Spaces may separate
   components but not split one (`1 h` is an error). Each unit appears at most once, and units come
   largest first (`30m1h` is an error). Units are lowercase.
2. A number is digits with an optional decimal fraction (`1.5h`). Only the last component may have
   a fraction: `1.5h30m` is an error, `1h0.5m` is not.
3. Clock form: `M:SS` or `H:MM:SS`. With two parts the first is MINUTES, so `1:30` is 90 seconds.
   Every part after the first is exactly two digits and below 60. The seconds may have a fraction
   of 1 to 3 digits: `0:00:01.5` is 1500 ms.
4. ISO form: `P`, then optional `nW` and `nD`, then optionally `T` and any of `nH`, `nM`, `nS` in that
   order. Letters are uppercase. There must be at least one component, and a `T` must be followed by
   at least one. `M` before the `T` (months) is an error. The fraction rule (2) applies.
5. A leading `-` makes any form negative. `+` is an error.
6. A plain number with no unit is an error, except `0`.
7. The result is rounded to the nearest millisecond, halves away from zero: `0.0005s` is 1 and
   `-0.0005s` is -1.
8. Anything else is a ValueError.

## format

9. The components `w d h m s ms`, largest first, leaving out those that are zero, separated by one
   space: `1d 1h 1m 1s 1ms`. Zero is `0s`. A negative duration is `-` followed by the format of its
   absolute value.
10. `max_units=n` keeps only the first n of the components that would be shown. The rest is dropped,
    not rounded: 1h 39m 59s 999ms with `max_units=1` is `1h`.
