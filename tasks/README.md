# Tasks

| Time | |
|---|---|
| 0:00 | `setup/check.sh`: everything green? |
| 0:05 | [Part 1: Chat](chat/README.md) |
| 0:25 | [Part 2: Coding agent](agent/README.md) |
| 0:50 | Sum up together from [RESULTS.md](RESULTS.md) |

Write down what you see in [RESULTS.md](RESULTS.md) as you go: which model,
what worked, and how it failed.

## Part 1: Chat (≈20 min)

In the Llama app's chat window. Do 1–2, then pick what interests you.

| # | Task | What it shows | Models |
|---|---|---|---|
| 1 | [Speed ladder](chat/README.md#1-the-speed-ladder-) | Why a bigger MoE model can be faster | all |
| 2 | [Structured extraction](chat/README.md#2-structured-extraction-) | Email/transactions → JSON. Valid? Complete? Made up? | all |
| 3 | [Swedish](chat/README.md#3-swedish-) | Summaries, tone and translation in Swedish | all |
| 4 | [Images](chat/README.md#4-images-) | UI review, chart numbers, receipt math | all |
| 5 | [Audio](chat/README.md#5-audio-) | Voice memo → action items | Gemma 4 12B, LFM3-Omni |
| 6 | [Hallucination](chat/README.md#6-hallucination-test-) | Who says "I don't know"? | all |
| 7 | [Logic traps](chat/README.md#7-logic-traps-and-thinking-) | Thinking on vs off | Qwen4 |
| 8 | [Long context](chat/README.md#8-long-context-) | Needle in 8k/20k tokens, and how slow prefill is | 12B+ |

## Part 2: Coding agent (≈25 min)

A local model drives opencode or pi on small Python projects. Best on 32 GB+.
Start with task 2: it's quick and graded.

| # | Task | Level | Project | Graded by |
|---|---|---|---|---|
| 1 | [Explore](agent/README.md#1-explore-easy--invoice-cli) | easy | invoice-cli | you |
| 2 | [Fix a bug](agent/README.md#2-fix-a-bug-easy--invoice-cli) | easy | invoice-cli | `grade.py bugfix` |
| 3 | [Write tests](agent/README.md#3-write-tests-medium--personnummer) | medium | personnummer | `grade.py tests` (mutation score) |
| 4 | [Add `--format json`](agent/README.md#4-small-feature-medium--invoice-cli) | medium | invoice-cli | `grade.py json` |
| 5 | [Messy sales data](agent/README.md#5-multi-step-data-task-hard--sales-report) | hard | sales-report | `grade.py sales` |
| 6 | [Refactor](agent/README.md#6-refactor-under-constraints-hard--mdlite) | hard | mdlite | `grade.py refactor` |
