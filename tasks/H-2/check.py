from pathlib import Path
from checks import *  # noqa: F401,F403
import re



def n_tests(root):
    return sum(len(re.findall(r"^def test_", p.read_text(), re.M)) for p in (root / "tests").glob("test_*.py"))


def check(ws, fixture):
    ok, why = hidden_pytest(ws, {"test_h.py": HIDDEN})
    if not ok:
        return ok, why
    if n_tests(ws) <= n_tests(fixture):
        return False, "no tests were added"
    return True, why


HIDDEN = r'''import pytest
from shop.pricing import price

def it(cat, qty, unit, sku="x"):
    return {"sku": sku, "qty": qty, "unit_price": unit, "category": cat}

def o(region, items, coupon=None, date="2026-12-01"):
    d = {"region": region, "date": date, "items": items}
    if coupon:
        d["coupon"] = coupon
    return d

def test_exact_cents_and_exempt_food():
    r = price(o("CA", [it("tools", 2, "12.49"), it("food", 3, "3.335")]))
    assert r == {"subtotal": "34.99", "discount": "0.00", "tax": "1.81", "shipping": "7.95", "total": "44.75", "notes": []}

def test_half_up_tax():
    r = price(o("CA", [it("tools", 1, "10.00")]))
    assert r["tax"] == "0.73" and r["total"] == "18.68"

def test_bulk_percent_coupon_and_discount_share():
    r = price(o("NY", [it("clothing", 10, "4.99"), it("tools", 1, "20.00")], "SAVE10"))
    assert r == {"subtotal": "67.40", "discount": "6.74", "tax": "1.60", "shipping": "0.00", "total": "62.26", "notes": []}

def test_gift_lines_get_no_bulk_and_no_coupon():
    r = price(o("OR", [it("gift", 10, "5.00"), it("tools", 1, "10.00")], "FIVE"))
    assert r["subtotal"] == "60.00" and r["discount"] == "5.00" and r["shipping"] == "0.00" and r["total"] == "55.00"

def test_fixed_coupon_is_capped():
    r = price(o("CA", [it("tools", 1, "30.00")], "BIG100"))
    assert r == {"subtotal": "30.00", "discount": "30.00", "tax": "0.00", "shipping": "7.95", "total": "7.95", "notes": []}

def test_expired_coupon_is_noted():
    r = price(o("CA", [it("tools", 1, "10.00")], "OLD20"))
    assert r["discount"] == "0.00" and r["notes"] == ["coupon OLD20 expired"] and r["total"] == "18.68"

def test_coupon_valid_on_its_last_day():
    r = price(o("OR", [it("tools", 1, "10.00")], "OLD20", date="2026-06-30"))
    assert r["discount"] == "2.00" and r["total"] == "15.95"

def test_free_shipping_threshold():
    assert price(o("OR", [it("tools", 1, "50.00")]))["total"] == "50.00"
    assert price(o("OR", [it("tools", 1, "49.99")]))["total"] == "57.94"

def test_gift_only_ships_free():
    r = price(o("OR", [it("gift", 1, "20.00")]))
    assert r["shipping"] == "0.00" and r["total"] == "20.00"

@pytest.mark.parametrize("order", [
    o("CA", [it("tools", 0, "1.00")]), o("CA", [it("tools", 1.5, "1.00")]), o("CA", [it("tools", 1, "1.00")], "NOPE"),
    o("ZZ", [it("tools", 1, "1.00")]), o("CA", [])])
def test_errors(order):
    with pytest.raises(ValueError):
        price(order)
'''
