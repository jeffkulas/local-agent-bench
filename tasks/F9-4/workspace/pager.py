def total_pages(n_items, per_page):
    """How many pages n_items fill at per_page items a page (0 items: 0 pages)."""
    return n_items // per_page


def page(items, number, per_page):
    """Page `number` (1-based) of items."""
    start = (number - 1) * per_page
    return items[start:start + per_page]
