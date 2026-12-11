"""Hidden acceptance test for agent task 4 (--format json on invoice-cli).

Run by grade.py with the participant's work copy on PYTHONPATH. The spec it
checks is the one written in tasks/agent/README.md.
"""

import io
import json
import os
import unittest
from contextlib import redirect_stderr

from invoice.cli import main

SAMPLE = os.path.join(os.getcwd(), "data", "sample.csv")


def run(*args):
    out = io.StringIO()
    with redirect_stderr(io.StringIO()):
        try:
            code = main(list(args), stdout=out)
        except SystemExit as e:  # argparse errors
            code = e.code
    return code, out.getvalue()


class JsonFormat(unittest.TestCase):
    def setUp(self):
        code, out = run(SAMPLE, "--customer", "Acme AB", "--format", "json")
        self.assertEqual(code, 0)
        self.doc = json.loads(out)

    def test_header_fields(self):
        self.assertEqual(self.doc["customer"], "Acme AB")
        self.assertEqual(self.doc["currency"], "SEK")

    def test_lines(self):
        lines = self.doc["lines"]
        self.assertEqual(len(lines), 4)
        first = lines[0]
        self.assertEqual(first["description"], "Konsulttimmar backend")
        self.assertEqual(first["quantity"], 12)
        self.assertEqual(first["unit_price"], "1150.00")
        self.assertEqual(first["vat_rate"], 25)
        self.assertEqual(first["net"], "13800.00")
        self.assertEqual(lines[3]["unit_price"], "42.50")

    def test_totals_are_two_decimal_strings(self):
        self.assertEqual(self.doc["subtotal"], "16587.00")
        self.assertEqual(self.doc["discount"], "829.35")
        self.assertEqual(self.doc["total"], "19403.11")

    def test_vat_breakdown(self):
        self.assertEqual(self.doc["vat"], {"25": "3488.88", "12": "96.90", "6": "59.68"})


class TextStillDefault(unittest.TestCase):
    def test_default_is_text(self):
        code, out = run(SAMPLE, "--customer", "Acme AB")
        self.assertEqual(code, 0)
        self.assertIn("Total SEK", out)
        self.assertIn("19 403.11", out)

    def test_explicit_text(self):
        code, out = run(SAMPLE, "--customer", "Acme AB", "--format", "text")
        self.assertEqual(code, 0)
        self.assertIn("Invoice for: Acme AB", out)

    def test_unknown_format_is_rejected(self):
        code, _ = run(SAMPLE, "--customer", "Acme AB", "--format", "xml")
        self.assertNotEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
