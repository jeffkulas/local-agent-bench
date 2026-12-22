from config.merge import merge


def test_simple():
    assert merge({"a": 1}, {"b": 2}) == {"a": 1, "b": 2}
