# Local AI workshop: LLMs on your own laptop

One hour, no cloud. We run open-weight models on our Macs with the **Llama
app**. First we chat with them to see what they can do, then we hand them a
coding agent to see where they stop working.

| | |
|---|---|
| 0:00 | Setup check, turn off Wi-Fi |
| 0:05 | [Part 1 – Chat](01-chat/tasks.md) |
| 0:25 | [Part 2 – Coding agent](02-agent/tasks.md) |
| 0:50 | Sum up together: [RESULTS.md](RESULTS.md) |

---

## Before the workshop (needs network, ~30 min mostly downloading)

### 1. Tools

- **Llama app**, installed and running (it serves models at `http://127.0.0.1:9931`)
- **python3 3.9+** and **git**. Check with `python3 --version && git --version`.
  If they're missing, run `xcode-select --install`.
- A coding agent: **[opencode](https://opencode.ai)** or **[pi](https://github.com/earendil-works/pi)**.
  We use the one named on the whiteboard.

### 2. Models: pick by RAM

Apple menu → About This Mac → Memory.

| Your Mac | Download | Size | For |
|---|---|---|---|
| **all** | `ggml-org/LFM3-1.7B-GGUF:Q8_0` | 1.8 GB | speed demo, watching a small model fail |
| **all** | `ggml-org/gemma-4-12B-it-GGUF:Q4_0` | 7.7 GB | chat, images, audio, light agent work |
| **32 GB+** | `ggml-org/gemma-4-26B-A4B-it-GGUF:Q4_0` | 16 GB | faster *and* better: MoE |
| **48 GB+** | `ggml-org/Qwen4-35B-A3B-GGUF:Q4_K_M` | 35 GB | best agent model, thinking on/off |

Download from the Llama app's model browser, or in the terminal:

```sh
~/.llama-app/llama download -hf ggml-org/gemma-4-12B-it-GGUF:Q4_0
```

18 GB/24 GB Macs: stick to the first two. Part 2 is optional for you (see the task sheet).

### 3. Settings

```sh
git clone <this repo> && cd local-ai-workshop
setup/install.sh      # bigger context for agents, sampling, thinking budget
# restart the Llama app
setup/check.sh        # everything green?
```

`install.sh` appends a clearly marked block to `~/.config/llama/models.user.ini`
(backup made, your own settings kept) and adds a `llama-workshop` provider to
pi's `~/.pi/agent/models.json` if pi is installed.

### 4. Warm up the agent *once while online*

opencode downloads its provider package on first use, so let it do that before
the workshop:

```sh
02-agent/start.sh invoice-cli
cd work/invoice-cli && opencode     # /models → pick a "Llama (local)" model, say hi, quit
```

For pi: `cd work/invoice-cli && pi`, then `/model` → a `llama-workshop` model.

Then turn Wi-Fi off and run `setup/check.sh` again. If it's still green,
you're ready.

---

## Repo layout

```
README.md              ← you are here
FACILITATOR.md         run sheet, answer keys, dry-run checklist
RESULTS.md             fill in as you go
setup/
  install.sh           writes the Llama + pi settings
  models.user.ini      ctx-size / temp / thinking per model
  opencode.json        provider config (copied into each agent work copy)
  pi-models.json       provider config for pi
  check.sh             server up? models present? context big enough?
  bench.py             time-to-first-token and tok/s, Markdown output
01-chat/
  tasks.md             9 chat tasks
  inputs/              email, transactions, Swedish text, images, audio, long docs
02-agent/
  tasks.md             6 agent tasks, easy → hard
  start.sh             fresh git-tracked copy of a project into work/
  grade.py             PASS/FAIL per task
  projects/            invoice-cli, personnummer, sales-report, mdlite
  grading/             hidden acceptance tests, mutants, answer key
work/                  your agent playground (git-ignored)
```

Everything in the agent projects is Python standard library with `unittest`,
so no `pip install` and no network needed.
