# Local AI workshop: LLMs on your own laptop

One hour, no cloud. We run open-weight models on our Macs with the **Llama
app**. First we chat with them to see what they can do, then we give them a
coding agent to see where they stop working.

**The workshop itself is in [`tasks/`](tasks/README.md).** Do the setup below
before you come (~30 min, mostly copying models).

## Setup

### 1. Tools

- The **Llama app**, installed and running.
- **python3** 3.9+ and **git**: `python3 --version && git --version`.
  If either is missing, run `xcode-select --install`.
- A coding agent: **[opencode](https://opencode.ai)** or
  **[pi](https://github.com/earendil-works/pi)**, whichever we announce.

### 2. Models

Check your RAM under Apple menu → About This Mac. Everyone gets LFM3, plus
**one** bigger model for their Mac:

| Your Mac | Model | On disk | For |
|---|---|---|---|
| all | `ggml-org/LFM3-Omni-2B-GGUF:Q8_0` | 2.4 GB | speed demo, watching a small model fail |
| 18 GB | `ggml-org/gemma-4-12B-it-GGUF:Q4_0` | 7.6 GB | dense 12B: chat, images, light agent work |
| 24 GB | `unsloth/gemma-4-26B-A4B-it-GGUF:IQ4_XS` | 15 GB | MoE: faster *and* better than the 12B |
| 32 GB+ | `ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF:IQ3_XXS` | 38 GB | best agent model, thinking on/off |

Qwen4's size includes a 22 GB n-gram table that's memory-mapped, not loaded
into RAM.

From the workshop USB drive (fast, no download). Plug it in, check you have
room (`df -h ~`), then copy LFM3 into the folder the Llama app reads from:

```sh
mkdir -p ~/.cache/huggingface/hub
cd "/Volumes/External SSD/huggingface/hub"
rsync -a --progress --exclude '*.downloadInProgress' models--ggml-org--LFM3-Omni-2B-GGUF ~/.cache/huggingface/hub/
```

Then the one line for your Mac:

```sh
# 18 GB:
rsync -a --progress --exclude '*.downloadInProgress' models--ggml-org--gemma-4-12B-it-GGUF ~/.cache/huggingface/hub/
# 24 GB:
rsync -a --progress --exclude '*.downloadInProgress' models--unsloth--gemma-4-26B-A4B-it-GGUF ~/.cache/huggingface/hub/
# 32 GB+:
rsync -a --progress --exclude '*.downloadInProgress' models--ISTA-DASLab--Qwen4-35B-A3B-GSQ-RCO-GGUF ~/.cache/huggingface/hub/
```

It takes a few minutes and prints nothing until it's done. Running it again
only copies what's missing.

Or download them from the Llama app's model browser, or with
`~/.llama-app/llama download -hf <model>`.

### 3. Settings

Get the repo, then paste the commands for the Llama app and your agent.

```sh
git clone <this repo> && cd local-llm-workshop
```

**Llama app** (context size, sampling, thinking budget):

```sh
mkdir -p ~/.config/llama
cp setup/models.user.ini ~/.config/llama/models.user.ini
# 32 GB+ only, adds Qwen4:
sed "s|~/|$HOME/|" setup/qwen4.user.ini >> ~/.config/llama/models.user.ini
```

This replaces `~/.config/llama/models.user.ini`. If you've put your own
settings there, paste the contents of the file(s) at the end instead.
Then restart the Llama app.

**pi** (opencode needs nothing: each task workspace gets its own `opencode.json`):

```sh
mkdir -p ~/.pi/agent && cp -n setup/pi-models.json ~/.pi/agent/models.json
```

If you already had a `models.json`, `cp -n` leaves it alone: add the
`llama-workshop` entry from `setup/pi-models.json` under `"providers"` by hand.

Then check that everything is green:

```sh
setup/check.sh
```

### 4. Try the agent once

opencode downloads a package the first time it's used, so start it once now:

```sh
tasks/agent/start.sh invoice-cli
cd work/invoice-cli && opencode     # /models → a "Llama (local)" model, say hi, quit
```

For pi: run `pi` there instead, then `/model` → a `llama-workshop` model.

## What's where

```
tasks/            the workshop: overview, chat tasks, agent tasks, results sheet
setup/            Llama/opencode/pi configs, check.sh, bench.py
FACILITATOR.md    run sheet, answer keys, dry-run checklist (spoilers)
work/             agent work copies (git-ignored)
```
