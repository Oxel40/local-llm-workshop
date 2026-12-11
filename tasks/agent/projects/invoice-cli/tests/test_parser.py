import io
import unittest
from decimal import Decimal

from invoice.parser import ParseError, read_invoice

HEADER = "description,quantity,unit_price,vat_rate\n"


def parse(body):
    return read_invoice(io.StringIO(HEADER + body), customer="Test AB")


class ParserTests(unittest.TestCase):
    def test_reads_lines(self):
        inv = parse("Widget,2,100.00,25\nBook,1,50,6\n")
        self.assertEqual(len(inv.lines), 2)
        self.assertEqual(inv.lines[0].quantity, 2)
        self.assertEqual(inv.lines[0].vat_rate, Decimal("0.25"))
        self.assertEqual(inv.lines[1].vat_rate, Decimal("0.06"))

    def test_accepts_decimal_comma_and_percent_sign(self):
        inv = parse('Widget,1,"99,90",25%\n')
        self.assertEqual(inv.lines[0].unit_price, Decimal("99.90"))

    def test_rejects_unknown_vat_rate(self):
        with self.assertRaises(ParseError):
            parse("Widget,1,10,20\n")

    def test_rejects_non_positive_quantity(self):
        with self.assertRaises(ParseError):
            parse("Widget,0,10,25\n")

    def test_error_mentions_line_number(self):
        with self.assertRaisesRegex(ParseError, "line 3"):
            parse("Widget,1,10,25\nBroken,x,10,25\n")


if __name__ == "__main__":
    unittest.main()
