from greet import greet


def test_default():
    assert greet("Ann") == "Hello, Ann!"
