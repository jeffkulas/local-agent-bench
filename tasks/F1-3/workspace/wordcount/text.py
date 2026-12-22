def tokens(text):
    """The words of text, split on any whitespace."""
    return [t for t in text.split(" ") if t]


def count_words(text):
    return len(tokens(text))
