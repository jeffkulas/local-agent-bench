from envx.loader import parse


def test_one():
    assert parse("A=1\n") == {"A": "1"}
