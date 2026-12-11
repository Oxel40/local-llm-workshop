#!/usr/bin/env python3
"""Regenerate pnr_mutants/ from the original personnummer.py.

Each mutant is the original module with one small, realistic bug. The script
checks that the original passes the reference suite and that the reference
suite kills every mutant, so every mutant is catchable by a good test suite.

    python3 tasks/agent/grading/make_pnr_mutants.py
"""

import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.join(HERE, "..", "projects", "personnummer")
ORIGINAL = os.path.join(PROJECT, "pnr", "personnummer.py")
OUT = os.path.join(HERE, "pnr_mutants")
REFERENCE = os.path.join(HERE, "pnr_reference_tests.py")

MUTANTS = {
    "m01_luhn_wrong_position": ("if i % 2 == 0:", "if i % 2 == 1:"),
    "m02_luhn_no_digit_sum": ("            if n > 9:\n                n -= 9\n", ""),
    "m03_no_coordination": ("coordination = day > 60", "coordination = False"),
    "m04_plus_ignored": ('    if separator == "+":\n        year -= 100', '    if separator == "+":\n        pass'),
    "m05_sex_inverted": ('"male" if int(serial[2]) % 2 == 1', '"male" if int(serial[2]) % 2 == 0'),
    "m06_no_future_check": ("if birth_date > today:", "if False:"),
    "m07_born_today_is_100": (
        "if (year, month, day) > (today.year, today.month, today.day):",
        "if (year, month, day) >= (today.year, today.month, today.day):",
    ),
    "m08_format_long_drops_coordination": ("day = d.day + 60 if p.coordination else d.day", "day = d.day"),
    "m09_accepts_11_digits": (r'r"^(\d{2})?(\d{2})', r'r"^(\d{1,2})?(\d{2})'),
    "m10_plus_with_full_year": ('if cc and sep == "+":', "if False:"),
    "m11_century_off_by_100": ("year -= 100  # not born yet", "year -= 0  # not born yet"),
}


def run_reference(module_path):
    """Run the reference suite against module_path. True if all tests pass."""
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copytree(os.path.join(PROJECT, "pnr"), os.path.join(tmp, "pnr"))
        shutil.copy(module_path, os.path.join(tmp, "pnr", "personnummer.py"))
        r = subprocess.run(
            [sys.executable, REFERENCE], cwd=tmp, env=dict(os.environ, PYTHONPATH=tmp),
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        return r.returncode == 0


def main():
    src = open(ORIGINAL, encoding="utf-8").read()
    if not run_reference(ORIGINAL):
        sys.exit("reference suite fails on the ORIGINAL module -- fix that first")
    os.makedirs(OUT, exist_ok=True)
    ok = True
    for name, (old, new) in MUTANTS.items():
        if src.count(old) != 1:
            print("%-38s SKIPPED: pattern found %d times" % (name, src.count(old)))
            ok = False
            continue
        path = os.path.join(OUT, name + ".py")
        with open(path, "w", encoding="utf-8") as f:
            f.write(src.replace(old, new))
        killed = not run_reference(path)
        print("%-38s %s" % (name, "killed by reference suite" if killed else "SURVIVED (weak reference suite?)"))
        ok = ok and killed
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
