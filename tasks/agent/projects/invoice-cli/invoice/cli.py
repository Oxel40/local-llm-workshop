"""Command-line entry point.

Usage:
    python3 -m invoice data/sample.csv --customer "Acme AB"
"""

import argparse
import sys

from .parser import ParseError, read_invoice
from .pricing import compute_totals
from .render import render_text


def build_parser():
    p = argparse.ArgumentParser(prog="invoice", description="Print an invoice from a CSV of line items.")
    p.add_argument("csv_file", help="CSV with columns description,quantity,unit_price,vat_rate")
    p.add_argument("--customer", required=True, help="customer name printed on the invoice")
    p.add_argument("--currency", default="SEK")
    return p


def main(argv=None, stdout=None):
    stdout = stdout or sys.stdout
    args = build_parser().parse_args(argv)
    try:
        with open(args.csv_file, newline="", encoding="utf-8") as f:
            invoice = read_invoice(f, customer=args.customer, currency=args.currency)
    except (OSError, ParseError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
    totals = compute_totals(invoice)
    stdout.write(render_text(invoice, totals))
    return 0
