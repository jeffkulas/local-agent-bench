from wordcount.text import count_words


def test_lines():
    assert count_words("a b\nc") == 3
