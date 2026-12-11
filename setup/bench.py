#!/usr/bin/env python3
"""Measure time-to-first-token and tokens/s against the local Llama server.

    python3 setup/bench.py                          # all models, default prompt
    python3 setup/bench.py -m gemma-4-12B           # models whose id contains this
    python3 setup/bench.py -p tasks/chat/inputs/speed-prompt.txt
    python3 setup/bench.py -m Qwen4 --think off -p tasks/chat/inputs/logic-traps.md --show
    python3 setup/bench.py -m Qwen4 --think on  -p tasks/chat/inputs/logic-traps.md --show

Output is a Markdown row per model, ready to paste into tasks/RESULTS.md.
The first run of a model includes loading it from disk -- run twice and use
the second number (or pass --warmup).
Standard library only; no network beyond 127.0.0.1.
"""

import argparse
import json
import os
import sys
import time
import urllib.request

DEFAULT_PROMPT = (
    "Explain to a junior developer, in about 200 words, what a hash map is, "
    "how collisions are handled, and when you would not use one."
)


def list_models(base):
    with urllib.request.urlopen(base + "/v1/models", timeout=5) as r:
        return [m["id"] for m in json.load(r)["data"]]


def stream_chat(base, model, prompt, think, max_tokens):
    body = {
        "model": model,
        "stream": True,
        "stream_options": {"include_usage": True},
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": prompt}],
    }
    if think != "default":
        # llama.cpp passes this through to the chat template (Qwen-style models)
        body["chat_template_kwargs"] = {"enable_thinking": think == "on"}
    req = urllib.request.Request(
        base + "/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    t0 = time.monotonic()
    first = None
    content, reasoning = [], []
    timings, usage = {}, {}
    with urllib.request.urlopen(req, timeout=900) as r:
        for raw in r:
            line = raw.decode("utf-8", "replace").strip()
            if not line.startswith("data:"):
                continue
            data = line[5:].strip()
            if data == "[DONE]":
                break
            chunk = json.loads(data)
            timings = chunk.get("timings") or timings
            usage = chunk.get("usage") or usage
            for choice in chunk.get("choices") or []:
                delta = choice.get("delta") or {}
                piece_r = delta.get("reasoning_content") or ""
                piece_c = delta.get("content") or ""
                if (piece_r or piece_c) and first is None:
                    first = time.monotonic() - t0
                reasoning.append(piece_r)
                content.append(piece_c)
    total = time.monotonic() - t0
    return {
        "ttft": first if first is not None else total,
        "total": total,
        "content": "".join(content),
        "reasoning": "".join(reasoning),
        "timings": timings,
        "usage": usage,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-m", "--model", action="append", help="substring of model id (repeatable); default: all")
    ap.add_argument("-p", "--prompt-file", help="file with the prompt; default: a short explain-a-concept prompt")
    ap.add_argument("--think", choices=["default", "on", "off"], default="default",
                    help="ask the template to enable/disable thinking (Qwen-style models)")
    ap.add_argument("--max-tokens", type=int, default=2048)
    ap.add_argument("--warmup", action="store_true", help="send a tiny request first so load time is excluded")
    ap.add_argument("--show", action="store_true", help="print the answer (and thinking length)")
    ap.add_argument("--url", default=os.environ.get("LLAMA_URL", "http://127.0.0.1:9931"))
    args = ap.parse_args()

    base = args.url.rstrip("/")
    prompt = open(args.prompt_file, encoding="utf-8").read() if args.prompt_file else DEFAULT_PROMPT
    try:
        models = list_models(base)
    except Exception as e:
        sys.exit("Cannot reach %s (%s). Is the Llama app running?" % (base, e))
    if args.model:
        models = [m for m in models if any(s.lower() in m.lower() for s in args.model)]
    if not models:
        sys.exit("No matching models.")

    print("| Model | Think | Prompt tok | Prefill tok/s | TTFT s | Gen tok | Gen tok/s | Total s |")
    print("|---|---|---|---|---|---|---|---|")
    for model in models:
        try:
            if args.warmup:
                stream_chat(base, model, "Hi", args.think, 1)
            r = stream_chat(base, model, prompt, args.think, args.max_tokens)
        except Exception as e:
            print("| %s | %s | error: %s |" % (model, args.think, e))
            continue
        t, u = r["timings"], r["usage"]
        gen_n = t.get("predicted_n") or u.get("completion_tokens") or 0
        gen_tps = t.get("predicted_per_second") or (gen_n / max(r["total"] - r["ttft"], 1e-6))
        print("| %s | %s | %s | %s | %.2f | %d | %.1f | %.1f |" % (
            model, args.think,
            t.get("prompt_n", u.get("prompt_tokens", "?")),
            "%.0f" % t["prompt_per_second"] if t.get("prompt_per_second") else "?",
            r["ttft"], gen_n, gen_tps, r["total"]))
        if args.show:
            print()
            if r["reasoning"]:
                print("> thinking: %d chars" % len(r["reasoning"]))
            print(r["content"].strip())
            print()


if __name__ == "__main__":
    main()
