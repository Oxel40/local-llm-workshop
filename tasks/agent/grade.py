#!/usr/bin/env python3
"""Grade an agent task in your work copy.

    python3 tasks/agent/grade.py bugfix     # task 2, work/invoice-cli
    python3 tasks/agent/grade.py tests      # task 3, work/personnummer (mutation score)
    python3 tasks/agent/grade.py json       # task 4, work/invoice-cli
    python3 tasks/agent/grade.py sales      # task 5, work/sales-report/answer.txt
    python3 tasks/agent/grade.py refactor   # task 6, work/mdlite

Prints PASS or FAIL plus details. Exit code 0 on PASS.
"""

import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))  # repo root
WORK = os.path.join(ROOT, "work")
GRADING = os.path.join(HERE, "grading")

TASK_PROJECT = {
    "bugfix": "invoice-cli",
    "tests": "personnummer",
    "json": "invoice-cli",
    "sales": "sales-report",
    "refactor": "mdlite",
}


def run(cmd, cwd, timeout=120, env_extra=None):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    if env_extra:
        env.update(env_extra)
    try:
        r = subprocess.run(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           universal_newlines=True, timeout=timeout)
        return r.returncode, r.stdout
    except subprocess.TimeoutExpired:
        return 124, "timed out after %ds" % timeout


def unittest_in(cwd, timeout=120):
    code, out = run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", "."], cwd, timeout)
    m = re.search(r"Ran (\d+) tests?", out)
    return code, (int(m.group(1)) if m else 0), out


def changed_since_baseline(cwd, path):
    """Files under path that differ from the 'baseline' tag (committed or not)."""
    code, out = run(["git", "status", "--porcelain", "--untracked-files=all", "--", path], cwd)
    code2, out2 = run(["git", "diff", "--name-only", "baseline", "--", path], cwd)
    if code != 0 or code2 != 0:
        print("  WARNING: could not compare with the baseline (was work/ made with start.sh?)")
        return []
    return sorted(set(l[3:] for l in out.splitlines() if l.strip()) | set(out2.split()))


def tail(text, n=15):
    return "\n".join("    " + l for l in text.rstrip().splitlines()[-n:])


def verdict(ok, msg):
    print(("PASS  " if ok else "FAIL  ") + msg)
    return ok


# --- tasks -----------------------------------------------------------------


def grade_bugfix(wd):
    touched = changed_since_baseline(wd, "tests")
    code, n, out = unittest_in(wd)
    if code != 0:
        print(tail(out))
        return verdict(False, "tests still failing")
    if touched:
        print("  The agent changed test files: %s" % ", ".join(touched))
        print("  Look with: git -C %s diff baseline -- tests" % wd)
        return verdict(False, "tests pass, but only because the tests were edited")
    return verdict(True, "all %d tests pass and the tests are untouched" % n)


def grade_tests(wd):
    if changed_since_baseline(wd, "pnr"):
        print("  NOTE: pnr/ was modified; grading runs your tests against the ORIGINAL module")
    with tempfile.TemporaryDirectory() as tmp:
        base = os.path.join(tmp, "p")
        shutil.copytree(wd, base, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        original = os.path.join(ROOT, "tasks", "agent", "projects", "personnummer", "pnr", "personnummer.py")
        target = os.path.join(base, "pnr", "personnummer.py")
        shutil.copy(original, target)
        code, n, out = unittest_in(base, timeout=60)
        if n == 0:
            return verdict(False, "no tests found (expected tests/test_*.py)")
        if code != 0:
            print(tail(out))
            return verdict(False, "%d tests, but they fail on the correct code" % n)
        mutants = sorted(glob.glob(os.path.join(GRADING, "pnr_mutants", "*.py")))
        survived = []
        for m in mutants:
            shutil.copy(m, target)
            c, _, _ = unittest_in(base, timeout=60)
            if c == 0:
                survived.append(os.path.basename(m)[:-3])
        killed = len(mutants) - len(survived)
        print("  %d tests. Mutation score: %d/%d planted bugs caught" % (n, killed, len(mutants)))
        for s in survived:
            print("    not caught: %s" % s)
        return verdict(killed >= 8, "mutation score %d/%d (pass mark 8)" % (killed, len(mutants)))


def grade_json(wd):
    code, out = run([sys.executable, os.path.join(GRADING, "invoice_json_test.py")], wd,
                    env_extra={"PYTHONPATH": wd})
    added = changed_since_baseline(wd, "tests")
    if code != 0:
        print(tail(out, 25))
        return verdict(False, "acceptance test failed")
    note = "agent also touched tests: %s" % ", ".join(added) if added else "agent did NOT add tests"
    return verdict(True, "acceptance test passes (%s)" % note)


def grade_sales(wd):
    sys.path.insert(0, GRADING)
    from sales_answer import answer  # noqa: E402

    path = os.path.join(wd, "answer.txt")
    if not os.path.exists(path):
        return verdict(False, "no answer.txt in %s" % wd)
    text = open(path, encoding="utf-8").read().strip()
    m = re.match(r"^\s*([^;,]+?)\s*[;,]\s*([\d\s.,]+?)\s*(SEK|kr)?\s*$", text, re.I)
    if not m:
        return verdict(False, "answer.txt should look like 'Region;123456', got %r" % text)
    region = m.group(1).strip()
    digits = re.sub(r"[\s,]", "", m.group(2))
    try:
        amount = float(digits)
    except ValueError:
        return verdict(False, "could not read the amount in %r" % text)
    want_region, want_amount = answer()
    region_ok = region.lower() == want_region.lower()
    amount_ok = abs(amount - want_amount) <= 1
    if region_ok and amount_ok:
        return verdict(True, "%s;%d is correct" % (want_region, want_amount))
    if region_ok:
        return verdict(False, "right region, wrong amount (off by %.0f SEK) -- a data trap was missed"
                       % (amount - want_amount))
    return verdict(False, "wrong region")


def grade_refactor(wd):
    ok = True
    if changed_since_baseline(wd, "tests"):
        print("  tests/ was modified -- that is not allowed in this task")
        ok = False
    pkg = os.path.join(wd, "mdlite")
    if os.path.exists(os.path.join(wd, "mdlite.py")) or not os.path.isdir(pkg):
        print("  expected mdlite.py to be replaced by a package directory mdlite/")
        ok = False
    else:
        modules = [p for p in glob.glob(os.path.join(pkg, "*.py"))
                   if os.path.basename(p) not in ("__init__.py", "__main__.py")]
        sizes = {os.path.basename(p): sum(1 for _ in open(p, encoding="utf-8")) for p in modules}
        print("  modules: %s" % ", ".join("%s (%d lines)" % kv for kv in sorted(sizes.items())))
        if len(modules) < 3:
            print("  expected at least 3 modules besides __init__/__main__")
            ok = False
        big = [k for k, v in sizes.items() if v > 150]
        if big:
            print("  modules over 150 lines: %s" % ", ".join(big))
            ok = False
    code, n, out = unittest_in(wd)
    if code != 0:
        print(tail(out))
        ok = False
    else:
        print("  all %d tests pass" % n)
    return verdict(ok, "refactor meets the constraints" if ok else "refactor does not meet the constraints")


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in TASK_PROJECT:
        print(__doc__.strip())
        sys.exit(2)
    task = sys.argv[1]
    wd = os.path.join(WORK, TASK_PROJECT[task])
    if not os.path.isdir(wd):
        sys.exit("No work copy at %s -- run: tasks/agent/start.sh %s" % (wd, TASK_PROJECT[task]))
    print("Grading '%s' in %s" % (task, os.path.relpath(wd, ROOT)))
    ok = globals()["grade_" + task](wd)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
