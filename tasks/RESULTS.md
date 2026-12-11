# Results

Fill in your own rows. At the end we combine every laptop's results into
one table, so include your machine.

**Machine:** M_ ___, ___ GB  **Big model:** Gemma 4 12B / Gemma 4 26B-A4B / Qwen4 35B-A3B  **Name/handle:** ______

## Speed ladder (chat task 1)

Paste rows from `python3 setup/bench.py --warmup -p tasks/chat/inputs/speed-prompt.txt`, or measure by eye.

| Model | Think | Prompt tok | Prefill tok/s | TTFT s | Gen tok | Gen tok/s | Total s |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

## Chat tasks (2–7)

✅ good · 🟡 partly · ❌ failed · — not tried

| Task | LFM3-Omni 2B | Big model | Notes |
|---|---|---|---|
| 2 Extraction: email → JSON | | | |
| 2 Extraction: transactions | | | |
| 3 Swedish: summary | | | |
| 3 Swedish: formal tone | | | |
| 4 Images: UI problems | | | |
| 4 Images: chart numbers | | | |
| 4 Images: receipt | | | |
| 5 Said "I don't know" | | | |
| 6 Logic traps, think off (x/8) | — | | |
| 6 Logic traps, think on (x/8) | — | | |
| 7 Needle, 8k | | | |
| 7 Needle, 20k | | | |

## Agent tasks

Agent: opencode / pi. Time = wall clock from prompt to "done".

| Task | Model | PASS/FAIL | Time | How it failed / notes |
|---|---|---|---|---|
| 1 Explore | | | | |
| 2 Fix a bug | | | | |
| 3 Write tests (score x/11) | | | | |
| 4 `--format json` | | | | |
| 5 Sales data | | | | |
| 6 Refactor | | | | |

## One thing that surprised me

>
