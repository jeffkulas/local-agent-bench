import utils


def total_line(amounts):
    return "Total " + utils.fmt_money(sum(amounts))
