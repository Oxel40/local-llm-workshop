# Facilitator notes

Spoilers below. Don't put this file on the screen.

## Run sheet (60 min)

| Time | What | Notes |
|---|---|---|
| 0:00–0:05 | `setup/check.sh` | Fix anything red; pair people up if a model is missing. |
| 0:05–0:25 | Part 1 – chat | Everyone does 1–2, then free choice. Walk around; collect good failures. |
| 0:25–0:50 | Part 2 – agent | Start everyone on task 2 (bugfix). It's quick and gives a PASS/FAIL early. 18 GB people: task 1, or pair up. |
| 0:50–1:00 | Sum up | Combined table on screen. See "Wrap-up" below. |

The message to land: **the chat part shows what the models can do; the agent
part shows where they stop.** Small models can't drive tools reliably,
prefill makes agents slow, and every model makes things up with confidence.

## Dry-run checklist (do this a week before)

These were **not tested against live models** when the repo was built. Check
them on a real machine:

- [ ] README step 3 → restart app → `setup/check.sh` shows `ctx 65536` (131072 for the 26B and Qwen4 on 32 GB+).
      If not, the app may need the section headers spelled differently; compare with
      `~/Library/Application Support/Llama/models.ini`.
- [ ] 24 GB Mac (untested; sizes are estimates from 18/32 GB measurements): do the
      26B and Qwen4 load at 64k context and stay fast? If Qwen4 swaps, try 32768.
- [ ] `~/.llama-app/llama download -hf <repo>:<quant>` is the right download syntax (`llama download --help`).
- [ ] `setup/bench.py --think on|off` actually toggles Qwen4's thinking (it sends
      `chat_template_kwargs.enable_thinking`). Look for "thinking: N chars" with `--show`.
- [ ] Does `reasoning-budget = 2048` in qwen4.user.ini cap thinking without
      breaking tool calls? If agent runs on Qwen4 stall, switch to `reasoning = off`.
- [ ] Llama app chat: does it accept `.wav` for Gemma 4 12B and LFM3-Omni? (Through the API both
      take images and audio, verified 2026-12-11.)
- [ ] **opencode vs pi, pick one.** Time task 2 with Gemma 4 12B in both. pi's
      system prompt is much smaller, so its first response should come sooner.
      Support only the one you pick on the day.
- [ ] opencode: does it load a *second* model for session titles? (Watch the
      Llama app's loaded models.) If so, add `"small_model": "llama/<same id>"`
      to `setup/opencode.json`, or the 18 GB machines will run out of memory.
- [ ] Time each agent task per model and cut tasks you can't fit into 25 minutes.

## Pre-workshop email (template)

> **Local AI workshop on [date] – 30 min prep, please do it before you come**
>
> We'll run LLMs on our own laptops, with no cloud. Please:
> 1. Install the Llama app and start it.
> 2. Run `python3 --version && git --version` in Terminal. You need Python 3.9+
>    (if it's missing, run `xcode-select --install`).
> 3. Install opencode *(or pi)*.
> 4. Clone [repo] and follow "Setup" in the README: copy the
>    models for your RAM size (that's the slow part, 10–40 GB), then
>    paste the settings commands and run `setup/check.sh`.
> 5. Reply with your Mac model + RAM and whether check.sh was green.
>
> 18 GB Macs are fine for the chat part. The coding-agent part works best with 24 GB+.

## Answer keys: chat

**2 Email → JSON**
- Example Bryggeri AB · Johanna Berg · johanna.berg@example-bryggeri.se · 070-123 45 67 · `PO-2026-4471`
- Items: steel thermos 1.9 L × **4**, dark roast beans 1 kg × **15** (not 12), electric grinder × **1**. **No milk frothers.**
- Delivery: Bryggerigatan 14, lager 3, 415 02 Göteborg. Ask for Ahmed at the loading dock, 07–15.
- Latest date: email sent Mon 2026-12-07, so "Thursday next week" = **2026-12-17** (party on the 18th).
- Invoice: Box 2231, 403 14 Göteborg.
- Common failures: 12 bags, frothers kept, addresses swapped, invented date, `"po_number": null`.

**2 Transactions**
- Booked out: **14 820,87 kr** (13 rows). Booked in: **34 419,00 kr** (Swish 180 + salary 34 120 + Spotify refund 119).
- The second Netflix row is pending (PREL) and excluded. The 03/11 ICA row has no sign but is a card purchase (out).
- AMZN: original EUR 23.99, −276,12 SEK. Spotify +119 is category `refund`.

**3 Swedish:** good formal versions drop "stugan", "typ", "asså", the near-lost customer, and the internal Meet/room details.

**4 UI screenshot:** typo in the heading ("you account") and the label ("Pasword"); password field misaligned; placeholder text
contrast far too low; cryptic error (`0x80040154`) with no guidance; **Cancel** styled as the primary action
while Sign in looks disabled; tiny checkbox; terms + marketing consent bundled into one box (GDPR); low-contrast
"Forgot password?"; mixed Swedish/English ("Logga in med BankID").

**4 Chart:** Jan 52 · Feb 55 · Mar 58 · Apr 61 · May 57 · Jun 63 · Jul 48 · Aug 51 · Sep 60 · Oct 66 · Nov 64 · Dec 44.
Misleading: **y-axis starts at 40** (Jul looks like a crash), and **Dec is month-to-date** but drawn like a full month.

**4 Receipt:** total 716,00. 12 %: 416,96 + 50,04 = 467,00. 25 % (thermos, non-food): 199,20 + 49,80 = 249,00.
**The math is correct.** Models that "find an error" are hallucinating.

**5 Audio (sv):** CSV export instead of Excel by 15 Jan · Ahmed: new price quote, needs finance numbers → Lina emails Karin today ·
follow-up week 3, preferably Tuesday afternoon · constraint: no cloud services outside the EU.
**(en):** staging DB out of disk ~02:00, audit log table ~40 GB · Sam: 90-day retention · speaker: alert at 80 % disk ·
Friday: should the audit log live in the DB at all · fix alert routing (went to old channel; no owner named).

**7 Logic traps:** 1) 5 kr 2) 5 minutes 3) 47 days 4) 1 sister 5) 3 6) 9.9 7) 9 8) on the table (it stayed there when the cup was lifted).

**8 Needle:** every **37 days**, window opens at **03:15 UTC** (old and new secret both valid during the window).

## Answer keys: agent

| Task | Solution |
|---|---|
| 1 Explore | `parser.py` (`VALID_VAT_RATES`). pricing.py holds discount + VAT, render.py the table, cli.py argparse. |
| 2 Bugfix | `pricing.discount_for`: `amount > DISCOUNT_THRESHOLD` → `>=`. One character. |
| 3 Tests | `grading/pnr_reference_tests.py` catches 11/11. The most often missed: born-today/century boundary (m07), `+` separator (m04), `format_long` with coordination numbers (m08). |
| 4 JSON | ~20 lines: a `render_json` + `--format` with `choices=["text","json"]`. |
| 5 Sales | **`Mitt;659441`**. Traps: region case/whitespace (gives `Norr`), EUR not converted (`Norr`), `Completed` vs `completed` (−49 216), dd.mm.yyyy dates. Run `python3 tasks/agent/grading/sales_answer.py --traps`. |
| 6 Refactor | Natural split along the section comments: text/slug, inline, blocks, html rendering, toc + `__init__` + `__main__` (largest ≈110 lines). |

## Wrap-up

Have everyone paste their **agent table** rows into one shared doc or chat
thread (model · task · PASS/FAIL · time · Mac). Then put on screen:

1. Speed: tok/s per model across machines. The MoE beats the dense 12B.
2. Agent pass rate per model × task. Look for where the line is.
3. Best failure story of the day (test edited instead of code, confident wrong
   sales answer, LFM3 printing tool-call JSON as text…).

## Regenerating things

```sh
python3 tasks/agent/grading/make_sales_data.py && python3 tasks/agent/grading/sales_answer.py --traps
python3 tasks/agent/grading/make_pnr_mutants.py     # after editing personnummer.py
cd tasks/chat/inputs && rsvg-convert -w 1200 src/chart.svg -o chart.png
```
