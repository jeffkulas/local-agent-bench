# Pricing an order

`price(order)` takes an order like

    {"region": "CA", "date": "2026-12-01", "coupon": "SAVE10",
     "items": [{"sku": "B-1", "qty": 2, "unit_price": "12.49", "category": "tools"}]}

(`coupon` is optional) and returns

    {"subtotal": "...", "discount": "...", "tax": "...", "shipping": "...", "total": "...", "notes": [...]}

with every amount as a string with two decimals.

1. Money is exact: use decimal arithmetic, never floats. "Round" below means round to cents,
   halves up (0.725 becomes 0.73).
2. A line's amount is qty x unit_price, rounded. qty must be a whole number of at least 1;
   otherwise, or when there are no items, raise ValueError.
3. Bulk: a line with qty of 10 or more gets 5% off its amount (the 5% is rounded, then taken
   off). Gift cards (category "gift") never get bulk.
4. subtotal is the sum of the line amounts after bulk.
5. Coupons are in coupons.json; an unknown code is a ValueError. A coupon whose `expires` date is
   before the order's `date` gives no discount, and notes gets `coupon CODE expired`. Coupons
   apply only to the eligible amount: the sum of the lines that are not gift cards. A `percent`
   coupon's discount is that percent of the eligible amount, rounded; an `amount` coupon's
   discount is that amount, but never more than the eligible amount.
6. Tax: the region's rate and exempt categories are in tax.json; an unknown region is a
   ValueError. The taxable amount is the sum of the lines that are neither gift cards nor in an
   exempt category. The discount reduces it by its share: discount x taxable / eligible, rounded.
   tax = (taxable - that share) x rate, rounded.
7. Shipping is 7.95, or 0 when subtotal - discount is 50.00 or more, or when every line is a gift card.
8. total = subtotal - discount + tax + shipping.
