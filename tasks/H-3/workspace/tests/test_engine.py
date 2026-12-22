from tpl.engine import render


def test_plain():
    assert render("hello", {}) == "hello"
