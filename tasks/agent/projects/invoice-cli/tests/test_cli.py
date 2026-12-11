import io
import os
import unittest
from contextlib import redirect_stderr

from invoice.cli import main

SAMPLE = os.path.join(os.path.dirname(__file__), "..", "data", "sample.csv")


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        out = io.StringIO()
        with redirect_stderr(io.StringIO()):
            code = main(list(args), stdout=out)
        return code, out.getvalue()

    def test_prints_customer_and_total(self):
        code, out = self.run_cli(SAMPLE, "--customer", "Acme AB")
        self.assertEqual(code, 0)
        self.assertIn("Invoice for: Acme AB", out)
        self.assertIn("Total SEK", out)
        self.assertIn("19 403.11", out)

    def test_missing_file_returns_error_code(self):
        code, _ = self.run_cli("does-not-exist.csv", "--customer", "X")
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
