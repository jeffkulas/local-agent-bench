"""Command line: python -m ledgerkit <command> ..."""
from __future__ import annotations

import argparse
import sys

from ledgerkit.importers import BANKS, load
from ledgerkit.report import monthly_totals


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="ledgerkit")
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("monthly", help="money in and out per month")
    m.add_argument("file")
    m.add_argument("--bank", required=True, choices=sorted(BANKS))
    a = ap.parse_args(argv)
    if a.cmd == "monthly":
        for month, (out, inn) in monthly_totals(load(a.bank, a.file)).items():
            print(f"{month} out {out:.2f} in {inn:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
