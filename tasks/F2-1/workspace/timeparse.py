def parse_duration(text):
    """Minutes in a duration written as hours and/or minutes.

    "3h 20m" -> 200, "45m" -> 45, "2h" -> 120. Extra spaces are allowed
    (" 1h  5m " -> 65). Anything else (empty text, other units, words)
    raises ValueError.
    """
    raise NotImplementedError
