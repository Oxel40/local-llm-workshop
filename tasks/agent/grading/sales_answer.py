#!/usr/bin/env python3
"""Answer key for the sales-report task, computed from the data itself.

    python3 tasks/agent/grading/sales_answer.py            # print the correct answer
    python3 tasks/agent/grading/sales_answer.py --traps    # also show what each shortcut gives
"""

import csv
import datetime
import os
import sys
from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "projects", "sales-report", "data")


def parse_date(s):
    s = s.strip()
    if "." in s:
        d, m, y = s.split(".")
        return datetime.date(int(y), int(m), int(d))
    return datetime.date.fromisoformat(s)


def load_rates():
    with open(os.path.join(DATA, "eur_sek.csv"), newline="", encoding="utf-8") as f:
        return {row["month"]: Decimal(row["rate"]) for row in csv.DictReader(f)}


def revenue_by_region(normalize_region=True, convert_eur=True, status_exact=False, skip_dotted_dates=False):
    rates = load_rates()
    totals = defaultdict(Decimal)
    with open(os.path.join(DATA, "orders.csv"), newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if skip_dotted_dates and "." in row["order_date"]:
                continue
            d = parse_date(row["order_date"])
            if not (datetime.date(2026, 7, 1) <= d <= datetime.date(2026, 9, 30)):
                continue
            status = row["status"] if status_exact else row["status"].strip().lower()
            if status != "completed":
                continue
            amount = int(row["quantity"]) * Decimal(row["unit_price"])
            if row["currency"].strip().upper() == "EUR" and convert_eur:
                amount *= rates[d.strftime("%Y-%m")]
            region = row["region"].strip().title() if normalize_region else row["region"]
            totals[region] += amount
    return totals


def top(totals):
    region, amount = max(totals.items(), key=lambda kv: kv[1])
    return region, int(amount.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def answer():
    return top(revenue_by_region())


if __name__ == "__main__":
    region, amount = answer()
    print("correct: %s;%d" % (region, amount))
    if "--traps" in sys.argv:
        for name, kw in [
            ("region not normalized", dict(normalize_region=False)),
            ("EUR not converted", dict(convert_eur=False)),
            ("status case-sensitive", dict(status_exact=True)),
            ("dd.mm.yyyy rows dropped", dict(skip_dotted_dates=True)),
        ]:
            print("%-26s %s;%d" % (name + ":", *top(revenue_by_region(**kw))))
        print()
        for r, a in sorted(revenue_by_region().items(), key=lambda kv: -kv[1]):
            print("  %-6s %14.2f" % (r, a))
