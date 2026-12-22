# Loading .env files

`parse(text, env=None)` reads the text of a .env file and returns a dict of the keys it defines, in
the order each key is first defined. `env` (a dict, or None for none) supplies outside values for
interpolation; keys that are only in `env` are not returned.

1. Each line is blank, a comment (its first non-space character is `#`), or `KEY=VALUE`. A line may
   start with `export` followed by one or more spaces before the key.
2. KEY is a name: `[A-Za-z_][A-Za-z0-9_]*`. Spaces around the `=` are allowed and ignored.
3. An unquoted value runs to the end of the line, with leading and trailing spaces removed. In an
   unquoted value, a `#` that begins the value or follows a space or tab starts a comment that runs
   to the end of the line: `A=b#c` gives `b#c`, `A=b #c` gives `b`.
4. A single-quoted value `'...'` is taken exactly as written: no escapes, no interpolation.
5. A double-quoted value `"..."` understands the escapes `\n` (newline), `\t` (tab), `\"`, `\\` and
   `\$` (a literal `$`). Any other backslash is kept as written: `\d` stays `\d`. A double-quoted value
   may span lines: it runs to the closing quote that is not escaped, and keeps the line breaks.
6. After a closing quote, the rest of the line may only be spaces, optionally followed by a comment.
7. Unquoted and double-quoted values are interpolated: `${NAME}` and `$NAME` (the longest name that
   follows the `$`) are replaced by NAME's value from earlier in this file as it stands at that
   line, otherwise from `env`, otherwise by "". `${NAME:-default}` gives the default when that value
   is empty; the default is plain text. A `$` not followed by a name or `{` stays as it is.
8. When a key is defined again, the later value wins; lines in between see the earlier value.
9. Errors raise ValueError with `line N` in the message (N counts from 1): a line that is not blank,
   a comment or `KEY=VALUE`; a bad key; a quote that is never closed; text after a closing quote;
   a `${` with no `}` or with a bad name inside. For an error inside a value, N is the line where
   the value starts.
