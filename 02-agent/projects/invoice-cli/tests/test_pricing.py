import unittest
from decimal import Decimal

from invoice.models import Invoice, LineItem
from invoice.pricing import compute_totals, money


def line(qty, price, vat="0.25"):
    return LineItem("item", qty, Decimal(price), Decimal(vat))


class PricingTests(unittest.TestCase):
    def test_money_rounds_half_up(self):
        self.assertEqual(money(Decimal("2.675")), Decimal("2.68"))
        self.assertEqual(money(Decimal("2.665")), Decimal("2.67"))

    def test_small_order_has_no_discount(self):
        t = compute_totals(Invoice("A", lines=[line(2, "100.00")]))
        self.assertEqual(t.subtotal, Decimal("200.00"))
        self.assertEqual(t.discount, Decimal("0.00"))
        self.assertEqual(t.vat_total, Decimal("50.00"))
        self.assertEqual(t.total, Decimal("250.00"))

    def test_mixed_vat_rates(self):
        t = compute_totals(Invoice("A", lines=[line(1, "100.00", "0.25"), line(1, "100.00", "0.06")]))
        self.assertEqual(t.vat_by_rate[Decimal("0.25")], Decimal("25.00"))
        self.assertEqual(t.vat_by_rate[Decimal("0.06")], Decimal("6.00"))
        self.assertEqual(t.total, Decimal("231.00"))

    def test_large_order_gets_discount_before_vat(self):
        t = compute_totals(Invoice("A", lines=[line(1, "20000.00")]))
        self.assertEqual(t.discount, Decimal("1000.00"))
        self.assertEqual(t.net_total, Decimal("19000.00"))
        self.assertEqual(t.vat_total, Decimal("4750.00"))
        self.assertEqual(t.total, Decimal("23750.00"))

    def test_discount_applies_at_exactly_the_threshold(self):
        # "10 000 or more" -- see the business rules in pricing.py
        t = compute_totals(Invoice("A", lines=[line(4, "2500.00")]))
        self.assertEqual(t.subtotal, Decimal("10000.00"))
        self.assertEqual(t.discount, Decimal("500.00"))
        self.assertEqual(t.total, Decimal("11875.00"))

    def test_empty_invoice(self):
        t = compute_totals(Invoice("A"))
        self.assertEqual(t.total, Decimal("0.00"))


if __name__ == "__main__":
    unittest.main()
