# Billing conventions

1. Money is always an int number of cents. Never use float for money.
2. A line's amount is unit cents × qty.
3. A percentage discount is worked out per line, on the line's amount, and rounded to a whole
   cent half up (0.5 cent rounds up). Python's round() rounds half to even, so do not use it;
   use decimal with ROUND_HALF_UP.
4. Discounts apply to lines of kind "item" only. Shipping is never discounted.
5. A discount never makes a line negative.
6. Coupon codes are case-insensitive and surrounding spaces are ignored. An unknown code raises
   ValueError("unknown coupon: CODE") with the code in upper case, trimmed.
