"""Read invoice line items from CSV.

Expected columns: description, quantity, unit_price, vat_rate
vat_rate is given in percent ("25", "12", "6").
"""

import csv
from decimal import Decimal, InvalidOperation

from .models import Invoice, LineItem

VALID_VAT_RATES = {Decimal("0"), Decimal("6"), Decimal("12"), Decimal("25")}


class ParseError(ValueError):
    pass


def parse_line(row, line_no):
    try:
        description = row["description"].strip()
        quantity = int(row["quantity"])
        unit_price = Decimal(row["unit_price"].replace(",", ".").strip())
        vat_percent = Decimal(row["vat_rate"].strip().rstrip("%"))
    except (KeyError, ValueError, InvalidOperation) as exc:
        raise ParseError("line %d: %s" % (line_no, exc)) from exc

    if not description:
        raise ParseError("line %d: empty description" % line_no)
    if quantity <= 0:
        raise ParseError("line %d: quantity must be positive" % line_no)
    if vat_percent not in VALID_VAT_RATES:
        raise ParseError("line %d: unsupported VAT rate %s%%" % (line_no, vat_percent))

    return LineItem(description, quantity, unit_price, vat_percent / 100)


def read_invoice(fileobj, customer, currency="SEK"):
    reader = csv.DictReader(fileobj)
    invoice = Invoice(customer=customer, currency=currency)
    # line 1 is the header
    for line_no, row in enumerate(reader, start=2):
        invoice.lines.append(parse_line(row, line_no))
    return invoice
