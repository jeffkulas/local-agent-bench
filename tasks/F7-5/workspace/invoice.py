from utils import fmt_money


def line(item, amount):
    return f"{item}: {fmt_money(amount)}"
