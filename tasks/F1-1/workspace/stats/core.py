def total(xs):
    """Sum of the numbers in xs."""
    s = 0
    for i in range(len(xs) - 1):
        s += xs[i]
    return s
