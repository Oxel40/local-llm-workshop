"""Facilitator's reference test suite for the personnummer project.

Not shown to participants. Used by make_pnr_mutants.py to prove every mutant
is killable, and handy as an answer key to compare against what the agent wrote.
"""

import datetime
import unittest

from pnr import InvalidPersonnummer, format_long, is_valid, luhn_checksum, parse

TODAY = datetime.date(2026, 12, 10)


class Reference(unittest.TestCase):
    def test_luhn(self):
        self.assertEqual(luhn_checksum("811218987"), 6)
        self.assertEqual(luhn_checksum("640823323"), 4)

    def test_valid_formats(self):
        for s in ["811218-9876", "8112189876", "198112189876", "19811218-9876"]:
            self.assertTrue(is_valid(s, TODAY), s)

    def test_wrong_check_digit(self):
        self.assertFalse(is_valid("811218-9875", TODAY))

    def test_bad_format(self):
        for s in ["", "81121-9876", "81121898761", "811218 9876", "abcdef-ghij", "8112189876 x", "9811218-9876"]:
            self.assertFalse(is_valid(s, TODAY), s)
        self.assertFalse(is_valid(8112189876, TODAY))

    def test_invalid_dates(self):
        self.assertFalse(is_valid("811318-9875", TODAY))  # month 13 (checksum valid)
        self.assertFalse(is_valid("19010229-1234", TODAY))  # 1900 not a leap year

    def test_leap_day(self):
        self.assertTrue(is_valid("20000229-3454", TODAY))

    def test_sex(self):
        self.assertEqual(parse("811218-9876", TODAY).sex, "male")  # 7 odd
        self.assertEqual(parse("640823-3226", TODAY).sex, "female")  # 2 even

    def test_coordination_number(self):
        p = parse("811278-9873", TODAY)
        self.assertTrue(p.coordination)
        self.assertEqual(p.birth_date, datetime.date(1981, 12, 18))
        self.assertEqual(format_long("811278-9873", TODAY), "19811278-9873")

    def test_century_dash(self):
        self.assertEqual(parse("101010-1234", TODAY).birth_date.year, 2010)
        self.assertEqual(parse("811218-9876", TODAY).birth_date.year, 1981)

    def test_born_today_is_age_zero(self):
        self.assertEqual(parse("261210-1234", TODAY).birth_date, TODAY)

    def test_later_this_year_means_previous_century(self):
        self.assertEqual(parse("261220-1232", TODAY).birth_date.year, 1926)

    def test_plus_means_100_plus(self):
        self.assertEqual(parse("101010+1234", TODAY).birth_date.year, 1910)

    def test_plus_not_allowed_with_full_year(self):
        self.assertFalse(is_valid("19101010+1234", TODAY))

    def test_future_full_year(self):
        self.assertFalse(is_valid("20301010-1230", TODAY))

    def test_format_long(self):
        self.assertEqual(format_long("8112189876", TODAY), "19811218-9876")


if __name__ == "__main__":
    unittest.main()
