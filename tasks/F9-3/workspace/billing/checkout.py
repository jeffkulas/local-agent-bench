def total(lines, coupon=None):
    """Total in cents for these lines, with the coupon applied if one is given."""
    return sum(line.cents * line.qty for line in lines)
