# Inputs for the chat tasks

| File | Task |
|---|---|
| `speed-prompt.txt` | 1 – speed ladder |
| `messy-email.txt` + `order-schema.json` | 3 – structured extraction |
| `transactions.txt` + `transactions-schema.json` | 3 – structured extraction (harder) |
| `swedish-text.txt` | 4 – Swedish |
| `ui-screenshot.png`, `chart.png`, `receipt.png` | 5 – images (plus a whiteboard photo you take yourself) |
| `voice-memo-sv.wav`, `voice-memo-en.wav` | 6 – audio (or record your own) |
| `logic-traps.md` | 8 – thinking on/off |
| `long-doc-8k.txt`, `long-doc-20k.txt` | 9 – long context (RFC 6749 with one sentence added) |

`src/` holds the SVG sources of the images; re-render with
`rsvg-convert -w 1200 src/chart.svg -o chart.png`.

The long documents are the text of RFC 6749 (IETF, 2012), shortened, with
one invented paragraph inserted. Don't read it before the task.
