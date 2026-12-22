from pager import page, total_pages


def test_even():
    assert total_pages(10, 5) == 2
    assert page(list("abcdefghij"), 2, 5) == list("fghij")
