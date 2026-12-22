from utils import fmt_money


def month(name, amount):
    # uses fmt_money for the figure
    return f"{name}: {fmt_money(amount)}"
