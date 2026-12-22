from pager import page, total_pages


def all_pages(items, per_page):
    return [page(items, p, per_page) for p in range(1, total_pages(len(items), per_page))]


def export_lines(items, per_page):
    return [f"page {i}: " + ", ".join(p) for i, p in enumerate(all_pages(items, per_page), 1)]
