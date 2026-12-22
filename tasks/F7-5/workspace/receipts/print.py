from utils import fmt_money as money


def receipt(items):
    return "\n".join(f"{n} {money(a)}" for n, a in items)
