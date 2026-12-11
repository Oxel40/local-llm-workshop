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

Check your RAM under Apple menu → About This Mac.

| Your Mac | Model | On disk | For |
|---|---|---|---|
| all | `ggml-org/LFM3-Omni-2B-GGUF:Q8_0` | 2.4 GB | speed demo, watching a small model fail |
| all | `ggml-org/gemma-4-12B-it-GGUF:Q4_0` | 7.6 GB | chat, images, audio, light agent work |
| 32 GB+ | `unsloth/gemma-4-26B-A4B-it-GGUF:IQ4_XS` | 15 GB | MoE: faster *and* better than the 12B |
| 32 GB+ | `ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF:IQ3_XXS` | 38 GB | best agent model, thinking on/off |

Qwen4's size includes a 22 GB n-gram table that's memory-mapped, not loaded
into RAM, so it runs on a 32 GB Mac with the workshop settings from step 3.

From the workshop USB drive (fast, no download). Plug it in, check you have
room (`df -h ~`), then copy the models for your Mac into the folder the Llama
app reads from. On 18/24 GB Macs, leave out the last two `models--` lines:

```sh
mkdir -p ~/.cache/huggingface/hub
cd "/Volumes/External SSD/huggingface/hub"
rsync -a --exclude '*.downloadInProgress' \
  models--ggml-org--LFM3-Omni-2B-GGUF \
  models--ggml-org--gemma-4-12B-it-GGUF \
  models--unsloth--gemma-4-26B-A4B-it-GGUF \
  models--ISTA-DASLab--Qwen4-35B-A3B-GSQ-RCO-GGUF \
  ~/.cache/huggingface/hub/
```

It takes a few minutes and prints nothing until it's done. Running it again
only copies what's missing.

Or download them from the Llama app's model browser, or with
`~/.llama-app/llama download -hf <model>`.

### 3. Settings

```sh
git clone <this repo> && cd local-llm-workshop
setup/install.sh      # workshop settings for the Llama app (and pi)
# restart the Llama app
setup/check.sh        # everything green?
```

`install.sh` adds a clearly marked block to `~/.config/llama/models.user.ini`
and keeps a backup and your own settings.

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
setup/            install.sh, check.sh, bench.py, model configs
FACILITATOR.md    run sheet, answer keys, dry-run checklist (spoilers)
work/             agent work copies (git-ignored)
```
