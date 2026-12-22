from pathlib import Path
from checks import *  # noqa: F401,F403


def check(ws, fixture):
    if bad := unchanged(ws, fixture, except_=("wordcount/",)):
        return False, f"changed outside the package: {bad}"
    return hidden_pytest(ws, {"test_h.py": r"""
from wordcount.text import count_words, tokens
def test_h():
    assert tokens("a\tb  c") == ["a", "b", "c"]
    assert tokens(" x\n\ny ") == ["x", "y"]
    assert count_words("") == 0
    assert count_words("one") == 1
"""})
