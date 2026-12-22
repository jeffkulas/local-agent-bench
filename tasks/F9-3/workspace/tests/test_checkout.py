from billing.checkout import total
from billing.models import Line


def test_total():
    assert total([Line("a", 1000, 2), Line("ship", 500, 1, "shipping")]) == 2500
