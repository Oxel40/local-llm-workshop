"""Totals, volume discount and VAT.

Business rules:
- Orders with a net subtotal of 10 000 or more (before VAT) get a 5 % volume
  discount. The discount is spread over all lines proportionally, so VAT is
  computed on the discounted amounts.
- All money amounts are rounded to 2 decimals, half up.
"""

from collections import OrderedDict
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from typing import Dict

DISCOUNT_THRESHOLD = Decimal("10000")
DISCOUNT_RATE = Decimal("0.05")
CENT = Decimal("0.01")


def money(value):
    return Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)


@dataclass
class Totals:
    subtotal: Decimal
    discount: Decimal
    net_total: Decimal
    vat_by_rate: Dict[Decimal, Decimal]
    vat_total: Decimal
    total: Decimal


def subtotal(invoice):
    return money(sum((line.net for line in invoice.lines), Decimal("0")))


def discount_for(amount):
    if amount > DISCOUNT_THRESHOLD:
        return money(amount * DISCOUNT_RATE)
    return Decimal("0.00")


def compute_totals(invoice):
    sub = subtotal(invoice)
    discount = discount_for(sub)
    factor = (sub - discount) / sub if sub else Decimal("1")

    vat_by_rate = OrderedDict()
    for line in sorted(invoice.lines, key=lambda l: l.vat_rate, reverse=True):
        discounted_net = line.net * factor
        vat_by_rate.setdefault(line.vat_rate, Decimal("0"))
        vat_by_rate[line.vat_rate] += discounted_net * line.vat_rate

    vat_by_rate = OrderedDict((rate, money(v)) for rate, v in vat_by_rate.items())
    vat_total = money(sum(vat_by_rate.values(), Decimal("0")))
    net_total = sub - discount
    return Totals(
        subtotal=sub,
        discount=discount,
        net_total=net_total,
        vat_by_rate=vat_by_rate,
        vat_total=vat_total,
        total=net_total + vat_total,
    )
