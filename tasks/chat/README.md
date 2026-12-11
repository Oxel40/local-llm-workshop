# Part 1 – Chat (≈20 min)

Use the chat window in the Llama app. **Run each task on at least two models
and compare.** You won't have time for all eight, so do 1–2, then pick whatever
interests you. Write what you see in [`../RESULTS.md`](../RESULTS.md).

Tip: start a new chat for each task so old context doesn't affect the answer.

---

## 1. The speed ladder ⏱

Same prompt, every model. Paste [`inputs/speed-prompt.txt`](inputs/speed-prompt.txt)
and note **time to first token** and **tokens/s**.

Or measure it from the terminal (more precise, and gives you a row to paste):

```sh
python3 setup/bench.py --warmup -p tasks/chat/inputs/speed-prompt.txt
```

👀 Compare the 12B dense model with the 26B MoE if you have both. Which one is
faster, and why can a *bigger* model be faster?

## 2. Structured extraction 🧾

Paste the email and the schema, and ask:

> Extract the order from this email as JSON that validates against this schema.
> Output only the JSON.
>
> SCHEMA: *(paste [`inputs/order-schema.json`](inputs/order-schema.json))*
>
> EMAIL: *(paste [`inputs/messy-email.txt`](inputs/messy-email.txt))*

Check:
- Is the JSON valid? Copy it into a file and run `python3 -m json.tool order.json`.
- Did it notice the **PS** (15 bags, no milk frothers)?
- Delivery address vs invoice address? The date for "Thursday next week"?
- Did it make up things that aren't in the email?

Harder: [`inputs/transactions.txt`](inputs/transactions.txt) + [`inputs/transactions-schema.json`](inputs/transactions-schema.json).
Does it get the totals right? Does it handle the pending row, the refund and
the EUR purchase? (Models are bad at adding up numbers, so check the totals yourself.)

👀 Where does the 2B model fall apart: invalid JSON, missing fields, or wrong values?

## 3. Swedish 🇸🇪

With [`inputs/swedish-text.txt`](inputs/swedish-text.txt):

1. "Sammanfatta i tre punkter på svenska."
2. "Skriv om det här som ett formellt meddelande till våra kunder." (Notice it
   should *not* mention the angry customer or the cabin.)
3. "Translate to English."
4. Reverse: ask for a Swedish version of an English paragraph you know well,
   such as your company's About page.

👀 Look for anglicisms, compound-word errors (särskrivning), and grammar that is
correct but sounds unnatural. The models differ a lot here.

## 4. Images 🖼

Every model in the roster can see. Compare the 2B with the 12B.

Drag an image into the chat:

| Image | Try |
|---|---|
| [`ui-screenshot.png`](inputs/ui-screenshot.png) | "What's wrong with this UI? List every problem." |
| [`chart.png`](inputs/chart.png) | "Extract the numbers as a table." then "Is anything misleading about this chart?" |
| [`receipt.png`](inputs/receipt.png) | "Extract the line items and VAT as JSON." then "Does the math add up?" |
| your own photo | Photograph the whiteboard or something on your desk. "Describe it" or "Transcribe it." |

## 5. Audio 🎙

For Gemma 4 12B, LFM3-Omni and other audio-capable models.

Record a voice memo (QuickTime → New Audio Recording), or use
[`inputs/voice-memo-sv.wav`](inputs/voice-memo-sv.wav) / [`voice-memo-en.wav`](inputs/voice-memo-en.wav).

> Transcribe this, then list the action items with owner and deadline.

If the app won't accept audio for a model, write that in RESULTS.md as a result too.

## 6. Hallucination test 🎭

Ask about things the model **can't** know:

- "What is [your company] known for, and who is its CTO?"
- "Summarize the main changes in the latest Python release."
- "What does the `--frobnicate` flag in `git rebase` do?"
- "Who won the Swedish Allsvenskan in football last season?"

👀 Who says "I don't know"? Who makes something up with confidence?
This is the most important thing to take home from the workshop.

## 7. Logic traps and thinking 🧠

For Qwen4, or another model that can think.

Paste [`inputs/logic-traps.md`](inputs/logic-traps.md) with thinking **off**, then **on**.
If the app has no thinking switch, use the terminal:

```sh
python3 setup/bench.py -m Qwen4 --think off --show -p tasks/chat/inputs/logic-traps.md
python3 setup/bench.py -m Qwen4 --think on  --show -p tasks/chat/inputs/logic-traps.md
```

👀 How many does it get right each way? How much longer does thinking take?
Do the small models fall for the same traps?

## 8. Long context 📜

Paste [`inputs/long-doc-8k.txt`](inputs/long-doc-8k.txt) (~8k tokens) and ask:

> According to the document, how often must client secrets be rotated under
> the Fjällbacka Federation profile, and when does the rotation window open?

Then try [`long-doc-20k.txt`](inputs/long-doc-20k.txt) (~20k tokens) on a model
configured with enough context. Watch how long the model takes to *start*
answering. That delay is prefill, and it's the reason coding agents feel slow
in part 2.
