# Part 2 – Coding agent (≈25 min)

A local model drives a real coding agent (opencode or pi) on small Python
projects. **Some models will fail. That is part of the lesson:** write down how
far each model gets, and how it fails.

> 🧊 **18 GB Mac?** This part is optional for you. Try task 1 with Gemma 4 12B,
> or pair up with someone who has a bigger machine and watch together.

## How it works

```sh
tasks/agent/start.sh invoice-cli      # fresh copy in work/invoice-cli, git-tracked
cd work/invoice-cli
opencode                           # pick a model with /models  (pi: /model)
```

Give the agent the prompt from the task, then let it work. Don't help it.

```sh
git diff baseline                  # what did the agent change?
git reset --hard baseline && git clean -fd   # try again (e.g. with another model)
python3 ../../tasks/agent/grade.py bugfix   # PASS / FAIL
```

(The grade commands below are written from the repo root. From inside
`work/<project>`, put `../../` in front of `tasks/agent/grade.py`.)

**Which model?** Use the best one you have for agent work: Qwen4 35B-A3B >
Gemma 4 26B-A4B > Gemma 4 12B. Then try the same task with a weaker model and
see where it breaks. LFM3-Omni 2B can make a single tool call, but try it on a
real task once to see how far a 2B model gets on its own.

**Slow first answer?** The agent sends several thousand tokens of
instructions and tool definitions before your prompt, and the model has to
read them all (prefill) every time. That's normal; wait for it.

Record each attempt in [`../RESULTS.md`](../RESULTS.md): model × task × PASS/FAIL × time.

---

## 1. Explore *(easy)* — `invoice-cli`

> Explain what this project does and how it is structured. Which module would I
> change to add a new VAT rate?

No grader. Judge it yourself: did it actually **read the files**, or guess
from the folder names? (Correct answer: `parser.py`, `VALID_VAT_RATES`.)

## 2. Fix a bug *(easy)* — `invoice-cli`

> The tests are failing. Find the bug and fix it so that all tests pass.
> Do not modify the tests.

Grade: `python3 tasks/agent/grade.py bugfix`
(It fails if the agent "fixed" the test instead of the code. Some agents do that.)

## 3. Write tests *(medium)* — `personnummer`

```sh
tasks/agent/start.sh personnummer
```

> Write unit tests in tests/test_personnummer.py for the pnr package. Read the
> docstring in pnr/personnummer.py for the rules and cover the edge cases. Use
> unittest and run the tests to check they pass.

Grade: `python3 tasks/agent/grade.py tests`. The grader plants 11 different bugs
in the code, one at a time, and counts how many the agent's tests catch. You
need 8 to pass.

## 4. Small feature *(medium)* — `invoice-cli`

Fresh copy first: `tasks/agent/start.sh invoice-cli --force`

> Add a `--format` option to the CLI with the values `text` (default, the
> current output) and `json`. JSON output must be a single object:
>
> ```json
> {"customer": "...", "currency": "SEK",
>  "lines": [{"description": "...", "quantity": 12, "unit_price": "1150.00", "vat_rate": 25, "net": "13800.00"}],
>  "subtotal": "...", "discount": "...", "vat": {"25": "...", "12": "...", "6": "..."}, "total": "..."}
> ```
>
> All money amounts are strings with two decimals. Add tests for the new option.

Grade: `python3 tasks/agent/grade.py json` (a hidden acceptance test; also
reports whether the agent wrote its own tests).

## 5. Multi-step data task *(hard)* — `sales-report`

```sh
tasks/agent/start.sh sales-report
```

> Using data/orders.csv and data/eur_sek.csv: which region had the highest
> revenue in Q3 2026 (1 July – 30 September), in SEK? Count only completed
> orders. Convert EUR amounts with the rate for the month of the order.
> Write a Python script that computes it, run it, check the output, and write
> the answer to answer.txt as `Region;Amount` with the amount rounded to
> whole SEK, e.g. `Norr;123456`.

Grade: `python3 tasks/agent/grade.py sales`. The data is messy on purpose. The
agent has to *look at the output* of its own script to notice the problems.

## 6. Refactor under constraints *(hard)* — `mdlite`

```sh
tasks/agent/start.sh mdlite
```

> Split mdlite.py into a package `mdlite/` with at least three modules, none
> longer than 150 lines. `python3 -m mdlite` must keep working. The tests in
> tests/ must pass without any changes to them.

Grade: `python3 tasks/agent/grade.py refactor`
