"""Validate and parse Swedish personal identity numbers (personnummer).

Accepted input formats:
    YYMMDD-NNNC     dash: younger than 100 years
    YYMMDD+NNNC     plus: 100 years or older
    YYMMDDNNNC      no separator, treated like dash
    YYYYMMDDNNNC    full year, optional '-' before NNNC

Rules:
- C is a Luhn check digit computed over the 9 digits YYMMDDNNN.
- Samordningsnummer (coordination numbers) add 60 to the day: 811278-xxxx
  means born the 18th.
- The third digit of NNN is odd for men and even for women.
- With a two-digit year, the century is chosen so that the person is between
  0 and 99 years old on the reference date (or 100+ for '+').
"""

import datetime
import re
from collections import namedtuple

Personnummer = namedtuple("Personnummer", "birth_date serial check sex coordination")

_PATTERN = re.compile(r"^(\d{1,2})?(\d{2})(\d{2})(\d{2})([-+]?)(\d{3})(\d)$")


class InvalidPersonnummer(ValueError):
    pass


def luhn_checksum(digits):
    """Return the Luhn check digit for a string of digits."""
    total = 0
    for i, ch in enumerate(digits):
        n = int(ch)
        if i % 2 == 0:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return (10 - total % 10) % 10


def _resolve_century(yy, month, day, separator, today):
    year = today.year - today.year % 100 + yy  # same century as today
    if (year, month, day) > (today.year, today.month, today.day):
        year -= 100  # not born yet, so it must be the previous century
    if separator == "+":
        year -= 100
    return year


def parse(value, today=None):
    """Parse a personnummer string. Raises InvalidPersonnummer."""
    if not isinstance(value, str):
        raise InvalidPersonnummer("expected a string")
    today = today or datetime.date.today()
    m = _PATTERN.match(value.strip())
    if not m:
        raise InvalidPersonnummer("bad format: %r" % value)

    cc, yy, mm, dd, sep, serial, check = m.groups()
    if cc and sep == "+":
        raise InvalidPersonnummer("'+' is only allowed with a two-digit year")

    day = int(dd)
    coordination = day > 60
    if coordination:
        day -= 60

    if cc:
        year = int(cc + yy)
    else:
        year = _resolve_century(int(yy), int(mm), day, sep, today)

    try:
        birth_date = datetime.date(year, int(mm), day)
    except ValueError:
        raise InvalidPersonnummer("no such date: %s" % value)

    if birth_date > today:
        raise InvalidPersonnummer("birth date in the future")

    if luhn_checksum(yy + mm + dd + serial) != int(check):
        raise InvalidPersonnummer("wrong check digit")

    sex = "male" if int(serial[2]) % 2 == 1 else "female"
    return Personnummer(birth_date, serial, int(check), sex, coordination)


def is_valid(value, today=None):
    try:
        parse(value, today)
        return True
    except InvalidPersonnummer:
        return False


def format_long(value, today=None):
    """Return the canonical 12-digit form YYYYMMDD-NNNC."""
    p = parse(value, today)
    d = p.birth_date
    day = d.day + 60 if p.coordination else d.day
    return "%04d%02d%02d-%s%d" % (d.year, d.month, day, p.serial, p.check)
