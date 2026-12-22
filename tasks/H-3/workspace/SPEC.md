# Templates

`render(template, context, strict=False)` returns the template's text with its tags filled in from
`context` (a dict).

1. `{{ name }}` is replaced by the value as text (`str(value)`). Spaces inside the braces are
   optional. A name that is missing, or whose value is None, gives "" - unless `strict` is true,
   when a missing name raises KeyError.
2. A name may be dotted: `a.b.c`. Each step takes the dict key, or else the attribute.
3. What `{{ }}` puts in is HTML-escaped: & < > " ' become &amp; &lt; &gt; &quot; &#x27; - unless the
   last filter is `safe`.
4. Filters follow the name with `|` and apply left to right: `upper`, `lower`, `title`, `length`,
   `default:"text"` (used when the value is missing, None or ""), `join:"sep"`, `safe`. Spaces
   around `|` are allowed. An unknown filter raises ValueError naming the filter and its line,
   as `line N` (lines count from 1).
5. `{% if name %}...{% endif %}`, with an optional `{% else %}`, and `{% if not name %}`. A name is
   true as in Python. Blocks nest.
6. `{% for x in name %}...{% endfor %}` repeats its body for each item. Inside it, `x` is the item
   and `loop.index` (from 1), `loop.first` and `loop.last` describe the position; other names stay
   visible. After the loop, `x` is what it was before.
7. `{# ... #}` is a comment and gives nothing.
8. A line that holds only one `{% %}` or `{# #}` tag, apart from spaces, disappears entirely,
   its line break included. Other lines keep their text and line breaks.
9. A block that is not closed, an `else`, `endif` or `endfor` without its opening tag, or an unknown
   `{% %}` tag raises ValueError with `line N` of the offending tag (the opening tag, for a block
   that is not closed).
