from shop.pricing import price


def test_simple():
    r = price({"region": "OR", "date": "2026-12-01",
               "items": [{"sku": "a", "qty": 1, "unit_price": "60.00", "category": "tools"}]})
    assert r["total"] == "60.00"
